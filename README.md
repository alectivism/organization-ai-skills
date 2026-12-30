# organization-ai-skills

Agent Skills for organizational knowledge work (marketing, communications, research, operations, and small builds), for **Claude and ChatGPT**. They use the open [Agent Skills](https://agentskills.io) standard (`SKILL.md`), so the same skill runs on both platforms unchanged.

The pack is 32 generic skills in seven installable plugins, plus two `templates/` you fill in for your own organization. Built by [@alectivism](https://github.com/alectivism); derived from the [maven-template](https://github.com/alectivism/maven-template) skill pack. MIT.

## Install

Copy one line. It adds this repo and installs the plugin, with nothing to clone and no account needed.

| Plugin | Claude Code (terminal) | Codex (terminal) |
|---|---|---|
| **org-research** | `claude plugin install org-research --marketplace alectivism/organization-ai-skills` | `codex plugin marketplace add alectivism/organization-ai-skills && codex plugin add org-research@organization-ai-skills` |
| **org-agents** (Claude)<br>**org-agents-gpt** (Codex) | `claude plugin install org-agents --marketplace alectivism/organization-ai-skills` | `codex plugin marketplace add alectivism/organization-ai-skills && codex plugin add org-agents-gpt@organization-ai-skills` |
| **org-content** | `claude plugin install org-content --marketplace alectivism/organization-ai-skills` | `codex plugin marketplace add alectivism/organization-ai-skills && codex plugin add org-content@organization-ai-skills` |
| **org-meetings** | `claude plugin install org-meetings --marketplace alectivism/organization-ai-skills` | `codex plugin marketplace add alectivism/organization-ai-skills && codex plugin add org-meetings@organization-ai-skills` |
| **org-ops** | `claude plugin install org-ops --marketplace alectivism/organization-ai-skills` | `codex plugin marketplace add alectivism/organization-ai-skills && codex plugin add org-ops@organization-ai-skills` |
| **org-build** | `claude plugin install org-build --marketplace alectivism/organization-ai-skills` | `codex plugin marketplace add alectivism/organization-ai-skills && codex plugin add org-build@organization-ai-skills` |

The Claude line needs Claude Code 2.1.275 or later (`claude update`). Inside a Claude Code session, `/plugin install org-research --marketplace alectivism/organization-ai-skills` does the same. Start a new session afterwards.

**One skill, in any agent** (Claude Code, Codex, Cursor, and others; needs Node.js):

```bash
npx skills add alectivism/organization-ai-skills --skill ui-design
```

Add `-g` to install it for every project, and `-a claude-code` or `-a codex` to pick the agent. Two names exist in both agent plugins. This command gives you the Claude edition of `subagent-delegation` and `war-council`; for the Codex edition use `npx skills add https://github.com/alectivism/organization-ai-skills/tree/main/org-agents-gpt --skill subagent-delegation -a codex`.

**ChatGPT desktop app:** Settings → Plugins → Add marketplace / Import from GitHub, with `https://github.com/alectivism/organization-ai-skills`. For one skill, go to chatgpt.com/skills → Create → Upload and choose the skill's folder.

**Claude desktop app and claude.ai:** an admin connects a private fork for the whole organization ([below](#deploy-to-your-organization-admins)). For one skill, zip its folder, go to claude.ai/plugins, click **Add**, then **Upload plugin**.

**What each route includes**

| Route | Skills | The six `org-agents` workers | Updates |
|---|---|---|---|
| Plugin in Claude Code | yes | yes | `claude plugin marketplace update organization-ai-skills`, then `claude plugin update <plugin>@organization-ai-skills` |
| Plugin in Codex or ChatGPT | yes | no; `org-agents-gpt` has a script that installs ten Codex agents | `codex plugin marketplace upgrade` |
| One skill with `npx skills` | that skill | no | `npx skills update` |

## Plugins

| Plugin | Skills | Suggested default |
|---|---|---|
| **org-research** | research, search-and-scrape, linkedin-scrape, reddit-scrape, lead-research | preinstall |
| **org-agents** | subagent-delegation, war-council, plus six worker agents | preinstall |
| **org-agents-gpt** | the ChatGPT and Codex edition of org-agents | preinstall |
| **org-content** | content-draft, content-strategy, press-release, case-study, email-draft, event-promo, audience-personas, personal-writing-style, factual-accuracy | available |
| **org-meetings** | briefing-prep, meeting-followup, research-brief, slack-summary, daily-briefing, weekly-agenda, meeting-commitments | available |
| **org-ops** | asana-task, document-find, document-storage, launch-strategy, zapier-workflow-builder, obsidian-setup, propose-skill-edit | available |
| **org-build** | ui-design, create-verification-skill | available |

`org-agents` and `org-agents-gpt` are the same two skills built for different apps. Install one or the other, never both. Claude users take `org-agents`, which has six worker agents. ChatGPT and Codex users take `org-agents-gpt`, which picks the current GPT model for each worker. They are separate because a plugin with an `agents/` folder fails the ChatGPT import.

## Templates

`templates/org-context` and `templates/brand-voice` are fill-in files, outside every plugin. `org-context` holds your structure, teams, programs, tools, and key people. `brand-voice` holds naming, colors, fonts, and tone. Get one, open it in Claude or ChatGPT, paste your organization's real details, and ask the model to fill the `[BRACKETED]` slots:

```bash
npx skills add https://github.com/alectivism/organization-ai-skills/tree/main/templates --skill brand-voice
```

The content skills use them when they are there, and fall back to plain defaults when they are not.

Each has more than text. `brand-voice` includes `scripts/lint.py`, a linter for your organization's copy. Its word lists and naming rules live in an editable `references/lint-rules.json`, not in the script. `org-context` includes a header-only `staff-directory.example.csv` and a documented `.meta.json`, so you can keep a synced staff list instead of a hand-made one.

Filling these in makes them confidential. Keep your copies in your private fork, and run the leak check below before sending anything upstream.

## Deploy to your organization (admins)

Both platforms let an admin push these plugins to everyone, preinstall some and offer others per team, and update by pushing to a repo. The mechanics differ.

### First: fork to a private repo

Claude org marketplaces **require a private or internal repo**; public repos are rejected. ChatGPT can import from public or private. So fork this pack into a **private** repo in your org (for example `your-org/ai-skills`) and connect that fork. Keep the plugin folders inside the repo with relative `source` paths (already set here); Claude's org sync will not fetch plugins from an external repo.

### Claude (Team / Enterprise)

1. Enable **Cowork** and **Skills** for the org; both are required for plugin marketplaces.
2. Go to **Organization settings → Plugins** (`claude.ai/admin-settings/plugins`), create a marketplace, and **connect your private GitHub fork**. Cowork syncs the plugins from it.
3. For each plugin, set an **installation preference**: `Installed by default`, `Available for install`, `Required`, or `Not available`. A good start: org-research and org-agents `Installed by default`; org-content, org-meetings, org-ops, org-build `Available`.
4. **Enterprise group overrides:** override the org-wide preference per group. Auto-install org-content for Marketing, leave it Available for everyone else, hide org-ops from teams that do not need it. Resolution order is group, then org-wide, then the marketplace default, and overrides persist across re-syncs.
5. **Updates:** bump a plugin's `version` and merge a pull request to the default branch. With auto-sync on, the marketplace updates automatically; direct pushes do not trigger it, and you can always click **Update** to sync manually. Members cannot edit org-managed plugins, so your version stays the source of truth.

Caveat: org-provisioned plugins install cleanly in Claude Cowork, desktop, and web, but the **Claude Code CLI** currently may not auto-install them ([issue #45323](https://github.com/anthropics/claude-code/issues/45323)); CLI users may need `/plugin marketplace add` plus `/plugin install` once.

### ChatGPT (Enterprise / Edu)

1. Plugins are **off by default** on Enterprise. Enable them in **Workspace settings → Permissions & Roles**, for the whole workspace or specific roles (RBAC).
2. In **Workspace settings → Plugins**, import from your GitHub fork and set each plugin's policy: **available to install** or **installed by default**, for the workspace or per role. This mirrors the `policy.installation` values in `.agents/plugins/marketplace.json`.
3. **Plugin sharing** (members sharing and installing workspace plugins) is off by default on Enterprise; contact your OpenAI account team to enable it. It is on by default for Edu.
4. **Updates:** re-import or re-sync from the fork after you push a new version. The managed workspace-skills library is upload-based, so the plugin-marketplace route is what gives you repo-driven updates.

### Recommended split

Preinstall **org-research** (everyone researches) and **org-agents** (delegation saves cost for everyone). Offer **org-content**, **org-meetings**, **org-ops**, and **org-build** per team. Distribute your filled-in `org-context` and `brand-voice` the way you distribute other skills, or bake them into a private `org-essentials` plugin inside your fork so everyone gets your org's context and brand by default.

## Skills

- **org-research:** research (cited web research), search-and-scrape (built-in tools first, then Jina Reader, parallel-search, Exa, Perplexity, or Firecrawl for what is missing), linkedin-scrape, reddit-scrape, lead-research (ranked prospect lists, read-only against your CRM).
- **org-content:** content-draft, content-strategy, press-release, case-study, email-draft, event-promo, audience-personas (name the audience and the persona applies itself), personal-writing-style (an individual's voice, with a linter for AI tells and an editable word list), factual-accuracy (the gate before anything ships, with a claim scanner).
- **org-meetings:** briefing-prep, meeting-followup, research-brief, slack-summary, daily-briefing, weekly-agenda, meeting-commitments (a ledger of what you promised, across meetings, over time).
- **org-ops:** asana-task, document-find (where is it), document-storage (read, edit, upload, and local sync across Microsoft 365 or Google Drive), launch-strategy, zapier-workflow-builder, obsidian-setup, propose-skill-edit (how staff with no GitHub seat get a wrong skill fixed; its `apply` step refuses anything but a text edit).
- **org-agents:** subagent-delegation (sends gathering, reading, and bulk work to cheaper models, says when not to delegate, and moves up to a stronger model only for a stated reason), war-council (a panel of opinionated personas that argue before you commit, or judge competing drafts), and six worker agents: org-researcher, org-summarizer, org-bulk-worker, org-fact-checker, org-problem-solver, org-verifier.
- **org-agents-gpt:** the same two skills for ChatGPT and Codex, with `agents/openai.yaml` definitions and ten agent templates that `scripts/install-codex-agents.sh` installs and pins to the newest Astra, Sol, and Luna models.
- **org-build:** ui-design (rules and a short `DESIGN.md` so a page looks designed on purpose, plus a brief for a critic that sees only the finished page), create-verification-skill (writes a skill for one project that runs the app and saves proof that it works).

### Two skills worth making mandatory

`factual-accuracy` (org-content) and `subagent-delegation` (org-agents) are the two that
change behavior rather than adding a capability. The first refuses any claim with no
source read in the session, because recall is not a source. The second keeps gathering
and bulk work off your most expensive model. Both are cheap to preinstall and hard to
remember to invoke by hand.

## Validating a fork

`scripts/validate.py` checks what breaks an install: frontmatter that a strict YAML parser
rejects (Codex then skips the whole plugin silently), a `name:` that does not match its
folder, a `.codex-plugin/` directory or an `interface` object in a `plugin.json` (both fail
the ChatGPT import), an `agents/` folder inside a plugin the ChatGPT manifest ships, a
missing `LICENSE` or `README.md`, a plugin that no manifest lists, versions that disagree,
and a skill that names a file its own folder does not have.

It also looks for private content, which matters most in a fork. Once `org-context` and
`brand-voice` hold real staff, numbers, and internal paths, that content must not travel
back to a public repo. It flags email addresses, phone numbers, home folders, keys, and
flags that switch off an agent's permission prompts. Give it your own names in a file
that you keep outside the repo, one per line:

```bash
python3 scripts/validate.py                                    # everything, exit 1 on any finding
python3 scripts/validate.py --leaks --names ~/our-names.txt    # private content only, your names included
python3 -m unittest discover tests                             # the scripts' own tests
python3 scripts/test_installs.py                               # install every plugin and skill in empty homes
```

`validate.py` needs PyYAML (`pip install pyyaml`). `test_installs.py` needs the `claude`,
`codex`, and `npx` commands and skips any that are missing; nothing signs in.
`scripts/rebuild_manifests.py` regenerates `MANIFEST.json` checksums for skills that have
one.

## Excluded

Some kinds of skill are left out on purpose:

- **A slide-deck builder:** it is inseparable from one real `.pptx` template, its master
  layouts, and its font and logo files.
- **Verified-fact catalogs:** an offerings catalog, a research library, a customer roster, a
  list of retired figures. These are pure organization data. `templates/org-context` gives
  you the shape to build your own.
- **A personal dashboard:** it has its own build pipeline, template, and releases, so it is
  a product, not a skill.
- **A scheduled pre-meeting brief:** it depends on one scheduled-task service and a bundled
  contact list. `briefing-prep` covers the manual version.
- **Email, calendar, and file skills for one tenant:** they are mostly account ids and
  folder names. `document-find` and `document-storage` cover the general part.
- **Setup kits and hooks for one company's computers:** they change settings on a person's
  machine, which a stranger should not have to trust.

## Credits

- `create-verification-skill`, the competing-drafts mode in `war-council`, the failure table
  in `propose-skill-edit`, the rerun rules in `zapier-workflow-builder`, and part of the
  writing linter are adapted from pstack by Lauren Tan
  ([cursor/plugins](https://github.com/cursor/plugins), MIT).
- Some of the linter's advisory words come from
  [blader/humanizer](https://github.com/blader/humanizer) by Siqi Chen (MIT).
- `war-council` started from Wade Foster's skill in
  [zapier/wade-skills](https://github.com/zapier/wade-skills) (MIT).

## License

MIT, see [LICENSE](LICENSE).
