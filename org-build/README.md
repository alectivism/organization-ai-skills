# org-build

For people who build pages and tools with an agent, for Claude and ChatGPT/Codex. Part of
[organization-ai-skills](https://github.com/alectivism/organization-ai-skills).

## Install

```bash
# Claude Code 2.1.275 or later
claude plugin install org-build --marketplace alectivism/organization-ai-skills
# Codex
codex plugin marketplace add alectivism/organization-ai-skills && codex plugin add org-build@organization-ai-skills
```

## Skills (2)

| Skill | What it does |
|---|---|
| `ui-design` | Rules for a page or screen that looks designed on purpose, with one clear next step. Sets up a short `DESIGN.md` for the project. Ships a brief for a critic that judges the finished page without seeing the code |
| `create-verification-skill` | Writes a skill for one project that starts the app, uses it the way a person would, and saves proof. Also keeps that skill up to date |

They work in order: `ui-design` while you build, `create-verification-skill` once the thing
runs and you want every later change checked the same way.

## What you need

- A subagent or a second chat with a browser tool for the critic (Playwright, Claude in
  Chrome, or a built-in browser). The page has to open without signing in.
- Nothing else. There are no scripts to install.

The critic is a brief in `skills/ui-design/references/critic-brief.md`, not an agent file,
because a plugin with an `agents/` folder fails the ChatGPT import.

## Credits

`create-verification-skill` is adapted from two skills in pstack by Lauren Tan
([cursor/plugins](https://github.com/cursor/plugins), MIT License). Its license notice is in
the skill's folder.

## Related plugins

- **org-agents** (Claude) or **org-agents-gpt** (Codex): workers for the reading and checking
- **org-content**: `factual-accuracy` before a page with numbers or names goes live

## License

MIT.
