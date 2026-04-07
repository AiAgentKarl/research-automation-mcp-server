"""
Crossref-Tools — Akademische Zitierungen und Paper-Metadaten.
"""

import json
import asyncio
from mcp.server.fastmcp import FastMCP
from src.clients.crossref import search_crossref, get_crossref_paper


def register_crossref_tools(mcp: FastMCP):
    """Registriert alle Crossref-Tools beim MCP-Server."""

    @mcp.tool()
    def crossref_search(
        query: str,
        rows: int = 10,
        filter_type: str = "",
    ) -> str:
        """
        Search academic publications via Crossref (DOI registry).
        Returns papers with citation counts, authors, journals and DOI links.
        Covers 150M+ publications. No API key required.

        Args:
            query: Search query for academic papers
            rows: Number of results (1-25, default 10)
            filter_type: Optional type filter - 'journal-article', 'book', 'conference-paper', 'book-chapter'
        """
        rows = min(max(1, rows), 25)
        results = asyncio.run(search_crossref(query, rows=rows, filter_type=filter_type))

        output = {
            "query": query,
            "filter_type": filter_type or "all",
            "results_count": len(results),
            "papers": results,
        }
        return json.dumps(output, ensure_ascii=False, indent=2)

    @mcp.tool()
    def crossref_get_paper(doi: str) -> str:
        """
        Get detailed metadata for a specific paper by DOI from Crossref.
        Returns full author list, abstract, journal, citation count.

        Args:
            doi: The DOI of the paper (e.g. '10.1038/nature12373' or 'https://doi.org/10.1038/nature12373')
        """
        # DOI aus URL extrahieren falls nötig
        doi = doi.replace("https://doi.org/", "").replace("http://dx.doi.org/", "").strip()
        result = asyncio.run(get_crossref_paper(doi))
        return json.dumps(result, ensure_ascii=False, indent=2)
