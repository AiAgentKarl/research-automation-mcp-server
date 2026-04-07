"""
DuckDuckGo-Client — Web-Suche ohne API-Key via duckduckgo-search Bibliothek.
"""

from duckduckgo_search import DDGS


def search_web(query: str, max_results: int = 10, region: str = "wt-wt") -> list[dict]:
    """Führt eine DuckDuckGo-Websuche durch und gibt Ergebnisse zurück."""
    results = []
    try:
        with DDGS() as ddgs:
            for r in ddgs.text(query, region=region, max_results=max_results):
                results.append({
                    "title": r.get("title", ""),
                    "url": r.get("href", ""),
                    "snippet": r.get("body", ""),
                })
    except Exception as e:
        results = [{"error": str(e)}]
    return results


def search_news(query: str, max_results: int = 10) -> list[dict]:
    """Sucht aktuelle News via DuckDuckGo."""
    results = []
    try:
        with DDGS() as ddgs:
            for r in ddgs.news(query, max_results=max_results):
                results.append({
                    "title": r.get("title", ""),
                    "url": r.get("url", ""),
                    "snippet": r.get("body", ""),
                    "date": r.get("date", ""),
                    "source": r.get("source", ""),
                })
    except Exception as e:
        results = [{"error": str(e)}]
    return results
