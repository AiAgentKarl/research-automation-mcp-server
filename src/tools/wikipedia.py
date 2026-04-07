"""
Wikipedia-Tools — Artikel suchen und Zusammenfassungen abrufen.
"""

import json
import asyncio
from mcp.server.fastmcp import FastMCP
from src.clients.wikipedia import search_wikipedia, get_wikipedia_summary


def register_wikipedia_tools(mcp: FastMCP):
    """Registriert alle Wikipedia-Tools beim MCP-Server."""

    @mcp.tool()
    def wikipedia_search(query: str, limit: int = 5) -> str:
        """
        Search Wikipedia for articles matching the query.
        Returns article titles, snippets and URLs.

        Args:
            query: The search query
            limit: Maximum number of results (1-10, default 5)
        """
        limit = min(max(1, limit), 10)
        results = asyncio.run(search_wikipedia(query, limit=limit))

        output = {
            "query": query,
            "results_count": len(results),
            "articles": results,
        }
        return json.dumps(output, ensure_ascii=False, indent=2)

    @mcp.tool()
    def wikipedia_summary(title: str) -> str:
        """
        Get the summary/introduction of a Wikipedia article by its title.
        Returns the extract, description and URL.

        Args:
            title: The exact Wikipedia article title (e.g. 'Machine learning', 'Python (programming language)')
        """
        result = asyncio.run(get_wikipedia_summary(title))
        return json.dumps(result, ensure_ascii=False, indent=2)
