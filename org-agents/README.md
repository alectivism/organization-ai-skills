# org-agents

Subagent delegation for Claude.

The `subagent-delegation` skill routes gathering, reading, checking, and bulk
work to cheaper worker subagents, and escalates hard reasoning or a final
check to a stronger model only when that actually helps. The `war-council`
skill convenes a panel of expert personas to stress-test a consequential
decision before you commit to it.

## Install

```bash
# Claude Code 2.1.275 or later
claude plugin install org-agents --marketplace alectivism/organization-ai-skills
```

## Agents

Six agents in `agents/`, each with its own model and effort, so picking the right
one by name is the cost policy:

| Agent | Runs on | For |
|---|---|---|
| `org-researcher` | Sonnet / medium | research across 3 or more sources; labels each finding confirmed, single source, or inferred |
| `org-summarizer` | Sonnet / low | long documents and threads; says what it left out |
| `org-bulk-worker` | Haiku / low | one decided rule across many items; stops when more than a tenth do not fit |
| `org-fact-checker` | Sonnet / medium | every claim in a draft against a source it opens |
| `org-problem-solver` | Opus / high | one hard problem a cheaper worker could not settle |
| `org-verifier` | Opus / high | the last check before something important goes out |

`skills/subagent-delegation/SKILL.md` says when to use each one, when not to
delegate at all, and what each returns.

## What each install includes

- **As a plugin in Claude Code or Claude's desktop app:** both skills and the six agents.
- **As single skills with `npx skills add`:** the skills only. `subagent-delegation`
  then uses a general-purpose subagent and sets its model from a table.

## ChatGPT and Codex

Install `org-agents-gpt` instead, not both. Agent files like these are a Claude
feature, and a plugin with an `agents/` folder fails the ChatGPT import, so the
two editions are separate plugins.

## License

MIT.
