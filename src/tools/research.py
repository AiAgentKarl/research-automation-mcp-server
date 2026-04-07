"""
Research-Automatisierungs-Tools — Themen recherchieren und Berichte erstellen.
Kombiniert Web, Wikipedia, arXiv und Crossref für umfassende Recherchen.
"""

import json
import asyncio
from mcp.server.fastmcp import FastMCP
from src.clients.duckduckgo import search_web as ddg_search, search_news as ddg_news
from src.clients.wikipedia import search_wikipedia, get_wikipedia_summary
from src.clients.arxiv import search_arxiv
from src.clients.crossref import search_crossref


def register_research_tools(mcp: FastMCP):
    """Registriert alle Research-Automatisierungs-Tools beim MCP-Server."""

    @mcp.tool()
    def research_topic(
        topic: str,
        include_web: bool = True,
        include_wikipedia: bool = True,
        include_arxiv: bool = True,
        include_crossref: bool = False,
        max_results_per_source: int = 5,
    ) -> str:
        """
        Comprehensive research on a topic using multiple sources simultaneously.
        Combines web search, Wikipedia, arXiv and optionally Crossref.
        Returns a structured overview with findings from all sources.

        Args:
            topic: The research topic or question
            include_web: Include DuckDuckGo web search results (default True)
            include_wikipedia: Include Wikipedia articles (default True)
            include_arxiv: Include arXiv academic papers (default True)
            include_crossref: Include Crossref academic papers (default False)
            max_results_per_source: Max results from each source (1-10, default 5)
        """
        max_r = min(max(1, max_results_per_source), 10)

        async def _gather():
            tasks = {}
            if include_web:
                tasks["web"] = ddg_search(topic, max_results=max_r)
            if include_wikipedia:
                tasks["wikipedia"] = search_wikipedia(topic, limit=max_r)
            if include_arxiv:
                tasks["arxiv"] = search_arxiv(topic, max_results=max_r)
            if include_crossref:
                tasks["crossref"] = search_crossref(topic, rows=max_r)

            results = {}
            for key, coro in tasks.items():
                if asyncio.iscoroutine(coro):
                    results[key] = await coro
                else:
                    results[key] = coro
            return results

        data = asyncio.run(_gather())

        output = {
            "topic": topic,
            "sources_searched": list(data.keys()),
            "summary": _build_summary(topic, data),
            "web_results": data.get("web", []),
            "wikipedia_articles": data.get("wikipedia", []),
            "arxiv_papers": data.get("arxiv", []),
            "crossref_papers": data.get("crossref", []),
        }
        return json.dumps(output, ensure_ascii=False, indent=2)

    @mcp.tool()
    def compile_report(
        topic: str,
        findings: str,
        report_format: str = "markdown",
    ) -> str:
        """
        Compile a structured research report from provided findings.
        Organizes content into sections with summary, key points and sources.

        Args:
            topic: The research topic title
            findings: JSON string or text with research findings (from research_topic output)
            report_format: Output format - 'markdown' or 'json' (default 'markdown')
        """
        # Versuche findings als JSON zu parsen
        parsed = None
        try:
            parsed = json.loads(findings)
        except (json.JSONDecodeError, TypeError):
            parsed = None

        if report_format == "json":
            return json.dumps({
                "report_topic": topic,
                "format": "json",
                "sections": _build_report_sections(topic, parsed, findings),
            }, ensure_ascii=False, indent=2)

        # Markdown-Bericht erstellen
        md = [f"# Research Report: {topic}\n"]
        md.append("---\n")

        if parsed and isinstance(parsed, dict):
            # Web-Ergebnisse
            web = parsed.get("web_results", [])
            if web:
                md.append("## Web Sources\n")
                for r in web[:5]:
                    if "title" in r and "url" in r:
                        md.append(f"- [{r['title']}]({r['url']})")
                        if r.get("snippet"):
                            md.append(f"  > {r['snippet'][:200]}")
                md.append("")

            # Wikipedia
            wiki = parsed.get("wikipedia_articles", [])
            if wiki:
                md.append("## Wikipedia\n")
                for a in wiki[:3]:
                    if "title" in a and "url" in a:
                        md.append(f"- [{a['title']}]({a['url']})")
                        if a.get("snippet"):
                            md.append(f"  > {a['snippet'][:200]}")
                md.append("")

            # arXiv
            papers = parsed.get("arxiv_papers", [])
            if papers:
                md.append("## Academic Papers (arXiv)\n")
                for p in papers[:5]:
                    if "title" in p and "url" in p:
                        authors = ", ".join(p.get("authors", [])[:3])
                        year = p.get("published", "")[:4]
                        md.append(f"- **{p['title']}** ({year})")
                        if authors:
                            md.append(f"  Authors: {authors}")
                        md.append(f"  URL: {p['url']}")
                md.append("")
        else:
            md.append("## Findings\n")
            md.append(str(findings)[:2000])
            md.append("")

        md.append("---")
        md.append(f"*Report generated by research-automation-mcp-server for topic: {topic}*")

        return "\n".join(md)

    @mcp.tool()
    def fact_check(claim: str, num_sources: int = 5) -> str:
        """
        Fact-check a claim by searching multiple sources.
        Returns supporting and contradicting evidence from web and Wikipedia.

        Args:
            claim: The claim or statement to fact-check
            num_sources: Number of sources to search per query (1-10, default 5)
        """
        num_sources = min(max(1, num_sources), 10)

        # Mehrere Suchformulierungen für bessere Abdeckung
        queries = [
            claim,
            f"is it true that {claim}",
            f"{claim} evidence research",
        ]

        all_web = []
        for q in queries[:2]:
            results = ddg_search(q, max_results=num_sources)
            all_web.extend(results)

        # Wikipedia-Suche
        wiki_results = asyncio.run(search_wikipedia(claim, limit=3))

        # Duplikate entfernen
        seen_urls = set()
        unique_web = []
        for r in all_web:
            url = r.get("url", "")
            if url and url not in seen_urls:
                seen_urls.add(url)
                unique_web.append(r)

        output = {
            "claim": claim,
            "verification_status": "unverified",
            "note": "Review sources below to assess the claim's accuracy",
            "web_sources_count": len(unique_web),
            "web_sources": unique_web[:10],
            "wikipedia_articles": wiki_results,
            "instructions": "Cross-reference multiple sources to verify. Check publication dates and author credibility.",
        }
        return json.dumps(output, ensure_ascii=False, indent=2)


