"""Optional reverse image search through SerpApi's Google Lens engine.

Google Lens fetches the image by URL, so this only works when the instance is
reachable from the internet (PLACEPROBE_PUBLIC_BASE_URL). The image URL contains a
random 128-bit id and the file is removed when retention expires.
"""

from __future__ import annotations

import logging

import httpx

from .analyzer import WebMatch
from .config import Settings

log = logging.getLogger(__name__)

SERPAPI_URL = "https://serpapi.com/search.json"


def find_web_matches(
    image_id: str, settings: Settings, client: httpx.Client | None = None, limit: int = 10
) -> list[WebMatch]:
    if not settings.web_search_enabled:
        return []
    image_url = f"{settings.public_base_url.rstrip('/')}/images/{image_id}.jpg"
    params = {"engine": "google_lens", "url": image_url, "api_key": settings.serpapi_api_key}
    own = client is None
    client = client or httpx.Client(timeout=60)
    try:
        resp = client.get(SERPAPI_URL, params=params)
        resp.raise_for_status()
        data = resp.json()
    except (httpx.HTTPError, ValueError) as exc:
        log.warning("Reverse image search failed: %s", type(exc).__name__)
        return []
    finally:
        if own:
            client.close()
    matches = []
    for item in data.get("visual_matches", [])[:limit]:
        if item.get("link"):
            matches.append(
                WebMatch(title=item.get("title"), url=item["link"], source=item.get("source"))
            )
    return matches
