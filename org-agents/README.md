# org-agents

Sends gathering, reading, checking, and bulk work in Claude to cheaper worker agents, and calls in a stronger model only when that helps. Adds a panel of expert personas that argue before you commit to a decision. Part of [organization-ai-skills](https://github.com/alectivism/organization-ai-skills).

## Install

```bash
# Claude Code 2.1.275 or later
claude plugin install org-agents --marketplace alectivism/organization-ai-skills
```

Inside a Claude Code session, `/plugin install org-agents --marketplace alectivism/organization-ai-skills` does the same. Start a new session afterwards. Remove it with `claude plugin uninstall org-agents@organization-ai-skills`.

ChatGPT and Codex users install [org-agents-gpt](../org-agents-gpt/README.md) instead, never both.

## Skills (2)

| Skill | What it does |
|---|---|
| `subagent-delegation` | Routes gathering, reading, checking, and bulk work to the worker agents below, says when not to delegate at all, and moves hard reasoning or a final check to a stronger model only for a stated reason |
| `war-council` | Convenes a panel of expert personas that argue with each other before a consequential decision, or judge competing drafts |

## Agents (6)

Six agents in `agents/`, each with its own model and effort, so picking the right one by name is the cost policy:

| Agent | Runs on | For |
|---|---|---|
| `org-researcher` | Sonnet / medium | research across 3 or more sources; labels each finding confirmed, single source, or inferred |
| `org-summarizer` | Sonnet / low | long documents and threads; says what it left out |
| `org-bulk-worker` | Haiku / low | one decided rule across many items; stops when more than a tenth do not fit |
| `org-fact-checker` | Sonnet / medium | every claim in a draft against a source it opens |
| `org-problem-solver` | Opus / high | one hard problem a cheaper worker could not settle |
| `org-verifier` | Opus / high | the last check before something important goes out |

`skills/subagent-delegation/SKILL.md` says when to use each one, when not to delegate at all, and what each returns.

## What each install includes

- **As a plugin in Claude Code or Claude's desktop app:** both skills and the six agents.
- **As single skills with `npx skills add`:** the skills only. `subagent-delegation` then uses a general-purpose subagent and sets its model from a table.

## Why there are two editions

Agent files like these are a Claude feature, and a plugin with an `agents/` folder fails the ChatGPT import, so the Claude and ChatGPT editions are separate plugins.

## License

MIT.
