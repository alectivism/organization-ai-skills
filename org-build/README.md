# org-build

Two skills for anyone who builds pages and tools with an agent: one keeps a page from looking machine-made, the other writes a project skill that runs your app and saves proof that it works. For Claude, ChatGPT, and Codex. Part of [organization-ai-skills](https://github.com/alectivism/organization-ai-skills).

## Install

```bash
# Claude Code 2.1.275 or later
claude plugin install org-build --marketplace alectivism/organization-ai-skills
# Codex
codex plugin marketplace add alectivism/organization-ai-skills && codex plugin add org-build@organization-ai-skills
```

One skill in any agent: `npx skills add alectivism/organization-ai-skills --skill ui-design` (needs Node.js). Remove the plugin with `claude plugin uninstall org-build@organization-ai-skills` or `codex plugin remove org-build@organization-ai-skills`.

## Skills (2)

| Skill | What it does |
|---|---|
| `ui-design` | Rules for a page or screen that looks designed on purpose and has one clear next step. Sets up a `DESIGN.md` of under 40 lines at the project root, then has a fresh subagent judge the finished page without seeing the code |
| `create-verification-skill` | Writes a `verify-<app>` skill inside one project that starts the app, uses it the way a person would, saves evidence, and cleans up. Runs that skill once to prove it, and later audits it when the project changes |

Use them in order: `ui-design` while you build, `create-verification-skill` once the thing runs and you want every later change checked the same way.

## What they write

- `ui-design`: `DESIGN.md` at the project root, with your reference site, typefaces, and exact colors. If your organization has a filled-in `brand-voice` skill, its colors, fonts, and logo rules go there and win over the defaults.
- `create-verification-skill`: a skill folder in `<project>/.claude/skills/verify-<app>/` for Claude Code, or `<project>/.agents/skills/verify-<app>/` for Codex and other agents, with a `features/` map and evidence saved under a folder such as `<project>/verification-evidence/<run-id>/`. It asks before any write that reaches other people or shared data. Its maintenance pass edits only the verification skill's folder, never product code.

## What you need

- For the critic: a subagent, or a second chat, with a browser tool (Playwright, Claude in Chrome, or a built-in browser). The page has to open without signing in.
- Nothing else. There are no scripts to install.

The critic is a brief in `skills/ui-design/references/critic-brief.md`, not an agent file, because a plugin with an `agents/` folder fails the ChatGPT import.

## Credits

`create-verification-skill` is adapted from two skills in pstack by Lauren Tan ([cursor/plugins](https://github.com/cursor/plugins), MIT License). Its license notice is in the skill's folder.

## Related plugins

- **org-agents** (Claude) or **org-agents-gpt** (Codex): workers for the reading and checking
- **org-content**: `factual-accuracy` before a page with numbers or names goes live

## License

MIT.
