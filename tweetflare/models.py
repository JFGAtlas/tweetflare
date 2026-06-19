from __future__ import annotations

from pydantic import BaseModel, Field


class TweetPost(BaseModel):
    url: str
    tweet_id: str | None = None
    author: str = "Unknown"
    handle: str | None = None
    text: str
    likes: int = 0
    reposts: int = 0
    replies: int = 0
    views: int = 0


class Comment(BaseModel):
    author: str = "Unknown"
    handle: str | None = None
    text: str
    likes: int = 0
    replies: int = 0


class AnalyzeRequest(BaseModel):
    tweet_url: str
    pasted_text: str = ""
    max_replies: int = Field(default=300, ge=20, le=2000)


class TopicSlice(BaseModel):
    name: str
    count: int
    share: float
    examples: list[str]
    meaning: str


class AudienceSegment(BaseModel):
    name: str
    count: int
    share: float
    signals: list[str]
    content_angle: str


class AdviceItem(BaseModel):
    title: str
    body: str
    example: str


class AlgorithmSignal(BaseModel):
    name: str
    score: int
    evidence: list[str]
    recommendation: str


class AnalysisResult(BaseModel):
    post: TweetPost
    comments: list[Comment]
    source: str
    virality_score: int
    hook_score: int
    debate_score: int
    clarity_score: int
    emotional_score: int
    summary: str
    why_it_spread: list[str]
    hook_breakdown: list[str]
    comment_topics: list[TopicSlice]
    audience_segments: list[AudienceSegment]
    sentiment: dict[str, int]
    intent: dict[str, int]
    algorithm_signals: list[AlgorithmSignal]
    top_phrases: list[tuple[str, int]]
    next_posts: list[AdviceItem]
    hooks: list[str]
    risks: list[str]
