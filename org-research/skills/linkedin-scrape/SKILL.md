---
name: linkedin-scrape
description: "Find LinkedIn profiles, posts, companies, and people. Uses public web results when they are enough, the LinkedIn MCP for small batches, and Apify for bulk research or contact enrichment. Use for \"find this person on LinkedIn\", \"who is the head of marketing at\", \"get their LinkedIn posts\", or \"pull LinkedIn profiles for this list\". For ranked prospect lists, use lead-research."
metadata:
  status: ready
allowed-tools:
  - mcp__linkedin__*
  - mcp__claude_ai_Apify__*
  - mcp__apify__*
---

# LinkedIn

For a quick public fact (a title, a company page), try the built-in web search first. Search results often show enough without opening LinkedIn. If they are blocked or incomplete, use the LinkedIn MCP for normal, small-batch research. Use Apify for large or recurring batches, verified email/phone enrichment, exact company-URL employee searches, or work that must avoid a personal LinkedIn session.

Keep MCP calls serialized, request only needed sections, and pace small batches. Confirm before messaging or connection requests.

If LinkedIn shows a rate limit or a security check, stop the batch. Report what was finished and what was not, and go on only after the user has restored access.

- MCP connected: read `references/linkedin-mcp.md`.
- MCP unavailable, or Apify is the better fit: read `references/apify-fallback.md`.
