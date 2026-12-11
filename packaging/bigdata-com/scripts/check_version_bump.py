#!/usr/bin/env python3
"""Check that a change to the bigdata-com plugin bumps every version it ships under.

The plugin is published to several hosts, and each one only delivers an
update when its manifest version changes. If a branch changes a path in
SHIPPED_PATHS (compared with the merge base of the base ref), every field in
VERSION_FIELDS must be higher than on the base ref.

Also checks, on every run, that the fields in SAME_VERSION all hold the same
version. The OpenAI package has its own version line, so it is not in that
group.

Usage: check_version_bump.py [--base REF]   (default: origin/main, then main)
Exit 0 when clean, 1 when a check fails, 2 on an internal error.
Used by .github/workflows/version-bump.yml. Needs git and python3 (stdlib only).
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

# (file, path to the version inside the JSON)
VERSION_FIELDS = [
    ("plugins/bigdata-com/.claude-plugin/plugin.json", ("version",)),
    ("plugins/bigdata-com/.antigravity-plugin/plugin.json", ("version",)),
    ("plugins/bigdata-com/.cursor-plugin/plugin.json", ("version",)),
    (".cursor-plugin/marketplace.json", ("metadata", "version")),
    ("packaging/bigdata-com/microsoft/manifest.json", ("version",)),
    ("packaging/bigdata-com/openai/plugin.json", ("version",)),
    ("server.json", ("version",)),
]

# Fields that must always hold the same version.
SAME_VERSION = [f for f, _ in VERSION_FIELDS if f != "packaging/bigdata-com/openai/plugin.json"]

# A change to any of these paths needs a version bump.
SHIPPED_PATHS = [
    "plugins/bigdata-com/",
    "packaging/bigdata-com/microsoft/",
    "packaging/bigdata-com/openai/",
    "server.json",
]


def git(*args: str) -> str | None:
    """Run git in the current repository; return stdout, or None if it fails."""
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def resolve_base(explicit: str | None) -> str | None:
    for ref in (explicit, "origin/main", "main"):
        if ref and git("rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}") is not None:
            return ref
    return None


def read_version(raw: str | None, keys: tuple[str, ...]) -> str | None:
    if raw is None:
        return None
    try:
        value = json.loads(raw)
        for k in keys:
            value = value[k]
        return value if isinstance(value, str) else None
    except (json.JSONDecodeError, KeyError, TypeError):
        return None


def head_version(path: str, keys: tuple[str, ...]) -> str | None:
    try:
        with open(path, encoding="utf-8") as fh:
            return read_version(fh.read(), keys)
    except OSError:
        return None


def parse_semver(v: str | None) -> tuple[int, int, int] | None:
    parts = (v or "").split(".")
    if len(parts) != 3:
        return None
    try:
        return tuple(int(x) for x in parts)  # type: ignore[return-value]
    except ValueError:
        return None


def is_shipped(path: str) -> bool:
    return any(path == p or (p.endswith("/") and path.startswith(p)) for p in SHIPPED_PATHS)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--base", help="base ref (default: origin/main, then main)")
    args = ap.parse_args()

    top = git("rev-parse", "--show-toplevel")
    if top is None:
        print("Not inside a git repository.", file=sys.stderr)
        return 2
    os.chdir(top.strip())

    errors: list[str] = []
    note = "no base ref, bump check skipped"

    # 1. The versions that move together must be equal.
    current = {f: head_version(f, keys) for f, keys in VERSION_FIELDS}
    for f, v in current.items():
        if parse_semver(v) is None:
            errors.append(f"{f}: version {v!r} is missing or is not MAJOR.MINOR.PATCH.")
    same = {current[f] for f in SAME_VERSION}
    if len(same) > 1:
        listing = "\n".join(f"      {current[f]}  {f}" for f in SAME_VERSION)
        errors.append(f"These files must hold the same version, but they differ:\n{listing}")

    # 2. A change to the shipped plugin must bump every version.
    base = resolve_base(args.base)
    if base is None:
        print("No base ref found (tried --base, origin/main, main); skipping the bump check.", file=sys.stderr)
    else:
        diff = git("diff", "--name-only", f"{base}...HEAD")
        if diff is None:
            print(f"Cannot diff against {base}.", file=sys.stderr)
            return 2
        shipped = [p for p in diff.splitlines() if p and is_shipped(p)]
        note = f"no plugin change since {base}, no bump needed"
        if shipped:
            note = f"plugin changed since {base}, every version is bumped"
            for f, keys in VERSION_FIELDS:
                old = read_version(git("show", f"{base}:{f}"), keys)
                new = current[f]
                old_sv, new_sv = parse_semver(old), parse_semver(new)
                if old_sv is None:
                    continue  # new file or unreadable on base: nothing to compare with
                if new_sv is None or new_sv <= old_sv:
                    errors.append(f"{f}: version not bumped ({old} -> {new}).")
            if any("not bumped" in e for e in errors):
                shown = "\n".join(f"      {p}" for p in shipped[:10])
                more = f"\n      ... and {len(shipped) - 10} more" if len(shipped) > 10 else ""
                errors.append(f"The plugin changed compared with {base}:\n{shown}{more}")

    if errors:
        print("FAIL: version check\n", file=sys.stderr)
        for e in errors:
            print(f"  x {e}", file=sys.stderr)
        print(
            "\nBump the version in every manifest listed in "
            "packaging/bigdata-com/scripts/check_version_bump.py (VERSION_FIELDS).",
            file=sys.stderr,
        )
        return 1

    print(f"OK: versions are in sync; {note}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
