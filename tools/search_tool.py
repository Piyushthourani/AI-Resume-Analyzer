"""
tools/search_tool.py
DuckDuckGo-based async search tool — no API key required.
Passed directly to AutoGen AssistantAgent as a callable tool.
"""

from duckduckgo_search import DDGS


async def search_internships(query: str) -> str:
    """
    Search the web for internship openings using DuckDuckGo.

    Args:
        query: Search query string, e.g. 'Python developer internship Mumbai 2025'.

    Returns:
        Formatted string with up to 7 search results (title, URL, snippet).
    """
    results = []
    with DDGS() as ddgs:
        for r in ddgs.text(query, max_results=7):
            results.append(
                f"**{r.get('title', 'No Title')}**\n"
                f"URL: {r.get('href', 'N/A')}\n"
                f"{r.get('body', 'No description available.')}\n"
            )

    if not results:
        return "No internship results found. Try refining the search query."

    return "\n---\n".join(results)
