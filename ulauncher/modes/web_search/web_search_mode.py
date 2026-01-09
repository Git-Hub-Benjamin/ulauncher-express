from __future__ import annotations

import logging
import subprocess
import urllib.parse
from typing import Callable

from ulauncher.internals import effects
from ulauncher.internals.query import Query
from ulauncher.internals.result import Result
from ulauncher.modes.base_mode import BaseMode
from ulauncher.modes.web_search.results import WebSearchOpenResult, WebSearchResult
from ulauncher.ui.windows.preview_window import PreviewWindow

logger = logging.getLogger()


class WebSearchMode(BaseMode):
    """
    Mode for web searches with preview window.
    Handles:
    - 'g <query>' - Show Google search results in preview window
    - 'go <query>' - Open Google search in browser
    - 'w <query>' - Show Wikipedia results in preview window
    - 'wo <query>' - Open Wikipedia in browser
    """

    _preview_window: PreviewWindow | None = None

    def matches_query_str(self, query_str: str) -> bool:
        """Match queries starting with 'g ', 'go ', 'w ', or 'wo '."""
        return query_str.startswith(("g ", "go ", "w ", "wo "))
        return query_str.startswith("gg ") or query_str.startswith("go ")

    def handle_query(self, query: Query, callback: Callable[[effects.EffectMessage | list[Result]], None]) -> None:
        """Handle the search query and show results."""
        query_str = str(query)
        
        # Determine search engine and mode
        is_wikipedia = query_str.startswith(("w ", "wo "))
        is_browser = query_str.startswith(("go ", "wo "))
        engine_name = "Wikipedia" if is_wikipedia else "Google"
        
        # Extract search query
        if query_str.startswith(("go ", "wo ")):
            search_query = query_str[3:].strip()
        else:  # 'g ' or 'w '
            search_query = query_str[2:].strip()
        
        # Handle browser mode (go/wo)
        if is_browser:
            if not search_query:
                callback([
                    WebSearchOpenResult(
                        name=f"{engine_name} Search (Open)",
                        description=f"Type your search query after '{'wo' if is_wikipedia else 'go'} '",
                        icon="web-browser",
                        search_query="",
                        search_engine=engine_name.lower(),
                    )
                ])
                return
            
            callback([
                WebSearchOpenResult(
                    name=f"Search {engine_name}: {search_query}",
                    description="Press Enter to open in browser",
                    icon="web-browser",
                    search_query=search_query,
                    search_engine=engine_name.lower(),
                )
            ])
        else:
            # Preview mode (g/w)
            if not search_query:
                callback([
                    WebSearchResult(
                        name=f"{engine_name} Search (Preview)",
                        description=f"Type your search query after '{'w' if is_wikipedia else 'g'} '",
                        icon="search",
                        search_query="",
                        search_engine=engine_name.lower(),
                    )
                ])
                return

            callback([
                WebSearchResult(
                    name=f"Search {engine_name}: {search_query}",
                    description="Press Enter to preview results",
                    icon="search",
                    search_query=search_query,
                    search_engine=engine_name.lower(),
                )
            ])

    def activate_result(
        self,
        action_id: str,
        result: Result,
        query: Query,
        callback: Callable[[effects.EffectMessage | list[Result]], None],
    ) -> None:
        """Handle result activation - either preview or open in browser."""
        if not hasattr(result, "search_query") or not hasattr(result, "search_engine"):
            return
        
        search_engine = result.search_engine
            
        if action_id == "preview_search":
            self._show_preview(result.search_query, search_engine)
            # Hide the main Ulauncher window
            callback(effects.close_window())
        elif action_id == "open_search":
            self._open_in_browser(result.search_query, search_engine)
            callback(effects.close_window())

    def _show_preview(self, search_query: str, search_engine: str = "google") -> None:
        """Open preview window with search results."""
        if not self._preview_window:
            self._preview_window = PreviewWindow()

        # Encode the search query for URL
        encoded_query = urllib.parse.quote_plus(search_query)
        
        if search_engine == "wikipedia":
            # Wikipedia with dark mode
            search_url = f"https://en.wikipedia.org/wiki/{encoded_query}"
        else:
            # Google with dark mode
            search_url = f"https://www.google.com/search?q={encoded_query}&cs=1"

        logger.info("Opening %s search preview for: %s", search_engine, search_query)
        self._preview_window.load_url(search_url)
    
    def _open_in_browser(self, search_query: str, search_engine: str = "google") -> None:
        """Open search in default browser."""
        encoded_query = urllib.parse.quote_plus(search_query)
        
        if search_engine == "wikipedia":
            search_url = f"https://en.wikipedia.org/wiki/{encoded_query}"
        else:
            search_url = f"https://www.google.com/search?q={encoded_query}"
        
        logger.info("Opening %s search in browser for: %s", search_engine, search_query)
        subprocess.Popen(["xdg-open", search_url])
