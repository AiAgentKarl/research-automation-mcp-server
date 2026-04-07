"""
arXiv-Client — Wissenschaftliche Paper suchen via arXiv API.
Kein API-Key erforderlich.
"""

import httpx
import feedparser

ARXIV_API = "http://export.arxiv.org/api/query"


async def search_arxiv(
    query: str,
    max_results: int = 10,
    sort_by: str = "relevance",
    category: str = "",
) -> list[dict]:
    """
    Sucht arXiv-Paper.
    sort_by: 'relevance' | 'lastUpdatedDate' | 'submittedDate'
    category: z.B. 'cs.AI', 'cs.LG', 'q-bio', 'physics' (optional)
    """
    search_query = query
    if category:
        search_query = f"cat:{category} AND {query}"

    params = {
        "search_query": f"all:{search_query}",
        "max_results": max_results,
        "sortBy": sort_by,
        "sortOrder": "descending",
    }

    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(ARXIV_API, params=params)
        resp.raise_for_status()
        content = resp.text

    # feedparser parst das Atom-XML
    feed = feedparser.parse(content)

    results = []
    for entry in feed.entries:
        # Autoren extrahieren
        authors = [a.get("name", "") for a in entry.get("authors", [])]

        # Kategorien
        categories = [t.get("term", "") for t in entry.get("tags", [])]

        # arXiv-ID aus URL extrahieren
        arxiv_id = entry.get("id", "").split("/abs/")[-1]

        results.append({
            "id": arxiv_id,
            "title": entry.get("title", "").replace("\n", " ").strip(),
            "authors": authors[:5],  # Maximal 5 Autoren anzeigen
            "summary": entry.get("summary", "")[:500].replace("\n", " ").strip(),
            "published": entry.get("published", "")[:10],
            "updated": entry.get("updated", "")[:10],
            "categories": categories[:3],
            "url": f"https://arxiv.org/abs/{arxiv_id}",
            "pdf_url": f"https://arxiv.org/pdf/{arxiv_id}",
        })

    return results


async def get_arxiv_paper(arxiv_id: str) -> dict:
    """Ruft Details zu einem spezifischen arXiv-Paper ab."""
    params = {
        "id_list": arxiv_id,
        "max_results": 1,
    }
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(ARXIV_API, params=params)
        resp.raise_for_status()
        content = resp.text

    feed = feedparser.parse(content)
    if not feed.entries:
        return {"error": f"Paper '{arxiv_id}' nicht gefunden"}

    entry = feed.entries[0]
    authors = [a.get("name", "") for a in entry.get("authors", [])]
    categories = [t.get("term", "") for t in entry.get("tags", [])]

    return {
        "id": arxiv_id,
        "title": entry.get("title", "").replace("\n", " ").strip(),
        "authors": authors,
        "abstract": entry.get("summary", "").replace("\n", " ").strip(),
        "published": entry.get("published", "")[:10],
        "updated": entry.get("updated", "")[:10],
        "categories": categories,
        "url": f"https://arxiv.org/abs/{arxiv_id}",
        "pdf_url": f"https://arxiv.org/pdf/{arxiv_id}",
        "comment": entry.get("arxiv_comment", ""),
        "journal_ref": entry.get("arxiv_journal_ref", ""),
    }
