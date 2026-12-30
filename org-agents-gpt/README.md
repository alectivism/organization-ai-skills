# org-agents-gpt

Sends research, reading, bulk work, and checking to cheaper agents in ChatGPT and Codex, and keeps the final answer in your main chat. The ChatGPT and Codex edition of `org-agents`. Part of [organization-ai-skills](https://github.com/alectivism/organization-ai-skills).

## Install

```bash
# Codex
codex plugin marketplace add alectivism/organization-ai-skills && codex plugin add org-agents-gpt@organization-ai-skills
```

In the ChatGPT desktop app: Settings → Plugins → Add marketplace / Import from GitHub, with `https://github.com/alectivism/organization-ai-skills`.

Claude users install [org-agents](../org-agents/README.md) instead, never both: `claude plugin install org-agents --marketplace alectivism/organization-ai-skills`

**Upgrading from 1.1.0:** if you ran the Codex agent installer from version 1.1.0, rerun it with `--sync` ([below](#install-the-codex-agents)). That installer could pick an older model (GPT-6 Astra over 6.2), and it put `org-verifier` on the frontier tier.

## Skills (2)

| Skill | What it does |
|---|---|
| `subagent-delegation` | Checks which subagents the current app offers, sends each bounded job to the cheapest one that fits, avoids duplicate work, and keeps the synthesis in the main chat |
| `war-council` | A panel of expert personas that argue before you commit to a decision, run as several `council-member` agents |

Both mirror the `org-agents` skills, but speak in GPT model tiers and Codex TOML agents instead of Claude agent files.

## How it behaves in each app

- **ChatGPT Work:** the skill uses the hosted subagents that session offers. Work has no documented way to keep custom agent files, so the skill picks from the live list and does the work inline when nothing fits.
- **Codex (CLI, or the ChatGPT desktop app's Codex mode):** Codex loads custom agents from TOML files in `~/.codex/agents/` or a project's `.codex/agents/`. This plugin ships ten templates and an installer for them.

## Install the Codex agents

Run the installer from the folder where Codex keeps the plugin:

```bash
bash "$(ls -t ~/.codex/plugins/cache/organization-ai-skills/org-agents-gpt/*/skills/subagent-delegation/scripts/install-codex-agents.sh | head -1)"
```

Add `--sync` at the end if you are upgrading from 1.1.0.

Or ask Codex to do it:

```text
Use the installed org-agents-gpt subagent-delegation skill. Find its
install-codex-agents.sh script, inspect the ten TOML templates, and install
them into my personal Codex agent directory. Do not overwrite any existing
files. Verify what was installed and tell me whether I need to restart Codex.
```

What the installer does:

- Copies the ten templates into `~/.codex/agents/` (or `$CODEX_HOME/agents`). Pass a directory as the last argument (after `--sync`, if you use it) to install somewhere else, for example to stage or test them.
- Never overwrites an existing agent file.
- Reads Codex's model list (`~/.codex/models_cache.json`) with `jq` and pins each agent to the newest model in its tier. Without `jq`, or before Codex has run once and written that list, it keeps the model names the templates shipped with.
- With `--sync`, also rewrites the `model =` line in tier-tagged agent files already in that folder. Run it after a new GPT release, and once if you used the 1.1.0 installer.

Restart Codex afterwards to load the agents.

### Which model each agent gets

Each template carries a `# codex-tier:` tag, and the installer pins the newest model for that tier from Codex's own catalog:

| Tier | Model family | Agents |
|---|---|---|
| Frontier | Astra | `sol-reviewer` |
| Standard | Sol | `org-researcher`, `org-summarizer`, `org-fact-checker`, `org-problem-solver`, `org-verifier`, `terra-ingest`, `council-member` |
| Fast | Luna | `org-bulk-worker`, `luna-leaf` |

All run at medium effort, except bulk work at low and the problem solver at high. Astra's credits cost four times Sol's (OpenAI's pricing page, December 2026), so only the adversarial reviewer uses it.

`sol-reviewer` and `terra-ingest` keep their names from an earlier model line-up; the tag decides the model. `luna-leaf` is for one small task, not research. `council-member` is one persona on a `war-council` panel, started several at a time.

### Managed devices and shared repos

For centrally managed devices, deploy the same ten TOML files to each user's `~/.codex/agents/` directory. For a trusted shared repository, check them into `.codex/agents/` instead.

### Remove the agents

`codex plugin remove org-agents-gpt@organization-ai-skills` removes the skills only. The agent files stay in `~/.codex/agents/`; delete the ten files named in the table above to remove them.

## Why this is a separate plugin

Agent files in an `agents/` folder at the plugin root are a Claude feature. Codex has no equivalent, and the ChatGPT import fails on a plugin that has one. This plugin ships skills only, with the GPT and Codex files (`agents/openai.yaml`, `assets/codex-agents/*.toml`, `scripts/install-codex-agents.sh`) inside the skill folders.

## License

MIT.
