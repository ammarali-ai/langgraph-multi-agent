"""Tavily web search wrapper.

Lives in src/tools so the Researcher agent can import it cleanly. Returns
deduped Finding records and degrades gracefully on failure (network down,
rate limit, bad key) — a search error never crashes the graph.
"""

from __future__ import annotations

import os

from src.state import Finding


async def tavily_search(query: str, max_results: int = 5) -> list[Finding]:
    """Run a Tavily search. Returns [] if no API key is configured."""
    if not os.getenv("TAVILY_API_KEY"):
        return []
    try:
        from tavily import TavilyClient
        client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])
        raw = client.search(query=query, max_results=max_results, search_depth="basic")
    except Exception as e:
        return [Finding(source="error", title="search_failed", snippet=str(e))]

    seen: set[str] = set()
    out: list[Finding] = []
    for r in raw.get("results", []):
        url = r.get("url", "")
        if url in seen:
            continue
        seen.add(url)
        out.append(Finding(
            source=url,
            title=r.get("title", ""),
            snippet=r.get("content", "")[:500],
        ))
    return out
