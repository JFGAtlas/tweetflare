from types import SimpleNamespace

import pytest

from tweetflare.xquik import API_KEY_ENV, XquikError, fetch_thread


class FakeTweets:
    def retrieve(self, tweet_id):
        assert tweet_id == "12345"
        return SimpleNamespace(
            tweet=SimpleNamespace(
                text="The launch thread",
                like_count=120,
                retweet_count=30,
                reply_count=2,
                view_count=4000,
            ),
            author=SimpleNamespace(username="creator"),
        )

    def get_replies(self, tweet_id, cursor=None):
        assert tweet_id == "12345"
        assert cursor is None
        return SimpleNamespace(
            tweets=[
                SimpleNamespace(
                    text="Can you share the template?",
                    like_count=7,
                    reply_count=1,
                    author=SimpleNamespace(name="Alex", username="alex"),
                ),
                SimpleNamespace(
                    text="This framing worked for us too.",
                    like_count=4,
                    reply_count=0,
                    author=SimpleNamespace(name="Morgan", username="morgan"),
                ),
            ],
            has_next_page=False,
            next_cursor="",
        )


class FakeClient:
    x = SimpleNamespace(tweets=FakeTweets())


def fake_client(api_key):
    assert api_key == "test-key"
    return FakeClient()


def test_fetch_thread_maps_xquik_response(monkeypatch):
    monkeypatch.setenv(API_KEY_ENV, "test-key")

    post, comments = fetch_thread(
        "https://x.com/creator/status/12345",
        max_replies=1,
        client_factory=fake_client,
    )

    assert post.tweet_id == "12345"
    assert post.author == "creator"
    assert post.likes == 120
    assert post.reposts == 30
    assert post.replies == 2
    assert post.views == 4000
    assert len(comments) == 1
    assert comments[0].author == "Alex"
    assert comments[0].handle == "alex"
    assert comments[0].likes == 7


def test_fetch_thread_requires_api_key(monkeypatch):
    monkeypatch.delenv(API_KEY_ENV, raising=False)

    with pytest.raises(XquikError, match="not configured"):
        fetch_thread("https://x.com/creator/status/12345", client_factory=fake_client)
