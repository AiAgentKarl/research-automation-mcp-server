"""
Web-Such-Tools — DuckDuckGo-basierte Websuche und News-Suche.
"""

import json
from mcp.server.fastmcp import FastMCP
from src.clients.duckduckgo import search_web as ddg_search, search_news as ddg_news


def register_web_search_tools(mcp: FastMCP):
    """Registriert alle Web-Such-Tools beim MCP-Server."""

    @mcp.tool()
    def search_web(query: str, max_results: int = 10) -> str:
        """
        Search the web using DuckDuckGo. Returns titles, URLs and snippets.
        No API key required. Great for finding current information.

        Args:
            query: The search query
            max_results: Maximum number of results (1-20, default 10)
        """
        max_results = min(max(1, max_results), 20)
        results = ddg_search(query, max_results=max_results)

        if not results or (len(results) == 1 and "error" in results[0]):
            return json.dumps({"error": "Suche fehlgeschlagen", "details": results}, ensure_ascii=False)

        output = {
            "query": query,
            "results_count": len(results),
            "results": results,
        }
        return json.dumps(output, ensure_ascii=False, indent=2)

    @mcp.tool()
    def search_news(query: str, max_results: int = 10) -> str:
        """
        Search for recent news articles using DuckDuckGo News.
        Returns title, URL, date and source for each article.

        Args:
            query: The news search query
            max_results: Maximum number of news results (1-20, default 10)
        """
        max_results = min(max(1, max_results), 20)
        results = ddg_news(query, max_results=max_results)

        if not results or (len(results) == 1 and "error" in results[0]):
            return json.dumps({"error": "News-Suche fehlgeschlagen", "details": results}, ensure_ascii=False)

        output = {
            "query": query,
            "results_count": len(results),
            "articles": results,
        }
        return json.dumps(output, ensure_ascii=False, indent=2)
