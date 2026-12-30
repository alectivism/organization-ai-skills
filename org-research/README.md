# org-research

Cited web research, LinkedIn and Reddit lookups, and ranked prospect lists. For Claude,
ChatGPT, and Codex. Part of
[organization-ai-skills](https://github.com/alectivism/organization-ai-skills).

Fill in the `org-context` template skill first if you want `lead-research` to know your
buyer titles and what you actually sell. Everything here works without it.

## Install

```bash
# Claude Code 2.1.275 or later
claude plugin install org-research --marketplace alectivism/organization-ai-skills
# Codex
codex plugin marketplace add alectivism/organization-ai-skills && codex plugin add org-research@organization-ai-skills
```

## Skills (5)

| Skill | What it does |
|---|---|
| `research` | Cited web research: sources named, dated, and attributed, conflicts shown both ways |
| `search-and-scrape` | Starts with the built-in search and fetch, then picks a connector for the gap that is left (Jina Reader, parallel-search, Exa, Perplexity, Firecrawl) |
| `linkedin-scrape` | Profiles, posts, companies, and people. Public results first, the LinkedIn MCP for small batches, Apify for bulk or contact-enrichment work |
| `reddit-scrape` | Posts and comments by post, subreddit, user, or keyword. Tavily for quick reads, Apify for full comment trees, votes, and listings |
| `lead-research` | Turns a target profile or company name into a ranked, evidence-backed prospect list with the right person to contact. Read-only against your CRM |

## Related plugins

- **org-agents**: delegate a multi-source research sweep to a cheaper worker model
- **org-content**: draft from what the research found
- **org-meetings**: `research-brief` for a briefing built off one research question

## License

MIT.
