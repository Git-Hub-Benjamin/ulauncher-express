from __future__ import annotations

import logging
from typing import Any, Callable

from gi.repository import Gdk, GLib, Gtk, Pango

from ulauncher.utils.settings import Settings

logger = logging.getLogger()


class AIWindow(Gtk.Window):
    """
    A window for AI chat interactions with scrollable conversation history.
    """

    _conversation: list[dict]
    _on_followup: Callable[[str], None] | None
    _chat_box: Gtk.Box
    _input_entry: Gtk.Entry
    _scrolled_window: Gtk.ScrolledWindow
    _loading_box: Gtk.Box | None
    _current_response_label: Gtk.Label | None
    _current_response_box: Gtk.Box | None

    def __init__(self, on_followup: Callable[[str], None] | None = None, **kwargs: Any) -> None:
        super().__init__(
            decorated=True,
            deletable=True,
            resizable=True,
            skip_pager_hint=True,
            skip_taskbar_hint=True,
            title="Ulauncher AI",
            type_hint=Gdk.WindowTypeHint.NORMAL,
            window_position=Gtk.WindowPosition.CENTER,
            **kwargs,
        )

        self._conversation = []
        self._on_followup = on_followup
        self._loading_box = None
        self._current_response_label = None
        self._current_response_box = None

        # Set window size from settings or defaults (60% width, 35% height of screen)
        settings = Settings.load()
        screen = Gdk.Screen.get_default()
        if screen:
            monitor = screen.get_primary_monitor()
            geometry = screen.get_monitor_geometry(monitor)
            default_width = int(geometry.width * 0.6)
            default_height = int(geometry.height * 0.35)
            width = settings.get("ai_window_width", default_width)
            height = settings.get("ai_window_height", default_height)
            self.set_default_size(width, height)

        # Apply dark styling
        self._apply_styling()

        # Create outer container with gray background
        outer_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        outer_box.set_name("ai-outer")
        self.add(outer_box)

        # Create inner frame with margin (~1/4 inch)
        margin = 18
        inner_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        inner_box.set_margin_top(margin)
        inner_box.set_margin_bottom(margin)
        inner_box.set_margin_start(margin)
        inner_box.set_margin_end(margin)
        outer_box.pack_start(inner_box, True, True, 0)

        # Create scrolled window for chat history
        self._scrolled_window = Gtk.ScrolledWindow()
        self._scrolled_window.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self._scrolled_window.set_name("ai-scroll")
        inner_box.pack_start(self._scrolled_window, True, True, 0)

        # Create chat box inside scrolled window
        self._chat_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self._chat_box.set_name("ai-chat")
        self._scrolled_window.add(self._chat_box)

        # Create input container with horizontal line above
        input_container = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        input_container.set_margin_top(15)

        # Horizontal separator line
        separator = Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL)
        separator.set_name("ai-separator")
        input_container.pack_start(separator, False, False, 0)

        # Input entry that expands with window width
        input_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        input_box.set_halign(Gtk.Align.FILL)
        input_box.set_hexpand(True)
        input_box.set_margin_top(15)
        input_box.set_margin_start(20)
        input_box.set_margin_end(20)

        self._input_entry = Gtk.Entry()
        self._input_entry.set_placeholder_text("Ask a follow-up question...")
        self._input_entry.set_name("ai-input")
        self._input_entry.set_hexpand(True)
        self._input_entry.connect("activate", self._on_input_activate)
        input_box.pack_start(self._input_entry, True, True, 0)

        input_container.pack_start(input_box, False, False, 0)
        inner_box.pack_start(input_container, False, False, 0)

        # Connect events
        self.connect("key-press-event", self._on_key_press)
        self.connect("delete-event", self._on_delete_event)
        self.connect("show", self._on_show)

    def _apply_styling(self) -> None:
        """Apply CSS styling for dark theme."""
        css_provider = Gtk.CssProvider()
        css_data = b"""
            #ai-outer {
                background-color: #303030;
            }
            #ai-chat {
                background-color: #1e1e1e;
            }
            #ai-scroll {
                background-color: #1e1e1e;
            }
            #ai-separator {
                background-color: #444;
                min-height: 1px;
            }
            #ai-input {
                background-color: #2d2d2d;
                color: #d4d4d4;
                border: 1px solid #444;
                border-radius: 4px;
                padding: 10px;
                font-size: 16px;
            }
            #ai-input:focus {
                border-color: #0078d4;
            }
            .query-label {
                color: #569cd6;
                font-size: 18px;
                font-weight: 500;
            }
            .response-label {
                color: #d4d4d4;
                font-size: 16px;
            }
            .error-label {
                color: #f48771;
                font-size: 16px;
            }
            .arrow-label {
                color: #0078d4;
                font-size: 20px;
                font-weight: bold;
            }
            .loading-label {
                color: #888;
                font-size: 14px;
            }
        """
        css_provider.load_from_data(css_data)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

    def _on_show(self, _widget: Gtk.Widget) -> None:
        """Focus input entry when window is shown."""
        self._input_entry.grab_focus()

    def _on_key_press(self, _widget: Gtk.Widget, event: Gdk.EventKey) -> bool:
        """Handle keyboard shortcuts."""
        if event.keyval == Gdk.KEY_Escape:
            self.hide()
            return True
        return False

    def _on_delete_event(self, _widget: Gtk.Widget, _event: Gdk.Event) -> bool:
        """Prevent window destruction, just hide it."""
        self.hide()
        return True

    def _on_input_activate(self, entry: Gtk.Entry) -> None:
        """Handle Enter key in input entry."""
        query = entry.get_text().strip()
        if query and self._on_followup:
            entry.set_text("")
            self._on_followup(query)

    def add_query(self, query: str) -> None:
        """Add a user query to the conversation."""
        self._conversation.append({"type": "query", "content": query})

        # Create query display
        query_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        query_box.set_margin_start(10)
        query_box.set_margin_end(10)
        query_box.set_margin_top(5)

        # Arrow
        arrow_label = Gtk.Label(label="→")
        arrow_label.get_style_context().add_class("arrow-label")
        query_box.pack_start(arrow_label, False, False, 0)

        # Query text
        query_label = Gtk.Label(label=query)
        query_label.set_line_wrap(True)
        query_label.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
        query_label.set_xalign(0)
        query_label.set_selectable(True)
        query_label.get_style_context().add_class("query-label")
        query_box.pack_start(query_label, True, True, 0)

        self._chat_box.pack_start(query_box, False, False, 0)

        # Add separator
        sep = Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL)
        sep.set_name("ai-separator")
        sep.set_margin_start(10)
        sep.set_margin_end(10)
        sep.set_margin_top(8)
        sep.set_margin_bottom(8)
        self._chat_box.pack_start(sep, False, False, 0)

        self._chat_box.show_all()
        self._scroll_to_bottom()

    def update_response(self, response: str) -> None:
        """Update the current streaming response."""
        # Remove loading indicator on first token
        if self._loading_box:
            self._remove_loading()

        # Create response display on first update
        if not self._current_response_label:
            self._current_response_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
            self._current_response_box.set_margin_start(10)
            self._current_response_box.set_margin_end(10)

            self._current_response_label = Gtk.Label(label="")
            self._current_response_label.set_line_wrap(True)
            self._current_response_label.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
            self._current_response_label.set_xalign(0)
            self._current_response_label.set_selectable(True)
            self._current_response_label.get_style_context().add_class("response-label")
            self._current_response_box.pack_start(self._current_response_label, False, False, 0)

            self._chat_box.pack_start(self._current_response_box, False, False, 0)
            self._chat_box.show_all()

        # Update label text
        self._current_response_label.set_text(response)
        self._scroll_to_bottom()

    def finalize_response(self) -> None:
        """Finalize the current streaming response."""
        if self._current_response_label:
            response = self._current_response_label.get_text()
            self._conversation.append({"type": "response", "content": response})

            # Add separator after finalized response
            sep = Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL)
            sep.set_name("ai-separator")
            sep.set_margin_start(10)
            sep.set_margin_end(10)
            sep.set_margin_top(8)
            sep.set_margin_bottom(8)
            self._chat_box.pack_start(sep, False, False, 0)

            self._chat_box.show_all()
            self._scroll_to_bottom()
            self._input_entry.grab_focus()

            # Reset streaming state
            self._current_response_label = None
            self._current_response_box = None

    def add_response(self, response: str) -> None:
        """Add an AI response to the conversation (non-streaming fallback)."""
        self._conversation.append({"type": "response", "content": response})

        # Remove loading indicator if present
        self._remove_loading()

        # Create response display
        response_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        response_box.set_margin_start(10)
        response_box.set_margin_end(10)

        response_label = Gtk.Label(label=response)
        response_label.set_line_wrap(True)
        response_label.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
        response_label.set_xalign(0)
        response_label.set_selectable(True)
        response_label.get_style_context().add_class("response-label")
        response_box.pack_start(response_label, False, False, 0)

        self._chat_box.pack_start(response_box, False, False, 0)

        # Add separator
        sep = Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL)
        sep.set_name("ai-separator")
        sep.set_margin_start(10)
        sep.set_margin_end(10)
        sep.set_margin_top(8)
        sep.set_margin_bottom(8)
        self._chat_box.pack_start(sep, False, False, 0)

        self._chat_box.show_all()
        self._scroll_to_bottom()
        self._input_entry.grab_focus()

    def add_error(self, error: str) -> None:
        """Add an error message to the conversation."""
        # Remove loading indicator if present
        self._remove_loading()

        # Create error display
        error_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        error_box.set_margin_start(10)
        error_box.set_margin_end(10)

        error_label = Gtk.Label(label=f"Error: {error}")
        error_label.set_line_wrap(True)
        error_label.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
        error_label.set_xalign(0)
        error_label.get_style_context().add_class("error-label")
        error_box.pack_start(error_label, False, False, 0)

        self._chat_box.pack_start(error_box, False, False, 0)

        # Add separator
        sep = Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL)
        sep.set_name("ai-separator")
        sep.set_margin_start(10)
        sep.set_margin_end(10)
        sep.set_margin_top(8)
        sep.set_margin_bottom(8)
        self._chat_box.pack_start(sep, False, False, 0)

        self._chat_box.show_all()
        self._scroll_to_bottom()
        self._input_entry.grab_focus()

    def show_loading(self) -> None:
        """Show loading indicator."""
        self._loading_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        self._loading_box.set_margin_start(10)
        self._loading_box.set_margin_end(10)

        loading_label = Gtk.Label(label="Thinking...")
        loading_label.get_style_context().add_class("loading-label")
        self._loading_box.pack_start(loading_label, False, False, 0)

        self._chat_box.pack_start(self._loading_box, False, False, 0)
        self._chat_box.show_all()
        self._scroll_to_bottom()

    def _remove_loading(self) -> None:
        """Remove loading indicator."""
        if self._loading_box:
            self._chat_box.remove(self._loading_box)
            self._loading_box = None

    def _scroll_to_bottom(self) -> None:
        """Scroll chat to bottom."""
        def scroll() -> bool:
            adj = self._scrolled_window.get_vadjustment()
            adj.set_value(adj.get_upper() - adj.get_page_size())
            return False
        # Delay scroll to allow layout to complete
        GLib.timeout_add(50, scroll)

    def get_conversation(self) -> list[dict]:
        """Get the conversation history."""
        return self._conversation.copy()

    def clear(self) -> None:
        """Clear the conversation."""
        self._conversation = []
        for child in self._chat_box.get_children():
            self._chat_box.remove(child)

    def position_window(self) -> None:
        """Position window at upper-middle of screen."""
        screen = Gdk.Screen.get_default()
        if screen:
            monitor = screen.get_primary_monitor()
            geometry = screen.get_monitor_geometry(monitor)
            window_width, _window_height = self.get_size()
            pos_x = (geometry.width - window_width) // 2 + geometry.x
            pos_y = int(geometry.height * 0.15) + geometry.y
            self.move(pos_x, pos_y)

    def focus_input(self) -> None:
        """Focus the input entry field."""
        self._input_entry.grab_focus()
