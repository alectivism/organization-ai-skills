---
name: search-and-scrape
description: Use before any web search, lookup, or page fetch to pick the right tool instead of defaulting to one. Starts with the built-in search and fetch, then picks a connector for the gap that is left, such as Jina Reader, parallel-search, Exa, Perplexity, Tavily, or Firecrawl. Sends LinkedIn and Reddit work to linkedin-scrape and reddit-scrape. Use for "search", "look up", "find out", "scrape", "fetch this page", "get this article".
metadata:
  status: ready
---

# Search and scrape

## Start with the built-in tools

- **You have the address:** open it with the built-in page fetch.
- **You need to find it:** use the built-in web search and open the best sources. A search snippet helps you find a page; it is not a source.
- **It may have changed** (prices, stock, job titles): read the seller's or publisher's own current page.
- **Stop when you have enough** reliable information. Use a connector only to fill a gap that matters, or when the user asks for it.

Some built-in fetch tools return a summary of the page, not the page. When you need exact wording or the whole text, use Jina Reader.

## Then pick a connector for the gap

Use only the ones connected in this session. If one that would help is missing, say what it would add and carry on with what you have.

| The gap | Use | Why |
|---|---|---|
| The fetch came back short, cut off, or as a summary | **Jina Reader** (`read_url`) | Clean text of a public page, with a free tier. Try it before anything that costs credits |
| Many searches or many pages at once, or results for another country | **parallel-search** (`web_search`, `web_fetch`) | Several queries or addresses in one call |
| Pages like this one, or a search by meaning when keywords return junk | **Exa** (`web_search_exa`) | Matches meaning; good for papers, companies, and niche sources |
| One cited answer to a question with several parts | **Perplexity** (`perplexity_ask`) | An answer with its sources |
| A long report from many sources | **Perplexity** (`perplexity_research`) | Slow and the most expensive; only for a real deep dive |
| A page built in the browser, a bot check, fields in a fixed format, or a whole site | **Firecrawl** | Runs the page like a browser. Costs credits |

Do not spend a deep research run on a question that one search answers.

**Before Firecrawl:** look for another source or a public data file first. Then start with the one page and the fields you need. Crawl more pages only when the task needs them. Its stealth mode costs several times a normal page.

If a gap is left after that, say what you could verify and what is still unavailable.

## Sites with their own skill

- **LinkedIn** (profiles, posts, people, companies): page readers are blocked. Use `linkedin-scrape`.
- **Reddit** (posts, comments, subreddits): most page readers are blocked, and so are the `.json` and `.rss` addresses without a sign-in. Use `reddit-scrape`.

Use public pages and connections the user has approved. If a signed-in session hits a security check or a rate limit, stop and tell the user.
