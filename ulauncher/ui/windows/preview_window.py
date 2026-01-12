from __future__ import annotations

import logging
from typing import Any

from gi.repository import Gdk, Gtk

from ulauncher.utils.settings import Settings

logger = logging.getLogger()

try:
    import gi
    gi.require_version("WebKit2", "4.1")
    from gi.repository import WebKit2
    WEBKIT_AVAILABLE = True
except (ImportError, ValueError):
    WEBKIT_AVAILABLE = False
    logger.warning("WebKit2GTK not available. Preview window will not function. Install 'gir1.2-webkit2-4.1'.")


class PreviewWindow(Gtk.Window):
    """
    A window that displays web content using WebKit2GTK.
    Used for showing Google search results, AI responses, etc.
    """

    _webview: WebKit2.WebView | None = None

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(
            decorated=True,
            deletable=True,
            resizable=True,
            skip_pager_hint=True,
            skip_taskbar_hint=True,
            title="Ulauncher Preview",
            type_hint=Gdk.WindowTypeHint.NORMAL,
            window_position=Gtk.WindowPosition.CENTER,
            **kwargs,
        )

        if not WEBKIT_AVAILABLE:
            logger.error("Cannot create PreviewWindow: WebKit2GTK is not available")
            return

        # Set window size from settings or defaults (60% width, 35% height of screen for minimal look)
        settings = Settings.load()
        screen = Gdk.Screen.get_default()
        if screen:
            monitor = screen.get_primary_monitor()
            geometry = screen.get_monitor_geometry(monitor)
            default_width = int(geometry.width * 0.6)
            default_height = int(geometry.height * 0.35)
            width = settings.get("search_window_width", default_width)
            height = settings.get("search_window_height", default_height)
            self.set_default_size(width, height)

        # Apply dark background color (same gray as prompt)
        self._apply_styling()

        # Create outer container with gray background and margin
        outer_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        outer_box.set_name("preview-outer")
        self.add(outer_box)

        # Create inner frame with margin (approx 1/4 inch = 6-7 pixels at 96 DPI)
        margin = 18  # ~1/4 inch margin
        inner_frame = Gtk.Frame()
        inner_frame.set_shadow_type(Gtk.ShadowType.NONE)
        inner_frame.set_margin_top(margin)
        inner_frame.set_margin_bottom(margin)
        inner_frame.set_margin_start(margin)
        inner_frame.set_margin_end(margin)
        outer_box.pack_start(inner_frame, True, True, 0)

        # Create container for WebView
        container = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        inner_frame.add(container)

        # Create WebView
        self._webview = WebKit2.WebView()

        # Configure WebView settings for dark mode
        settings = self._webview.get_settings()
        settings.set_property("enable-javascript", True)
        settings.set_property("enable-plugins", False)
        settings.set_property("enable-java", False)

        # Inject dark mode CSS after page load
        self._webview.connect("load-changed", self._on_load_changed)

        # Add scrolling container for WebView
        scrolled_window = Gtk.ScrolledWindow()
        scrolled_window.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        scrolled_window.add(self._webview)

        container.pack_start(scrolled_window, True, True, 0)

        # Connect keyboard events for closing with Escape
        self.connect("key-press-event", self._on_key_press)

        # Connect delete event
        self.connect("delete-event", self._on_delete_event)

    def _apply_styling(self) -> None:
        """Apply CSS styling for dark gray background."""
        css_provider = Gtk.CssProvider()
        css_data = b"""
            #preview-outer {
                background-color: #303030;
            }
        """
        css_provider.load_from_data(css_data)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

    def _on_load_changed(self, webview: WebKit2.WebView, load_event: WebKit2.LoadEvent) -> None:
        """Inject dark mode CSS when page finishes loading."""
        if load_event == WebKit2.LoadEvent.FINISHED:
            dark_css = """
                (function() {
                    var style = document.createElement('style');
                    style.innerHTML = `
                        html, body {
                            background-color: #1e1e1e !important;
                            color: #d4d4d4 !important;
                            filter: invert(0.9) hue-rotate(180deg);
                        }
                        img, video, iframe {
                            filter: invert(1) hue-rotate(180deg);
                        }
                    `;
                    document.head.appendChild(style);
                })();
            """
            webview.run_javascript(dark_css, None, None, None)

    def _on_close_clicked(self, _button: Gtk.Button) -> None:
        """Handle close button click."""
        self.hide()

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

    def load_url(self, url: str) -> None:
        """Load a URL in the preview window."""
        if not WEBKIT_AVAILABLE or not self._webview:
            logger.error("Cannot load URL: WebKit2GTK is not available")
            return

        logger.info("Loading URL in preview window: %s", url)
        self._webview.load_uri(url)
        self.show_all()
        self.position_window()

    def load_html(self, html: str, base_uri: str = "about:blank") -> None:
        """Load HTML content directly into the preview window."""
        if not WEBKIT_AVAILABLE or not self._webview:
            logger.error("Cannot load HTML: WebKit2GTK is not available")
            return

        logger.info("Loading HTML content in preview window")
        self._webview.load_html(html, base_uri)
        self.show_all()
        self.position_window()

    def position_window(self) -> None:
        """Position window at upper-middle of screen."""
        screen = Gdk.Screen.get_default()
        if screen:
            monitor = screen.get_primary_monitor()
            geometry = screen.get_monitor_geometry(monitor)
            window_width, _window_height = self.get_size()
            pos_x = (geometry.width - window_width) // 2 + geometry.x
            pos_y = int(geometry.height * 0.15) + geometry.y  # 15% from top
            self.move(pos_x, pos_y)

    def clear(self) -> None:
        """Clear the webview content."""
        if self._webview:
            self._webview.load_html("", "about:blank")
