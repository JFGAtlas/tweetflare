from tweetflare.parser import extract_metrics, parse_pasted_text, tweet_id_from_url


def test_tweet_id_from_url():
    assert tweet_id_from_url("https://x.com/jfg/status/12345?s=20") == "12345"


def test_extract_metrics_supports_compact_numbers():
    metrics = extract_metrics("12.5K likes 300 reposts 1.2M views")
    assert metrics["likes"] == 12_500
    assert metrics["reposts"] == 300
    assert metrics["views"] == 1_200_000


def test_parse_pasted_text_splits_replies():
    post, comments = parse_pasted_text(
        "https://x.com/a/status/1",
        "This is the post\nReplies:\nHow did you do it?\nI agree",
    )
    assert post.text == "This is the post"
    assert len(comments) == 2

