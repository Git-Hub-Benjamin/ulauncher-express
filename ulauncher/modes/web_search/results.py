from __future__ import annotations

from ulauncher import paths
from ulauncher.internals.result import Result


def _get_google_icon() -> str:
    return f"{paths.ASSETS}/icons/google_search_icon.png"


def _get_wikipedia_icon() -> str:
    return f"{paths.ASSETS}/icons/wikipedia.png"


class WebSearchResult(Result):
    """Result for web search preview queries (g/w)."""

    search_query: str = ""
    search_engine: str = "google"
    icon = _get_google_icon()
    actions = {"preview_search": {"name": "Preview search results", "icon": "web-browser"}}


class WebSearchOpenResult(Result):
    """Result for web search open queries (go/gg/wo)."""

    search_query: str = ""
    search_engine: str = "google"
    icon = _get_google_icon()
    actions = {"open_search": {"name": "Open in browser", "icon": "web-browser"}}


class WikiSearchResult(Result):
    """Result for Wikipedia search preview queries (w)."""

    search_query: str = ""
    search_engine: str = "wikipedia"
    icon = _get_wikipedia_icon()
    actions = {"preview_search": {"name": "Preview search results", "icon": "web-browser"}}


class WikiSearchOpenResult(Result):
    """Result for Wikipedia search open queries (wo)."""

    search_query: str = ""
    search_engine: str = "wikipedia"
    icon = _get_wikipedia_icon()
    actions = {"open_search": {"name": "Open in browser", "icon": "web-browser"}}
