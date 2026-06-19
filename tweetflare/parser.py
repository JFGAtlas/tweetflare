from __future__ import annotations

import re
from urllib.parse import urlparse

from .models import Comment, TweetPost


METRIC_RE = re.compile(r"(?P<num>[\d,.]+)\s*(?P<unit>[KkMm万億亿]?)\s*(?P<label>likes?|reposts?|retweets?|replies|views|赞|转发|回复|浏览)")


def tweet_id_from_url(url: str) -> str | None:
    parsed = urlparse(url)
    parts = [part for part in parsed.path.split("/") if part]
    for index, part in enumerate(parts):
        if part in {"status", "statuses"} and index + 1 < len(parts):
            return parts[index + 1]
    return None


def compact_number(value: str, unit: str) -> int:
    base = float(value.replace(",", ""))
    multipliers = {
        "k": 1_000,
        "K": 1_000,
        "m": 1_000_000,
        "M": 1_000_000,
        "万": 10_000,
        "亿": 100_000_000,
        "億": 100_000_000,
    }
    return int(base * multipliers.get(unit, 1))


def extract_metrics(text: str) -> dict[str, int]:
    metrics = {"likes": 0, "reposts": 0, "replies": 0, "views": 0}
    for match in METRIC_RE.finditer(text):
        label = match.group("label").lower()
        value = compact_number(match.group("num"), match.group("unit"))
        if label in {"like", "likes", "赞"}:
            metrics["likes"] = max(metrics["likes"], value)
        elif label in {"repost", "reposts", "retweet", "retweets", "转发"}:
            metrics["reposts"] = max(metrics["reposts"], value)
        elif label in {"replies", "回复"}:
            metrics["replies"] = max(metrics["replies"], value)
        elif label in {"views", "浏览"}:
            metrics["views"] = max(metrics["views"], value)
    return metrics


def clean_line(line: str) -> str:
    line = re.sub(r"\s+", " ", line or "").strip()
    line = re.sub(r"^[-*>#\s]+", "", line).strip()
    return line


def useful_line(line: str) -> bool:
    if len(line) < 3:
        return False
    lower = line.lower()
    blocked = {
        "log in",
        "sign up",
        "javascript",
        "privacy policy",
        "terms of service",
        "cookie",
        "广告",
        "登录",
        "注册",
    }
    return not any(item in lower for item in blocked)


def parse_pasted_text(tweet_url: str, text: str, max_replies: int = 300) -> tuple[TweetPost, list[Comment]]:
    lines = [clean_line(line) for line in text.splitlines()]
    lines = [line for line in lines if useful_line(line)]
    if not lines:
        lines = ["Paste tweet text and replies here, or configure Firecrawl to scrape the link."]

    post_lines: list[str] = []
    comment_lines: list[str] = []
    mode = "post"
    for line in lines:
        lower = line.lower()
        if lower in {"replies:", "comments:", "评论:", "评论"}:
            mode = "comments"
            continue
        if re.match(r"^(reply|comment|评论)\s*[:#-]", lower):
            mode = "comments"
            line = re.sub(r"^(reply|comment|评论)\s*[:#-]\s*", "", line, flags=re.I)
        if mode == "post" and len(post_lines) < 8:
            post_lines.append(line)
        else:
            comment_lines.append(line)

    metrics = extract_metrics("\n".join(lines))
    post_text = " ".join(post_lines).strip() or lines[0]
    comments = [Comment(text=line) for line in comment_lines[:max_replies] if len(line) >= 3]
    post = TweetPost(
        url=tweet_url,
        tweet_id=tweet_id_from_url(tweet_url),
        text=post_text,
        **metrics,
    )
    return post, comments


def parse_firecrawl_markdown(tweet_url: str, markdown: str, max_replies: int = 300) -> tuple[TweetPost, list[Comment]]:
    lines = [clean_line(line) for line in markdown.splitlines()]
    lines = [line for line in lines if useful_line(line)]
    joined = "\n".join(lines)
    metrics = extract_metrics(joined)

    content_lines = [
        line
        for line in lines
        if not METRIC_RE.search(line)
        and not line.startswith("http")
        and len(line) > 5
        and "@" not in line[:2]
    ]
    post_text = " ".join(content_lines[:4]).strip() or "Tweet text was not clearly visible in the scrape."

    comments: list[Comment] = []
    seen: set[str] = set()
    for line in content_lines[4:]:
        key = re.sub(r"\W+", "", line.lower())[:120]
        if key in seen or line in post_text:
            continue
        seen.add(key)
        comments.append(Comment(text=line))
        if len(comments) >= max_replies:
            break

    post = TweetPost(
        url=tweet_url,
        tweet_id=tweet_id_from_url(tweet_url),
        text=post_text,
        **metrics,
    )
    return post, comments

