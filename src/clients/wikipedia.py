"""
Wikipedia-Client — Artikel suchen und Inhalte abrufen via Wikipedia REST API.
Kein API-Key erforderlich.
"""

import httpx

WIKI_API = "https://en.wikipedia.org/api/rest_v1"
WIKI_SEARCH = "https://en.wikipedia.org/w/api.php"


async def search_wikipedia(query: str, limit: int = 5) -> list[dict]:
    """Sucht Wikipedia-Artikel und gibt Treffer mit Kurzinhalt zurück."""
    params = {
        "action": "query",
        "list": "search",
        "srsearch": query,
        "srlimit": limit,
        "format": "json",
        "utf8": 1,
    }
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(WIKI_SEARCH, params=params)
        resp.raise_for_status()
        data = resp.json()

    results = []
    for item in data.get("query", {}).get("search", []):
        results.append({
            "title": item.get("title", ""),
            "snippet": _strip_html(item.get("snippet", "")),
            "url": f"https://en.wikipedia.org/wiki/{item['title'].replace(' ', '_')}",
            "wordcount": item.get("wordcount", 0),
        })
    return results


async def get_wikipedia_summary(title: str) -> dict:
    """Ruft den Wikipedia-Zusammenfassungs-Absatz für einen Artikel ab."""
    encoded = title.replace(" ", "_")
    url = f"{WIKI_API}/page/summary/{encoded}"
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(url)
        if resp.status_code == 404:
            return {"error": f"Artikel '{title}' nicht gefunden"}
        resp.raise_for_status()
        data = resp.json()

    return {
        "title": data.get("title", title),
        "extract": data.get("extract", ""),
        "url": data.get("content_urls", {}).get("desktop", {}).get("page", ""),
        "thumbnail": data.get("thumbnail", {}).get("source", "") if data.get("thumbnail") else "",
        "description": data.get("description", ""),
    }


def _strip_html(text: str) -> str:
    """Entfernt einfache HTML-Tags aus dem Text."""
    import re
    return re.sub(r"<[^>]+>", "", text)
