from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

from .analyzer import analyze
from .firecrawl import FirecrawlError, scrape_markdown
from .models import AnalyzeRequest, AnalysisResult
from .parser import parse_firecrawl_markdown, parse_pasted_text
from .xquik import XquikError, fetch_thread

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"

app = FastAPI(title="TweetFlare", version="0.1.0")
app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.get("/", response_class=HTMLResponse)
def index() -> FileResponse:
    return FileResponse(STATIC / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/analyze", response_model=AnalysisResult)
async def analyze_tweet(payload: AnalyzeRequest) -> AnalysisResult:
    source = "pasted-text"
    if payload.pasted_text.strip():
        post, comments = parse_pasted_text(payload.tweet_url, payload.pasted_text, payload.max_replies)
        return analyze(post, comments, source)

    try:
        post, comments = fetch_thread(payload.tweet_url, payload.max_replies)
        return analyze(post, comments, "xquik")
    except XquikError:
        pass

    try:
        page = await scrape_markdown(payload.tweet_url)
        post, comments = parse_firecrawl_markdown(payload.tweet_url, page.markdown, payload.max_replies)
        return analyze(post, comments, "firecrawl")
    except FirecrawlError as error:
        fallback = (
            "Firecrawl could not scrape the tweet page. Paste the tweet and replies below to analyze.\n"
            f"Reason: {error}"
        )
        post, comments = parse_pasted_text(payload.tweet_url, fallback, payload.max_replies)
        return analyze(post, comments, "firecrawl-fallback")
