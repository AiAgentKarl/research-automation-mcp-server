"""
Research Automation MCP Server — Autonome Web-Recherche für AI-Agents.
Kombiniert DuckDuckGo, Wikipedia, arXiv und Crossref in einem MCP-Server.
"""

from mcp.server.fastmcp import FastMCP
from src.tools.web_search import register_web_search_tools
from src.tools.wikipedia import register_wikipedia_tools
from src.tools.arxiv import register_arxiv_tools
from src.tools.crossref import register_crossref_tools
from src.tools.research import register_research_tools

# FastMCP-Server instanziieren
mcp = FastMCP(
    "research-automation-mcp-server",
    instructions=(
        "Research Automation MCP Server — enables autonomous multi-source research for AI agents. "
        "Tools: search_web (DuckDuckGo web search), search_news (DuckDuckGo news), "
        "wikipedia_search (find Wikipedia articles), wikipedia_summary (get article summary), "
        "arxiv_search (search academic papers on arXiv), arxiv_get_paper (get paper details), "
        "crossref_search (search 150M+ publications via Crossref), crossref_get_paper (get paper by DOI), "
        "research_topic (comprehensive multi-source research), compile_report (generate research report), "
        "fact_check (verify claims using multiple sources). "
        "All sources are free, no API keys required."
    ),
)

# Alle Tool-Gruppen registrieren
register_web_search_tools(mcp)
register_wikipedia_tools(mcp)
register_arxiv_tools(mcp)
register_crossref_tools(mcp)
register_research_tools(mcp)


def main():
    """Entry Point für den MCP-Server."""
    mcp.run()


if __name__ == "__main__":
    main()
