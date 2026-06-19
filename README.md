# TweetFlare

TweetFlare analyzes why a tweet went viral by combining the original post, its replies, audience intent, comment themes, hook structure, and next-post strategy.

It gives creators a clear dashboard for:

- Why the post spread
- What the comment section is really talking about
- Which audience segments showed up
- What users are asking for next
- Which follow-up posts, hooks, openings, and angles to publish

TweetFlare uses [Firecrawl](https://www.firecrawl.dev) for free-tier page scraping when `FIRECRAWL_API_KEY` is configured. If X/Twitter blocks scraping or hides replies behind login, users can paste the tweet and comments into the same dashboard and still get the full analysis.

The analysis is also informed by the public [xai-org/x-algorithm](https://github.com/xai-org/x-algorithm) repository. TweetFlare does not claim to replicate X's production ranking model, but it maps public For You concepts such as retrieval, filtering, Phoenix multi-action prediction, weighted scoring, author diversity, and negative feedback into creator-friendly diagnostics.

## Features

- Tweet URL input
- Firecrawl `/v1/scrape` integration
- Paste-mode fallback for X login walls
- Virality score, hook score, debate score, clarity score, and emotional score
- Comment direction clustering
- User intent and audience segment charts
- X algorithm signal cards for reply, repost/share, click/dwell, negative feedback, and author diversity
- High-frequency phrase extraction
- Detailed recommendations for next posts
- Ready-to-use hook/opening examples
- FastAPI backend and responsive Web UI
- Docker, CI, tests, and MIT license

## Quick Start

Static demo:

```text
https://jfgatlas.github.io/tweetflare/
```

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
tweetflare
```

Open:

```text
http://127.0.0.1:8765
```

## Firecrawl Setup

Create a free Firecrawl key and set:

```bash
export FIRECRAWL_API_KEY=fc-your-free-key
```

TweetFlare calls:

```http
POST https://api.firecrawl.dev/v1/scrape
Authorization: Bearer FIRECRAWL_API_KEY
```

with markdown output enabled. X/Twitter may still limit replies depending on login, region, and page state. For reliable creator workflows, paste exported or copied replies into the text box.

## Paste Format

```text
Your original tweet text goes here.

Replies:
How would you structure the first line?
This is true, but sometimes controversy attracts the wrong people.
求一个模板，尤其是开场怎么写。
```

## Docker

```bash
docker build -t tweetflare .
docker run --rm -p 8765:8765 --env-file .env tweetflare
```

## Why It Is Useful

Most social analytics tools count likes. TweetFlare looks at the conversation mechanics:

- Did the post create an information gap?
- Did comments ask for templates, examples, or proof?
- Did users agree, argue, tell stories, or signal buying intent?
- Can the creator turn the comment section into the next three posts?

## Roadmap

- Browser extension for copying visible replies
- Optional LLM report writer
- CSV/JSON comment import
- Multi-post comparison
- Creator playbook export

## License

MIT
