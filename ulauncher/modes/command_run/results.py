from __future__ import annotations

from ulauncher.internals.result import Result


class CommandRunResult(Result):
    """Result for command execution."""

    command: str = ""
    icon = "utilities-terminal"
    actions = {"run_command": {"name": "Run command in terminal", "icon": "utilities-terminal"}}
