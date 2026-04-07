"""
arXiv-Tools — Wissenschaftliche Paper suchen und Details abrufen.
"""

import json
import asyncio
from mcp.server.fastmcp import FastMCP
from src.clients.arxiv import search_arxiv, get_arxiv_paper


def register_arxiv_tools(mcp: FastMCP):
    """Registriert alle arXiv-Tools beim MCP-Server."""

    @mcp.tool()
    def arxiv_search(
        query: str,
        max_results: int = 10,
        sort_by: str = "relevance",
        category: str = "",
    ) -> str:
        """
        Search arXiv for academic papers. Returns titles, authors, abstracts and PDF links.
        Free, no API key required.

        Args:
            query: Search query for papers
            max_results: Maximum number of results (1-25, default 10)
            sort_by: Sort order - 'relevance', 'lastUpdatedDate', or 'submittedDate'
            category: Optional arXiv category filter (e.g. 'cs.AI', 'cs.LG', 'q-bio', 'physics')
        """
        max_results = min(max(1, max_results), 25)
        if sort_by not in ("relevance", "lastUpdatedDate", "submittedDate"):
            sort_by = "relevance"

        results = asyncio.run(search_arxiv(query, max_results=max_results, sort_by=sort_by, category=category))

        output = {
            "query": query,
            "category": category or "all",
            "sort_by": sort_by,
            "results_count": len(results),
            "papers": results,
        }
        return json.dumps(output, ensure_ascii=False, indent=2)

    @mcp.tool()
    def arxiv_get_paper(arxiv_id: str) -> str:
        """
        Get full details of a specific arXiv paper by its ID.
        Returns title, authors, full abstract, categories and links.

        Args:
            arxiv_id: The arXiv paper ID (e.g. '2301.07041', '2301.07041v2')
        """
        # ID bereinigen (URL-Form entfernen)
        arxiv_id = arxiv_id.replace("https://arxiv.org/abs/", "").strip()
        result = asyncio.run(get_arxiv_paper(arxiv_id))
        return json.dumps(result, ensure_ascii=False, indent=2)
