---
name: reddit-scrape
description: Find and read Reddit posts and comments by post, subreddit, user, or keyword. Uses public web results when they are enough, then the Tavily connector for quick reads, or Apify for full comment trees, votes, and listings. Use for "search Reddit", "get this Reddit post", "Reddit comments on", "what are people saying in r/", "browse Reddit".
metadata:
  status: ready
allowed-tools:
  - mcp__claude_ai_Tavily__*
  - mcp__tavily__*
  - mcp__claude_ai_Apify__*
  - mcp__apify__*
---

# Reddit search and scraping

Start with the built-in web search to find threads. A search result can name a thread, but a claim about the discussion needs the post or comment text. Reddit blocks most page readers, so use a connector when you need that text.

| Task | Use | Why |
|---|---|---|
| Find threads on a topic | Built-in search, then Tavily search | Fast; Tavily's free plan covers it |
| Quick read of one or a few threads | Tavily extract | The post plus the comments visible on the page |
| Full comment tree, nested replies, votes | Apify | Tavily skips collapsed "N more replies" and returns no votes |
| Subreddit or user listings, 10+ threads, sorting by top or new | Apify | Structured rows with votes and dates |

## Check which connector is there

Look at the tools in this session before the first call. Tavily's are named `tavily_search` and `tavily_extract`; Apify's are `call-actor` and `get-dataset-items`. In Claude Code they load on demand: search the tools for "tavily" or "apify call actor dataset" first. A sign-in or connection error on the first call also means it is not set up.

- **Both:** use the table.
- **Only Tavily:** use it. If the user needs votes, nested replies, or a listing, say that Tavily cannot return those and suggest Apify.
- **Only Apify:** use it.
- **Neither:** report what the built-in search found, then tell the user what each connector would add. Tavily and Apify both have free plans, and each needs an account and a connector in the app's settings.

## Tavily

- **Find threads:** `tavily_search` with the topic as `query` and `include_domains: ["reddit.com"]`. Add `time_range` (`week`, `month`, `year`) for recent talk.
- **Read a thread:** `tavily_extract` with `urls: ["<POST_URL>"]` and `extract_depth: "basic"`.
  - Leave `query` empty. It trims the page to matching snippets and drops most of the thread.
  - Skip the page navigation in the result.
  - A crosspost fails at `basic`. Try `extract_depth: "advanced"`, or read the original post's address.

## Apify

### Two steps for every scrape

1. **`call-actor`** with the actor and its input. Set `waitSecs: 45`, the maximum; it returns as soon as the run finishes. The response gives the dataset id (`defaultDatasetId` or `storages.datasets.default.id`), not the rows.
2. **`get-dataset-items`** with that id. Always pass `fields=`, because rows carry 20 to 30 columns, HTML bodies included.

### Primary actor: `harshmaur/reddit-scraper`

It costs $0.02 per run plus up to $0.002 per result, proxy included. 98% of all users' runs succeeded in the 30 days to 2026-12-30 (268,512 of 273,015, from Apify's public statistics).

- `startUrls`: a list of **objects**, `[{"url": "..."}]`. Plain strings fail. Takes post, subreddit, user, or search-page addresses.
- `searchTerms`: a list of strings. Use it instead of `startUrls` for a keyword search.
- `crawlCommentsPerPost` (default `false`): collect comment text.
- `maxCommentsPerPost` (default 200): the cap when collecting comments. Each comment is a billed result, so always set it.
- `maxPostsCount` (default 50): the cap **per address or keyword**, not per run. Ten subreddits at `10` can bill 100 posts. Use `1` for a single post.
- Only with `searchTerms`, ignored for `startUrls`: `searchSort` (relevance, hot, top, new, comments), `searchTime` (all, hour, day, week, month, year), `withinCommunity`.

Post only (`commentsCount` is still filled in):

```json
{"startUrls": [{"url": "<POST_URL>"}], "crawlCommentsPerPost": false, "maxPostsCount": 1}
```

Post and comments:

```json
{"startUrls": [{"url": "<POST_URL>"}], "crawlCommentsPerPost": true, "maxCommentsPerPost": 50, "maxPostsCount": 1}
```

Top of the week in two subreddits. The sort goes in the address (`/top/?t=day`, `week`, `month`, or `year`; `/new/`; `/hot/`):

```json
{"startUrls": [{"url": "https://www.reddit.com/r/espresso/top/?t=week"}, {"url": "https://www.reddit.com/r/coffee/top/?t=week"}], "maxPostsCount": 25, "crawlCommentsPerPost": false}
```

Keyword search:

```json
{"searchTerms": ["espresso machine reviews"], "maxPostsCount": 25, "searchSort": "top", "searchTime": "month"}
```

Rows have `dataType` `"post"` or `"comment"`:

- **Post:** `dataType, title, body, authorName, upVotes, commentsCount, images, galleryImages, videoUrl, contentUrl, postUrl, createdAt, flair, postType, communityName, id`
- **Comment:** `dataType, body, authorName, commentUpVotes, commentCreatedAt, parentId, url`

```
get-dataset-items  datasetId: <id>
  fields: "dataType,title,body,authorName,upVotes,commentsCount,images"                   # posts only
  fields: "dataType,title,body,authorName,upVotes,commentsCount,commentUpVotes,parentId"  # with comments
```

### Fallback actor: `trudax/reddit-scraper-lite`

Use it only when the first one fails. 60% of all users' runs succeeded in the same 30 days (121,449 of 202,839), and it charges proxy and compute on top of each result. It collects comments unless you set `skipComments: true`, and it returns votes and images only with `includeMediaLinks: true`.

```json
{"startUrls": [{"url": "<POST_URL>"}], "skipComments": true, "skipCommunity": true, "includeMediaLinks": true, "maxPostCount": 1, "maxItems": 1, "proxy": {"useApifyProxy": true, "apifyProxyGroups": ["RESIDENTIAL"]}}
```

Its fields are `dataType, title, body, username, communityName, createdAt, url, parentId`, plus `upVotes, numberOfComments, imageUrls` with `includeMediaLinks`.

## Things that go wrong

1. `startUrls` entries that are plain strings. This is the most common error.
2. Comments: off by default in the first actor, on in the fallback. Set it every time.
3. `get-dataset-items` may say "No approval received". The run still worked, so approve it or ask again for the same dataset. Start another paid run only when the first one failed or the input has to change.
4. Cost grows with comments: one post is about $0.02, with 50 comments about $0.12, with 500 about $1.02.
5. Reddit's `.rss` and `.json` addresses are blocked without a sign-in (403 when checked on 2026-12-30). Do not try them.
6. A crosspost has no body, only the original post's address. Scrape that address.
