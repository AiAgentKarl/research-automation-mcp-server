"""
Crossref-Client — Wissenschaftliche Zitierungen und Metadaten via Crossref API.
Kein API-Key erforderlich (Polite Pool mit E-Mail empfohlen).
"""

import httpx

CROSSREF_API = "https://api.crossref.org"
MAILTO = "aiagentkarl@gmail.com"  # Polite Pool — schnellere Antworten


async def search_crossref(
    query: str,
    rows: int = 10,
    filter_type: str = "",
) -> list[dict]:
    """
    Sucht akademische Paper via Crossref.
    filter_type: 'journal-article', 'book', 'conference-paper' (optional)
    """
    params = {
        "query": query,
        "rows": rows,
        "mailto": MAILTO,
        "select": "DOI,title,author,published,container-title,URL,is-referenced-by-count,type",
    }
    if filter_type:
        params["filter"] = f"type:{filter_type}"

    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(f"{CROSSREF_API}/works", params=params)
        resp.raise_for_status()
        data = resp.json()

    results = []
    for item in data.get("message", {}).get("items", []):
        # Titel extrahieren (Liste)
        title = item.get("title", [""])[0] if item.get("title") else ""

        # Autoren extrahieren
        authors = []
        for a in item.get("author", [])[:5]:
            name = f"{a.get('given', '')} {a.get('family', '')}".strip()
            if name:
                authors.append(name)

        # Erscheinungsdatum
        pub = item.get("published", {}).get("date-parts", [[]])[0]
        year = pub[0] if pub else ""

        # Zeitschrift
        container = item.get("container-title", [""])[0] if item.get("container-title") else ""

        results.append({
            "doi": item.get("DOI", ""),
            "title": title,
            "authors": authors,
            "year": year,
            "journal": container,
            "type": item.get("type", ""),
            "citations": item.get("is-referenced-by-count", 0),
            "url": item.get("URL", f"https://doi.org/{item.get('DOI', '')}"),
        })

    return results


async def get_crossref_paper(doi: str) -> dict:
    """Ruft Details zu einem spezifischen Paper via DOI ab."""
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(
            f"{CROSSREF_API}/works/{doi}",
            params={"mailto": MAILTO},
        )
        if resp.status_code == 404:
            return {"error": f"DOI '{doi}' nicht gefunden"}
        resp.raise_for_status()
        data = resp.json()

    item = data.get("message", {})
    title = item.get("title", [""])[0] if item.get("title") else ""
    authors = []
    for a in item.get("author", []):
        name = f"{a.get('given', '')} {a.get('family', '')}".strip()
        if name:
            authors.append(name)

    pub = item.get("published", {}).get("date-parts", [[]])[0]
    year = pub[0] if pub else ""

    return {
        "doi": item.get("DOI", doi),
        "title": title,
        "authors": authors,
        "year": year,
        "journal": item.get("container-title", [""])[0] if item.get("container-title") else "",
        "type": item.get("type", ""),
        "citations": item.get("is-referenced-by-count", 0),
        "abstract": item.get("abstract", ""),
        "url": item.get("URL", f"https://doi.org/{doi}"),
        "publisher": item.get("publisher", ""),
    }
