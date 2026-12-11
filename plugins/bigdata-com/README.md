# Bigdata.com plugin

Financial research for Claude, ChatGPT, Microsoft 365 Copilot and Google Antigravity, built by [RavenPack](https://www.ravenpack.com/). The plugin connects the host to the [Bigdata.com](https://bigdata.com/) MCP server and adds 24 skills that turn its tools into finished analyst work, grounded in licensed news, filings, transcripts, broker research and estimates, plus files you upload. Every report cites its sources and gives no buy, hold or sell call.

## Requirements

A Bigdata.com account. [Sign up](https://app.bigdata.com/) if you don't have one.

## Install

In Claude and Claude Desktop, install the plugin from the Claude directory and sign in to Bigdata.com when asked. Team and Enterprise admins can enable it for the organization under **Organization settings**.

In Claude Code, run `/plugin marketplace add Bigdata-com/bigdata-plugins-marketplace`, then `/plugin install bigdata-com@bigdata-plugins-marketplace`. The plugin's `.mcp.json` connects to `https://mcp.bigdata.com`, and you sign in with OAuth when Claude asks. To use an API key from [platform.bigdata.com/api-keys](https://platform.bigdata.com/api-keys) instead:

```bash
claude mcp add --transport http bigdata_com https://mcp.bigdata.com/ --header "x-api-key: YOUR_API_KEY"
```

In Google Antigravity, install the **bigdata-com** plugin from the Antigravity Marketplace, then click **Authenticate** on the `bigdata-com` MCP server under **Customizations > Installed** (or run `/mcp` in the Antigravity CLI) and sign in with your Bigdata.com account. To install from a local clone instead, run `agy plugin install ./plugins/bigdata-com` from the repository root.

Then ask something like "Prepare an earnings preview for Broadcom".

## Skills

Start with `bigdata` for any Bigdata.com question. It asks what you need when the request is vague, and hands off to a job skill when one fits. You can also type `/` and pick a skill by name, or describe the task and the host picks one from its description.

| Group | Skills |
|---|---|
| Keep up with names and markets | `bigdata-markets-today`, `bigdata-watchlist`, `bigdata-company-brief`, `bigdata-stock-move`, `bigdata-catalysts`, `bigdata-quick-take` |
| One company in depth | `bigdata-deep-dive`, `bigdata-investment-thesis`, `bigdata-valuation`, `bigdata-comps`, `bigdata-earnings-quality`, `bigdata-moat`, `bigdata-capital-allocation`, `bigdata-risk`, `bigdata-credit` |
| Earnings and events | `bigdata-earnings-preview`, `bigdata-earnings-recap`, `bigdata-deal-analysis`, `bigdata-special-situations` |
| Sectors, themes and macro | `bigdata-sector`, `bigdata-theme`, `bigdata-country-analysis`, `bigdata-screen` |

## Data handling

Queries go to the Bigdata.com MCP server at `https://mcp.bigdata.com` and are answered from licensed content under your account's entitlements. See the [privacy policy](https://bigdata.com/privacy-policy) and [terms and conditions](https://bigdata.com/terms-and-conditions).

## Development

Each skill is a folder with a `SKILL.md`, the reference files it loads, and an `agents/openai.yaml` for ChatGPT and Codex.

`library/` holds what the skills share: `output-standard.md` (the rules every report follows), `working-with-bigdata.md` (which data answers which question), the method files under `methods/` and the sector primers under `sectors/`. A skill lists the files it needs in its frontmatter (`bigdata-refs`, `bigdata-sector-primer`), and `packaging/bigdata-com/scripts/sync_library.py` copies them into its `references/` folder, because claude.ai and Microsoft Cowork only load files inside the skill folder. Edit the library, run the sync, and commit both.

The Antigravity manifest is `.antigravity-plugin/plugin.json` and its connector is `mcp_config.json`. Antigravity promotes the manifest to the plugin root and leaves out `.mcp.json` when it builds its bundle, so `agy plugin validate plugins/bigdata-com` reports a warning for `.mcp.json` that you can ignore. Keep the `version` in `.antigravity-plugin/plugin.json` equal to the one in `.claude-plugin/plugin.json`, and bump both on each release (see the version check below). The connector uses a public OAuth client, so `mcp_config.json` holds only the `clientId`. Never commit a `clientSecret` there, because the Marketplace publishes the file as is.

`packaging/bigdata-com/scripts/check_skills.py` validates every skill against the Claude, OpenAI and Microsoft limits. The `build-*.sh` scripts in the same folder build the ChatGPT package, the Microsoft 365 Copilot Cowork package (the 19 skills listed in `packaging/bigdata-com/microsoft/manifest.json`), standalone skill archives, and a development zip for trying a branch in claude.ai.

Every pull request runs `packaging/bigdata-com/scripts/check_version_bump.py` (workflow `.github/workflows/version-bump.yml`). If the pull request changes this folder, `packaging/bigdata-com/microsoft/`, `packaging/bigdata-com/openai/` or `server.json`, it must bump the version in all seven manifests: `.claude-plugin/plugin.json`, `.antigravity-plugin/plugin.json` and `.cursor-plugin/plugin.json` here, `.cursor-plugin/marketplace.json` and `server.json` at the repository root, and the Microsoft and OpenAI package manifests. All of them except the OpenAI package must hold the same version; the OpenAI package has its own version line. Run the script locally to check a branch before you push.

## Documentation and support

- [Plugin documentation](https://docs.bigdata.com/mcp-reference/plugins/bigdata-com)
- [MCP reference](https://docs.bigdata.com/mcp-reference/introduction)
- [Support](https://docs.bigdata.com/support) or [support@bigdata.com](mailto:support@bigdata.com)

## License

The files in this folder are licensed under the Apache License 2.0; see [LICENSE](LICENSE) and [NOTICE](NOTICE). The license covers these files only, not the Bigdata.com service, MCP server or data. Questions: legal@ravenpack.com.
