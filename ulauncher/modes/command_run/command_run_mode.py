from __future__ import annotations

import logging
import subprocess
from typing import Callable

from ulauncher.internals import effects
from ulauncher.internals.query import Query
from ulauncher.internals.result import Result
from ulauncher.modes.base_mode import BaseMode
from ulauncher.modes.command_run.results import CommandRunResult

logger = logging.getLogger()


class CommandRunMode(BaseMode):
    """
    Mode for running commands in konsole.
    Handles queries like 'c <command>' to execute shell commands in konsole.
    """

    def matches_query_str(self, query_str: str) -> bool:
        """Match queries starting with 'c '."""
        return query_str.startswith("c ")

    def handle_query(self, query: Query, callback: Callable[[effects.EffectMessage | list[Result]], None]) -> None:
        """Handle the command query."""
        # Extract the command (remove 'c ' prefix)
        command = str(query)[2:].strip()
        
        if not command:
            callback([
                CommandRunResult(
                    name="Run Command",
                    description="Type command after 'c ' to run in konsole",
                    icon="utilities-terminal",
                    command="",
                )
            ])
            return

        callback([
            CommandRunResult(
                name=f"Run: {command}",
                description="Press Enter to execute in konsole",
                icon="utilities-terminal",
                command=command,
            )
        ])

    def activate_result(
        self,
        action_id: str,
        result: Result,
        query: Query,
        callback: Callable[[effects.EffectMessage | list[Result]], None],
    ) -> None:
        """Execute the command in konsole."""
        if action_id == "run_command" and hasattr(result, "command"):
            self._run_in_konsole(result.command)
            callback(effects.close_window())

    def _run_in_konsole(self, command: str) -> None:
        """Open konsole and execute the command."""
        logger.info("Running command in konsole: %s", command)
        try:
            # Run command then start interactive bash (without exec so exit works)
            subprocess.Popen([
                "konsole",
                "-e",
                "bash",
                "-c",
                f"{command}; bash",
            ])
        except FileNotFoundError:
            logger.error("konsole not found, trying fallback terminals")
            # Fallback to other terminals
            for terminal in ["gnome-terminal", "xfce4-terminal", "xterm"]:
                try:
                    subprocess.Popen([terminal, "-e", f"bash -c '{command}; bash'"])
                    return
                except FileNotFoundError:
                    continue
            logger.error("No terminal emulator found")
