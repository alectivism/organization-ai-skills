# organization-ai-skills

Skills that teach Claude, ChatGPT and Codex to do office work the careful way: research with sources, drafts in your organization's voice, meeting prep and follow-ups, tracked tasks, and pages that don't look machine-made. Each skill is a `SKILL.md` file in the open [Agent Skills](https://agentskills.io) format, so the same file runs in Claude and in ChatGPT.

## Install

Copy one line. It adds this repo as a marketplace and installs one plugin. Nothing to clone, no account to create.

| Plugin | Claude Code (terminal) | Codex (terminal) |
|---|---|---|
| **org-research** | `claude plugin install org-research --marketplace alectivism/organization-ai-skills` | `codex plugin marketplace add alectivism/organization-ai-skills && codex plugin add org-research@organization-ai-skills` |
| **org-agents** (Claude)<br>**org-agents-gpt** (Codex) | `claude plugin install org-agents --marketplace alectivism/organization-ai-skills` | `codex plugin marketplace add alectivism/organization-ai-skills && codex plugin add org-agents-gpt@organization-ai-skills` |
| **org-content** | `claude plugin install org-content --marketplace alectivism/organization-ai-skills` | `codex plugin marketplace add alectivism/organization-ai-skills && codex plugin add org-content@organization-ai-skills` |
| **org-meetings** | `claude plugin install org-meetings --marketplace alectivism/organization-ai-skills` | `codex plugin marketplace add alectivism/organization-ai-skills && codex plugin add org-meetings@organization-ai-skills` |
| **org-ops** | `claude plugin install org-ops --marketplace alectivism/organization-ai-skills` | `codex plugin marketplace add alectivism/organization-ai-skills && codex plugin add org-ops@organization-ai-skills` |
| **org-build** | `claude plugin install org-build --marketplace alectivism/organization-ai-skills` | `codex plugin marketplace add alectivism/organization-ai-skills && codex plugin add org-build@organization-ai-skills` |

The Claude line needs Claude Code 2.1.275 or later (`claude update`). Inside a Claude Code session, `/plugin install org-research --marketplace alectivism/organization-ai-skills` does the same. Start a new session afterwards.

**Upgrading from 1.1.0 with Codex agents installed:** rerun the agent installer with `--sync` (`install-codex-agents.sh --sync`, in `org-agents-gpt/skills/subagent-delegation/scripts/`). The 1.1.0 installer could pick an older model (GPT-6 Astra over 6.2) and put `org-verifier` on the frontier tier. Details in the [org-agents-gpt README](org-agents-gpt/README.md).

### Other ways to install

**One skill, in any agent** (Claude Code, Codex, Cursor, and others; needs Node.js):

```bash
npx skills add alectivism/organization-ai-skills --skill ui-design
```

Add `-g` to install it for every project, and `-a claude-code` or `-a codex` to pick the agent. Two skill names exist in both agent plugins. This command gives you the Claude edition of `subagent-delegation` and `war-council`; for the Codex edition use `npx skills add https://github.com/alectivism/organization-ai-skills/tree/main/org-agents-gpt --skill subagent-delegation -a codex`.

**ChatGPT desktop app:** Settings → Plugins → Add marketplace / Import from GitHub, with `https://github.com/alectivism/organization-ai-skills`. For one skill, go to chatgpt.com/skills → Create → Upload and choose the skill's folder.

**Claude desktop app and claude.ai:** an admin connects a private fork for the whole organization ([see below](#deploy-to-your-organization-admins)). For one skill, zip its folder, go to claude.ai/plugins, click **Add**, then **Upload plugin**.

### What each route includes, and how to update or remove it

| Route | Skills | The six `org-agents` workers | Update | Remove |
|---|---|---|---|---|
| Plugin in Claude Code | yes | yes | `claude plugin marketplace update organization-ai-skills`, then `claude plugin update <plugin>@organization-ai-skills` | `claude plugin uninstall <plugin>@organization-ai-skills` |
| Plugin in Codex or ChatGPT | yes | no; `org-agents-gpt` has a script that installs ten Codex agents | `codex plugin marketplace upgrade` | `codex plugin remove <plugin>@organization-ai-skills` |
| One skill with `npx skills` | that skill | no | `npx skills update` | `npx skills remove <skill>` |

Removing `org-agents-gpt` leaves the Codex agent files in `~/.codex/agents/`. Delete those ten `.toml` files by hand if you installed them.

## What it needs, runs, and writes

- **Needs:** Claude Code 2.1.275 or later, or the Codex CLI, or the ChatGPT desktop app. Node.js only for `npx skills`. Python 3 for the scripts that some skills ship. Bash, and optionally `jq`, for the Codex agent installer.
- **Connectors:** skills that read mail, calendars, chat, meeting notes, Asana, or cloud files work only through a connector you have already set up in your agent. The research skills start with the agent's built-in search and fetch, and use Apify, Tavily, Exa, Perplexity, Firecrawl, Jina Reader, parallel-search, or a LinkedIn MCP only if you have connected them.
- **Runs:** most skills are instructions with no code. Seven local scripts ship with them: `claim-scan.py`, two `lint.py` linters, `ledger.py`, `vault.py`, `proposal.py`, and `install-codex-agents.sh`. None of them uploads anything. `proposal.py` runs local `git` and checks `gh auth status`.
- **Sends:** nothing on its own. Anything that leaves your machine goes through a connector your agent calls, under that agent's own permission prompts.
- **Writes**, only when you use that skill:
  - `meeting-commitments`: a ledger in `~/open-loops` (or the `--root` you pick at `ledger.py init`).
  - `propose-skill-edit`: proposals in `~/Documents/skill-proposals` (or `SKILL_PROPOSAL_DIR`).
  - `ui-design`: a `DESIGN.md` at your project root.
  - `create-verification-skill`: a `verify-<app>` skill inside your project.
  - `obsidian-setup`: an `.obsidian` folder in the notes folder you choose. Moves and tags are a dry run unless you pass `--apply`, and never overwrite.
  - The Codex agent installer: ten `.toml` files in `~/.codex/agents/`. It never overwrites an existing file.

## Plugins and skills

The pack is 32 skills in seven plugins, plus two templates you fill in for your own organization. Each plugin's README lists what its skills do.

| Plugin | Skills |
|---|---|
| [**org-research**](org-research/README.md) | `research` (cited web research), `search-and-scrape` (built-in tools first, then a connector for the gap), `linkedin-scrape`, `reddit-scrape`, `lead-research` (ranked prospect lists, read-only against your CRM) |
| [**org-agents**](org-agents/README.md) | `subagent-delegation` (sends gathering, reading, and bulk work to cheaper models, says when not to delegate, moves to a stronger model only for a stated reason), `war-council` (a panel of personas that argue before you commit, or judge competing drafts), and six worker agents: `org-researcher`, `org-summarizer`, `org-bulk-worker`, `org-fact-checker`, `org-problem-solver`, `org-verifier` |
| [**org-agents-gpt**](org-agents-gpt/README.md) | The same two skills for ChatGPT and Codex, with `agents/openai.yaml` definitions and ten agent templates that `install-codex-agents.sh` installs and pins to the newest Astra, Sol, and Luna models |
| [**org-content**](org-content/README.md) | `content-draft`, `content-strategy`, `press-release`, `case-study`, `email-draft`, `event-promo`, `audience-personas` (name the audience and the persona applies itself), `personal-writing-style` (one person's voice, with a linter for AI tells and an editable word list), `factual-accuracy` (the check before anything ships, with a claim scanner) |
| [**org-meetings**](org-meetings/README.md) | `briefing-prep`, `meeting-followup`, `research-brief`, `slack-summary`, `daily-briefing`, `weekly-agenda`, `meeting-commitments` (a ledger of what you promised, across meetings, over time) |
| [**org-ops**](org-ops/README.md) | `asana-task`, `document-find` (where is it), `document-storage` (read, edit, upload, and local sync across Microsoft 365 or Google Drive), `launch-strategy`, `zapier-workflow-builder`, `obsidian-setup`, `propose-skill-edit` (how staff with no GitHub seat get a wrong skill fixed; its `apply` step refuses anything but a text edit) |
| [**org-build**](org-build/README.md) | `ui-design` (rules and a short `DESIGN.md` so a page looks designed on purpose, plus a brief for a critic that sees only the finished page), `create-verification-skill` (writes a skill for one project that runs the app and saves proof that it works) |

`org-agents` and `org-agents-gpt` are the same two skills built for different apps. Install one, never both. Claude users take `org-agents`, which has six worker agents. ChatGPT and Codex users take `org-agents-gpt`, which picks the current GPT model for each worker. They are separate because a plugin with an `agents/` folder fails the ChatGPT import.

### Two skills worth making mandatory

`factual-accuracy` (org-content) and `subagent-delegation` (org-agents) change how the agent behaves instead of adding a task it can do. The first refuses any claim with no source read in the session, because recall is not a source. The second keeps gathering and bulk work off your most expensive model. Both are cheap to preinstall and easy to forget to invoke by hand.

## Templates for your organization

`templates/org-context` and `templates/brand-voice` are fill-in skills that sit outside every plugin. `org-context` holds your structure, teams, programs, tools, and key people. `brand-voice` holds naming, colors, fonts, and tone. Get one, open it in Claude or ChatGPT, paste your organization's real details, and ask the model to fill the `[BRACKETED]` slots:

```bash
npx skills add https://github.com/alectivism/organization-ai-skills/tree/main/templates --skill brand-voice
```

The content skills use them when they are installed, and fall back to plain defaults when they are not.

- `brand-voice` includes `scripts/lint.py`, a linter for your organization's copy. Its word lists and naming rules live in `references/lint-rules.example.json`; copy it to `lint-rules.json` and edit that.
- `org-context` includes a header-only `staff-directory.example.csv` and a documented `staff-directory.meta.example.json`, so you can keep a synced staff list instead of a hand-made one.

Filled in, these files are confidential. Keep your copies in your private fork, and run the leak check under [Validating a fork](#validating-a-fork) before sending anything upstream.

## Deploy to your organization (admins)

Both platforms let an admin push these plugins to everyone, preinstall some, offer others per team, and update by pushing to a repo. The mechanics differ.

### First: fork to a private repo

Claude org marketplaces **require a private or internal repo**; public repos are rejected. ChatGPT can import from public or private. So fork this pack into a **private** repo in your org (for example `your-org/ai-skills`) and connect that fork. Keep the plugin folders inside the repo with relative `source` paths (already set here); Claude's org sync will not fetch plugins from an external repo.

### Claude (Team / Enterprise)

1. Enable **Cowork** and **Skills** for the org; both are required for plugin marketplaces.
2. Go to **Organization settings → Plugins** (`claude.ai/admin-settings/plugins`), create a marketplace, and **connect your private GitHub fork**. Cowork syncs the plugins from it.
3. For each plugin, set an **installation preference**: `Installed by default`, `Available for install`, `Required`, or `Not available`. See [Recommended split](#recommended-split) for a starting point.
4. **Enterprise group overrides:** override the org-wide preference per group. For example, auto-install org-content for Marketing, leave it Available for everyone else, and hide org-ops from teams that don't need it. Resolution order is group, then org-wide, then the marketplace default, and overrides persist across re-syncs.
5. **Updates:** bump a plugin's `version` and merge a pull request to the default branch. With auto-sync on, the marketplace updates automatically; direct pushes do not trigger it, and you can always click **Update** to sync manually. Members cannot edit org-managed plugins, so your version stays the source of truth.

Known issue: org-provisioned plugins install cleanly in Claude Cowork, desktop, and web, but the **Claude Code CLI** may not auto-install them yet ([issue #45323](https://github.com/anthropics/claude-code/issues/45323)). CLI users may need `/plugin marketplace add` plus `/plugin install` once.

### ChatGPT (Enterprise / Edu)

1. Plugins are **off by default** on Enterprise. Enable them in **Workspace settings → Permissions & Roles**, for the whole workspace or specific roles (RBAC).
2. In **Workspace settings → Plugins**, import from your GitHub fork and set each plugin's policy: **available to install** or **installed by default**, for the workspace or per role. This mirrors the `policy.installation` values in `.agents/plugins/marketplace.json`.
3. **Plugin sharing** (members sharing and installing workspace plugins) is off by default on Enterprise; contact your OpenAI account team to enable it. It is on by default for Edu.
4. **Updates:** re-import or re-sync from the fork after you push a new version. The managed workspace-skills library is upload-based, so the plugin-marketplace route is what gives you repo-driven updates.

### Recommended split

Preinstall **org-research** (everyone researches) and **org-agents** or **org-agents-gpt** (delegation saves cost for everyone): `Installed by default`. Offer **org-content**, **org-meetings**, **org-ops**, and **org-build** per team: `Available for install`. The ChatGPT manifest already sets these policies.

Distribute your filled-in `org-context` and `brand-voice` the way you distribute other skills, or bake them into a private `org-essentials` plugin inside your fork so everyone gets your org's context and brand by default.

## Validating a fork

`scripts/validate.py` checks what breaks an install:

- frontmatter that a strict YAML parser rejects (Codex then skips the whole plugin silently)
- a `name:` that does not match its folder
- a `.codex-plugin/` directory or an `interface` object in a `plugin.json` (both fail the ChatGPT import)
- an `agents/` folder inside a plugin the ChatGPT manifest ships
- a missing `LICENSE` or `README.md`, a plugin that no manifest lists, versions that disagree
- a skill that names a file its own folder does not have

It also looks for private content, which matters most in a fork. Once `org-context` and `brand-voice` hold real staff, numbers, and internal paths, that content must not travel back to a public repo. It flags email addresses, phone numbers, home folders, keys, and flags that switch off an agent's permission prompts. Give it your own names in a file that you keep outside the repo, one per line:

```bash
python3 scripts/validate.py                                    # everything, exit 1 on any finding
python3 scripts/validate.py --leaks --names ~/our-names.txt    # private content only, your names included
python3 -m unittest discover tests                             # the scripts' own tests
python3 scripts/test_installs.py                               # install every plugin and skill in empty homes
```

`validate.py` needs PyYAML (`pip install pyyaml`). `test_installs.py` needs the `claude`, `codex`, and `npx` commands and skips any that are missing; nothing signs in. `scripts/rebuild_manifests.py` regenerates `MANIFEST.json` checksums for skills that have one.

## Left out on purpose

- **A slide-deck builder:** it can't be separated from one real `.pptx` template, its master layouts, and its font and logo files.
- **Verified-fact catalogs:** an offerings catalog, a research library, a customer roster, a list of retired figures. These are pure organization data. `templates/org-context` gives you the shape to build your own.
- **A personal dashboard:** it has its own build pipeline, template, and releases, so it is a product, not a skill.
- **A scheduled pre-meeting brief:** it depends on one scheduled-task service and a bundled contact list. `briefing-prep` covers the manual version.
- **Email, calendar, and file skills for one tenant:** they are mostly account ids and folder names. `document-find` and `document-storage` cover the general part.
- **Setup kits and hooks for one company's computers:** they change settings on a person's machine, which a stranger should not have to trust.

## Credits

Built by [@alectivism](https://github.com/alectivism), derived from the [maven-template](https://github.com/alectivism/maven-template) skill pack.

- `create-verification-skill`, the competing-drafts mode in `war-council`, the failure table in `propose-skill-edit`, the rerun rules in `zapier-workflow-builder`, and part of the writing linter are adapted from pstack by Lauren Tan ([cursor/plugins](https://github.com/cursor/plugins), MIT).
- Some of the linter's advisory words come from [blader/humanizer](https://github.com/blader/humanizer) by Siqi Chen (MIT).
- `war-council` started from Wade Foster's skill in [zapier/wade-skills](https://github.com/zapier/wade-skills) (MIT).

## License

MIT, see [LICENSE](LICENSE).
