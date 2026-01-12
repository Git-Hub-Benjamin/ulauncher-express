from __future__ import annotations

import logging
import os
from typing import Callable

from gi.repository import GLib
from openai import OpenAI

from ulauncher.internals import effects
from ulauncher.internals.query import Query
from ulauncher.internals.result import Result
from ulauncher.modes.ai_query.results import AIQueryResult
from ulauncher.modes.base_mode import BaseMode
from ulauncher.ui.windows.ai_window import AIWindow

logger = logging.getLogger()


class AIQueryMode(BaseMode):
    """
    Mode for AI queries with preview window.
    Handles queries like 'a <query>' to ask AI and show response in preview.
    """

    _ai_window: AIWindow | None = None
    _ollama_host = "http://localhost:11434"
    _ollama_model = "mistral"
    _hf_api_token = os.environ.get("HF_API_TOKEN", "")
    _hf_model = "meta-llama/Llama-3.1-8B-Instruct:novita"

    def __init__(self) -> None:
        super().__init__()
        self._client = OpenAI(
            base_url="https://router.huggingface.co/v1",
            api_key=self._hf_api_token,
        )

    def matches_query_str(self, query_str: str) -> bool:
        """Match queries starting with 'a ' (AI query)."""
        return query_str.startswith("a ")

    def handle_query(
        self,
        query: Query,
        callback: Callable[[effects.EffectMessage | list[Result]], None],
    ) -> None:
        """Handle the AI query."""
        ai_query = str(query)[2:].strip()

        if not ai_query:
            callback(
                [
                    AIQueryResult(
                        name="Ask AI",
                        description="Type your question after 'a '",
                        icon="dialog-question",
                        ai_query="",
                    )
                ]
            )
            return

        callback(
            [
                AIQueryResult(
                    name=f"Ask AI: {ai_query}",
                    description="Press Enter to get AI response",
                    icon="dialog-question",
                    ai_query=ai_query,
                )
            ]
        )

    def activate_result(
        self,
        action_id: str,
        result: Result,
        _query: Query,
        callback: Callable[[effects.EffectMessage | list[Result]], None],
    ) -> None:
        """Query AI and show the response in preview window."""
        if action_id == "ask_ai" and hasattr(result, "ai_query"):
            self._query_ai(result.ai_query)
            callback(effects.close_window())

    def _query_ai(self, ai_query: str) -> None:
        """Query AI and show response in AI window. Always starts fresh conversation."""
        if not self._ai_window:
            self._ai_window = AIWindow(self._on_followup_query)
        else:
            # Clear existing conversation when starting a new query via "a <prompt>"
            self._ai_window.clear()

        self._ai_window.add_query(ai_query)
        self._ai_window.show_loading()
        self._ai_window.show_all()
        self._ai_window.position_window()

        GLib.idle_add(lambda: self._fetch_ai_response(ai_query))

    def show_existing_window(self) -> bool:
        """Show the existing AI window if it has an active conversation. Returns True if shown."""
        if self._ai_window and self._ai_window.get_conversation():
            self._ai_window.show_all()
            self._ai_window.position_window()
            self._ai_window.focus_input()
            return True
        return False

    def _on_followup_query(self, followup_query: str) -> None:
        """Handle follow-up query from the AI window."""
        if not self._ai_window:
            return

        self._ai_window.add_query(followup_query)
        self._ai_window.show_loading()

        conversation = self._ai_window.get_conversation()
        GLib.idle_add(
            lambda: self._fetch_ai_response_with_context(conversation)
        )

    # def _fetch_ai_response(self, ai_query: str) -> bool:
    #     """Fetch AI response from Ollama with streaming (runs in background)."""
    #     try:
    #         url = f"{self._ollama_host}/api/generate"
    #         data = {
    #             "model": self._ollama_model,
    #             "prompt": ai_query,
    #             "system": "Answer in exactly 2-3 sentences maximum. Be concise and direct.",
    #             "stream": True,
    #             "num_predict": 100,
    #         }

    #         req = urllib.request.Request(
    #             url,
    #             data=json.dumps(data).encode("utf-8"),
    #             headers={"Content-Type": "application/json"},
    #         )

    #         logger.info("Querying Ollama AI: %s", ai_query)

    #         full_response = ""
    #         with urllib.request.urlopen(req, timeout=60) as response:
    #             for line in response:
    #                 if line:
    #                     chunk = json.loads(line.decode("utf-8"))
    #                     token = chunk.get("response", "")
    #                     full_response += token
    #                     GLib.idle_add(lambda r=full_response: self._ai_window.update_response(r) if self._ai_window else None)

    #             GLib.idle_add(lambda: self._ai_window.finalize_response() if self._ai_window else None)

    #     except Exception as e:
    #         error_msg = str(e)
    #         logger.error("Failed to query AI: %s", error_msg)
    #         GLib.idle_add(lambda err=error_msg: self._ai_window.add_error(err) if self._ai_window else None)

    #     return False

    def _fetch_ai_response(self, ai_query: str) -> bool:
        """Fetch AI response from Hugging Face using OpenAI client."""
        try:
            logger.info("Querying HF API: %s", ai_query)

            completion = self._client.chat.completions.create(
                model=self._hf_model,
                messages=[{"role": "user", "content": ai_query}],
            )

            full_response = completion.choices[0].message.content
            GLib.idle_add(
                lambda: (
                    self._ai_window.update_response(full_response)
                    if self._ai_window
                    else None
                )
            )
            GLib.idle_add(
                lambda: (
                    self._ai_window.finalize_response()
                    if self._ai_window
                    else None
                )
            )

        except Exception as e:
            error_msg = str(e)
            logger.error("Failed to query HF API: %s", error_msg)
            GLib.idle_add(
                lambda err=error_msg: (
                    self._ai_window.add_error(err)
                    if self._ai_window
                    else None
                )
            )

        return False

    # def _fetch_ai_response_with_context(self, conversation):
    #     """Query Ollama AI with conversation context, streaming response."""
    #     try:
    #         url = f"{self._ollama_host}/api/chat"
    #         messages = [{"role": "system", "content": "Answer in exactly 2-3 sentences maximum. Be concise and direct."}]

    #         for msg in conversation:
    #             if msg["type"] == "query":
    #                 messages.append({"role": "user", "content": msg["content"]})
    #             elif msg["type"] == "response":
    #                 messages.append({"role": "assistant", "content": msg["content"]})

    #         data = {
    #             "model": self._ollama_model,
    #             "messages": messages,
    #             "stream": True,
    #         }

    #         req = urllib.request.Request(
    #             url,
    #             data=json.dumps(data).encode("utf-8"),
    #             headers={"Content-Type": "application/json"},
    #         )

    #         logger.info("Querying Ollama AI with context")

    #         full_response = ""
    #         with urllib.request.urlopen(req, timeout=60) as response:
    #             for line in response:
    #                 if line:
    #                     chunk = json.loads(line.decode("utf-8"))
    #                     token = chunk.get("message", {}).get("content", "")
    #                     full_response += token
    #                     GLib.idle_add(lambda r=full_response: self._ai_window.update_response(r) if self._ai_window else None)

    #             GLib.idle_add(lambda: self._ai_window.finalize_response() if self._ai_window else None)

    #     except Exception as e:
    #         logger.error("Failed to query AI with context: %s", e)
    #         GLib.idle_add(lambda: self._ai_window.add_error(str(e)) if self._ai_window else None)

    #     return False

    def _fetch_ai_response_with_context(self, conversation: list) -> bool:
        """Fetch AI response with conversation context."""
        try:
            if not conversation:
                return False

            messages = []
            for msg in conversation:
                if msg["type"] == "query":
                    messages.append({"role": "user", "content": msg["content"]})
                elif msg["type"] == "response":
                    messages.append(
                        {"role": "assistant", "content": msg["content"]}
                    )

            if not messages:
                return False

            logger.info("Querying HF API with context")

            completion = self._client.chat.completions.create(
                model=self._hf_model,
                messages=messages,
            )

            full_response = completion.choices[0].message.content
            GLib.idle_add(
                lambda: (
                    self._ai_window.update_response(full_response)
                    if self._ai_window
                    else None
                )
            )
            GLib.idle_add(
                lambda: (
                    self._ai_window.finalize_response()
                    if self._ai_window
                    else None
                )
            )

        except Exception as e:
            error_msg = str(e)
            logger.error("Failed to query HF API with context: %s", error_msg)
            GLib.idle_add(
                lambda err=error_msg: (
                    self._ai_window.add_error(err)
                    if self._ai_window
                    else None
                )
            )

        return False
