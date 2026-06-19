from tweetflare.analyzer import analyze
from tweetflare.models import Comment, TweetPost


def test_analyze_returns_strategy_and_topics():
    post = TweetPost(url="https://x.com/a/status/1", text="Why do some posts go viral but others die?")
    comments = [
        Comment(text="How would you structure the first line?"),
        Comment(text="I agree, this is true."),
        Comment(text="But this can become clickbait."),
        Comment(text="求一个模板和案例"),
    ]
    result = analyze(post, comments, "test")
    assert result.virality_score > 0
    assert result.comment_topics
    assert result.next_posts
    assert result.algorithm_signals
