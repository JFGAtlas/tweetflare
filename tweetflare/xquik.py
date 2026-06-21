from __future__ import annotations

import os
from collections.abc import Callable
from typing import Any

from .models import Comment, TweetPost
from .parser import tweet_id_from_url

API_KEY_ENV = "X_TWITTER_SCRAPER_API_KEY"


class XquikError(RuntimeError):
    pass


def _number(value: int | None) -> int:
    return value or 0


def _handle(author: Any) -> str | None:
    if author is None:
        return None
    username = getattr(author, "username", None)
    return username or None


def _author(author: Any) -> str:
    if author is None:
        return "Unknown"
    return getattr(author, "name", None) or getattr(author, "username", None) or "Unknown"


def _default_client(api_key: str) -> Any:
    try:
        from x_twitter_scraper import XTwitterScraper
    except ImportError as error:
        message = "Install the optional Xquik integration with: pip install 'tweetflare[xquik]'"
        raise XquikError(message) from error

    return XTwitterScraper(api_key=api_key)


def fetch_thread(
    tweet_url: str,
    max_replies: int = 300,
    client_factory: Callable[[str], Any] = _default_client,
) -> tuple[TweetPost, list[Comment]]:
    api_key = os.getenv(API_KEY_ENV, "").strip()
    if not api_key:
        raise XquikError(f"{API_KEY_ENV} is not configured")

    tweet_id = tweet_id_from_url(tweet_url)
    if not tweet_id:
        raise XquikError("Tweet URL does not contain a status ID")

    client = client_factory(api_key)
    try:
        detail = client.x.tweets.retrieve(tweet_id)
        post_author = getattr(detail, "author", None)
        tweet = detail.tweet
        post = TweetPost(
            url=tweet_url,
            tweet_id=tweet_id,
            author=_author(post_author),
            handle=_handle(post_author),
            text=tweet.text,
            likes=_number(tweet.like_count),
            reposts=_number(tweet.retweet_count),
            replies=_number(tweet.reply_count),
            views=_number(tweet.view_count),
        )

        comments: list[Comment] = []
        cursor: str | None = None
        while len(comments) < max_replies:
            if cursor:
                page = client.x.tweets.get_replies(tweet_id, cursor=cursor)
            else:
                page = client.x.tweets.get_replies(tweet_id)
            for reply in page.tweets:
                author = getattr(reply, "author", None)
                comments.append(
                    Comment(
                        author=_author(author),
                        handle=_handle(author),
                        text=reply.text,
                        likes=_number(reply.like_count),
                        replies=_number(reply.reply_count),
                    )
                )
                if len(comments) >= max_replies:
                    break
            if len(comments) >= max_replies or not page.has_next_page or not page.next_cursor:
                break
            cursor = page.next_cursor
    except Exception as error:
        raise XquikError(f"Xquik request failed: {error}") from error

    return post, comments
