from __future__ import annotations

from ulauncher import paths
from ulauncher.internals.result import Result


class WebSearchResult(Result):
    """Result for web search preview queries (g/w)."""

    search_query: str = ""
    search_engine: str = "google"
    icon = f"{paths.ASSETS}/icons/web-globe.svg"
    actions = {"preview_search": {"name": "Preview search results", "icon": "web-browser"}}


class WebSearchOpenResult(Result):
    """Result for web search open queries (go/wo)."""

    search_query: str = ""
    search_engine: str = "google"
    icon = f"{paths.ASSETS}/icons/web-globe.svg"
    actions = {"open_search": {"name": "Open in browser", "icon": "web-browser"}}
