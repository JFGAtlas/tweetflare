# Architecture

TweetFlare has four layers:

1. Data source: Firecrawl scrape or pasted tweet/comment text.
2. Parser: normalizes markdown or pasted blocks into a `TweetPost` and `Comment` list.
3. Analyzer: scores hooks, clusters comment directions, maps user intent, and generates recommendations.
4. Web UI: renders scores, charts, examples, risks, and next-post strategy.

```text
tweet URL -> Firecrawl -> parser -> analyzer -> dashboard
                |
                +-> paste fallback
```

The analyzer is deterministic by default so the open-source project works without paid AI APIs. An optional LLM writer can be added later for narrative polishing.

## X Algorithm Mapping

TweetFlare references the public `xai-org/x-algorithm` repository as a conceptual guide:

- Phoenix predicts multiple engagement actions such as like, repost, reply, and click.
- Weighted scoring combines positive actions, deeper consumption signals, and negative feedback signals.
- Author diversity can attenuate repeated exposure from the same author.
- Filters remove previously seen, duplicate, muted, blocked, or otherwise ineligible posts.

TweetFlare turns those public concepts into explainable creator metrics. It estimates whether the comment section is producing reply, repost/share, click/dwell, or negative-feedback signals, then turns the result into next-post advice.
