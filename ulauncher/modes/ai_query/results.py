from __future__ import annotations

from ulauncher.internals.result import Result


class AIQueryResult(Result):
    """Result for AI query."""

    ai_query: str = ""
    icon = "dialog-question"
    actions = {"ask_ai": {"name": "Ask AI", "icon": "dialog-question"}}
