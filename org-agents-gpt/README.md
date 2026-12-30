# org-agents-gpt

Subagent delegation for ChatGPT Work and Codex.

The `subagent-delegation` skill routes research, reading, bulk work, and
verification to the cheapest suitable agent actually advertised by the active
runtime. It does not assume that every ChatGPT or Codex surface exposes the
same agent names, models, or reasoning controls.

## Install

```bash
# Codex
codex plugin marketplace add alectivism/organization-ai-skills && codex plugin add org-agents-gpt@organization-ai-skills
```

## Product behavior

- **ChatGPT Work:** the skill uses hosted subagents available in that session.
  Work has no documented persistent custom-agent file registry, so the skill
  selects from the live catalog and falls back inline when needed.
- **Local Codex:** Codex can load persistent custom TOML agents from
  `~/.codex/agents/` or project-scoped `.codex/agents/`. This plugin includes
  ten templates and a safe installer:

  ```bash
  bash skills/subagent-delegation/scripts/install-codex-agents.sh
  ```

  The installer never overwrites an existing agent file. It uses `jq` to read
  Codex's model list; without `jq` it installs the model names the templates came
  with. Restart Codex after installation. Pass an explicit directory as the first argument to stage or
  test the templates somewhere other than `~/.codex/agents/`.

This is the ChatGPT/Codex edition of `org-agents`, its two skills
(`subagent-delegation` and `war-council`) mirror that plugin's, but this one
speaks in GPT model tiers and Codex TOML agents instead of Claude plugin
agent definitions. Install whichever plugin matches your platform, not both:
`org-agents` for Claude, `org-agents-gpt` for ChatGPT Work or Codex.

## Installing the local Codex agents

Use this only in the ChatGPT desktop app's **Codex** mode or another local
Codex client. Hosted ChatGPT Work has no documented way to persist local
custom-agent files.

```text
Use the installed org-agents-gpt subagent-delegation skill. Find its
install-codex-agents.sh script, inspect the ten TOML templates, and install
them into my personal Codex agent directory. Do not overwrite any existing
files. Verify what was installed and tell me whether I need to restart Codex.
```

Each template carries a `# codex-tier:` tag, and the installer pins the newest
model for that tier from Codex's own catalog:

| Tier | Model family | Agents |
|---|---|---|
| Frontier | Astra | `sol-reviewer` |
| Standard | Sol | `org-researcher`, `org-summarizer`, `org-fact-checker`, `org-problem-solver`, `org-verifier`, `terra-ingest`, `council-member` |
| Fast | Luna | `org-bulk-worker`, `luna-leaf` |

All run at medium effort, except bulk work at low and the problem solver at high.
Astra's credits cost four times Sol's (OpenAI's pricing page, December 2026), so
only the adversarial reviewer uses it. Rerun the installer with `--sync` after a
new GPT release. `--sync` also corrects a version 1.1.0 install: that installer
could pick GPT-6 Astra over 6.2, and it put `org-verifier` on the frontier tier.

`sol-reviewer` and `terra-ingest` keep their names from an earlier model line-up;
the tag decides the model. `luna-leaf` is for one small task, not research.
`council-member` is one persona on a `war-council` panel, started several at a
time.

For centrally managed devices, deploy the same ten TOML files to each user's
`~/.codex/agents/` directory. For a trusted shared repository, check them into
`.codex/agents/` instead.

## Why this is a separate plugin from `org-agents`

A Claude plugin agent definitions folder (`agents/*.md` at the plugin root) is
a Claude-only mechanism; Codex has no equivalent named-subagent concept and
its import tooling can fail on a plugin directory that includes one. This
plugin ships skills-only, with GPT/Codex-specific assets (`agents/openai.yaml`,
`assets/codex-agents/*.toml`, `scripts/install-codex-agents.sh`) instead.

## License

MIT.