def _build_summary(topic: str, data: dict) -> str:
    """Erstellt eine kurze Zusammenfassung der gefundenen Quellen."""
    counts = []
    if data.get("web"):
        counts.append(f"{len(data['web'])} web results")
    if data.get("wikipedia"):
        counts.append(f"{len(data['wikipedia'])} Wikipedia articles")
    if data.get("arxiv"):
        counts.append(f"{len(data['arxiv'])} arXiv papers")
    if data.get("crossref"):
        counts.append(f"{len(data['crossref'])} Crossref papers")

    if counts:
        return f"Found {', '.join(counts)} for topic: '{topic}'"
    return f"No results found for topic: '{topic}'"


def _build_report_sections(topic: str, parsed: dict | None, raw: str) -> list:
    """Erstellt Report-Sektionen für JSON-Format."""
    sections = [{"title": "Topic", "content": topic}]
    if parsed and isinstance(parsed, dict):
        if parsed.get("web_results"):
            sections.append({
                "title": "Web Sources",
                "content": parsed["web_results"],
            })
        if parsed.get("wikipedia_articles"):
            sections.append({
                "title": "Wikipedia",
                "content": parsed["wikipedia_articles"],
            })
        if parsed.get("arxiv_papers"):
            sections.append({
                "title": "Academic Papers",
                "content": parsed["arxiv_papers"],
            })
    else:
        sections.append({"title": "Raw Findings", "content": str(raw)[:3000]})
    return sections
