from __future__ import annotations

import os
from dataclasses import dataclass

import httpx


@dataclass
class FirecrawlPage:
    markdown: str
    title: str = ""
    url: str = ""


class FirecrawlError(RuntimeError):
    pass


async def scrape_markdown(url: str) -> FirecrawlPage:
    api_key = os.getenv("FIRECRAWL_API_KEY", "").strip()
    if not api_key:
        raise FirecrawlError("FIRECRAWL_API_KEY is not configured")

    api_url = os.getenv("FIRECRAWL_API_URL", "https://api.firecrawl.dev/v1/scrape")
    payload = {
        "url": url,
        "formats": ["markdown"],
        "onlyMainContent": False,
        "waitFor": 2000,
    }
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

    async with httpx.AsyncClient(timeout=90) as client:
        response = await client.post(api_url, json=payload, headers=headers)
    if response.status_code >= 400:
        raise FirecrawlError(f"Firecrawl request failed: {response.status_code} {response.text[:300]}")

    body = response.json()
    data = body.get("data") or body
    markdown = data.get("markdown") or data.get("content") or ""
    metadata = data.get("metadata") or {}
    if not markdown.strip():
        raise FirecrawlError("Firecrawl returned an empty page")
    return FirecrawlPage(markdown=markdown, title=metadata.get("title", ""), url=data.get("url", url))

