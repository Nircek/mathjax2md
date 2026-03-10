from __future__ import annotations

import platform
import sys
import time
from html.parser import HTMLParser

from .converter import html_to_markdown


class _DetectionParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.seen_tag = False

    def handle_starttag(self, tag, attrs):  # type: ignore[override]
        self.seen_tag = True

    def handle_startendtag(self, tag, attrs):  # type: ignore[override]
        self.seen_tag = True


def _is_probable_html(text: str) -> bool:
    """
    Heuristic check for whether the clipboard text is HTML.

    We require at least one HTML tag to be present and that the
    built-in HTML parser can process the text without errors.
    """
    if "<" not in text or ">" not in text:
        return False

    parser = _DetectionParser()
    try:
        parser.feed(text)
        parser.close()
    except Exception:
        return False
    return parser.seen_tag


def _run_windows_clipboard_monitor() -> None:
    """
    Windows-specific clipboard monitor using clipboard_monitor and pywin32.
    Falls back to the portable polling monitor if those packages
    are not available.
    """
    try:
        import clipboard_monitor  # type: ignore[import]
        import win32clipboard  # type: ignore[import]
        import win32con  # type: ignore[import]
    except ImportError as exc:  # pragma: no cover - environment dependent
        print(
            "Windows clipboard monitor requires 'clipboard-monitor' and 'pywin32'. "
            "Falling back to portable polling mode (pyperclip).",
            file=sys.stderr,
        )
        _run_portable_clipboard_monitor()
        return

    def _set_clipboard_text(text: str) -> None:
        win32clipboard.OpenClipboard()
        try:
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardData(win32con.CF_UNICODETEXT, text)
        finally:
            win32clipboard.CloseClipboard()

    def _on_text(copied_text: str) -> None:
        # Only act on content that looks like HTML.
        if not _is_probable_html(copied_text):
            return

        markdown = html_to_markdown(copied_text)
        _set_clipboard_text(markdown)

    clipboard_monitor.on_text(_on_text)
    print(
        "mathjax2md clipboard monitor (Windows, event-driven) is running. "
        "Copy some HTML to convert it to Markdown. "
        "Press Ctrl+C to exit."
    )
    try:
        clipboard_monitor.wait()
    except KeyboardInterrupt:
        pass


def _run_portable_clipboard_monitor(poll_interval: float = 0.5) -> None:
    """
    Portable clipboard monitor using pyperclip and polling.
    Works on macOS, Linux, and as a fallback on Windows.
    """
    try:
        import pyperclip  # type: ignore[import]
    except ImportError as exc:  # pragma: no cover - environment dependent
        print(
            "Portable clipboard monitor requires the 'pyperclip' package.",
            file=sys.stderr,
        )
        print(f"Import error: {exc}", file=sys.stderr)
        raise SystemExit(1)

    print(
        "mathjax2md clipboard monitor (portable polling) is running. "
        "Copy some HTML to convert it to Markdown. "
        "Press Ctrl+C to exit."
    )

    last_value: str | None = None

    try:
        while True:
            try:
                current = pyperclip.paste()
            except pyperclip.PyperclipException:
                time.sleep(poll_interval)
                continue

            if not current or current == last_value or not isinstance(current, str):
                last_value = current
                time.sleep(poll_interval)
                continue

            if not _is_probable_html(current):
                last_value = current
                time.sleep(poll_interval)
                continue

            markdown = html_to_markdown(current)
            try:
                pyperclip.copy(markdown)
                last_value = markdown
            except pyperclip.PyperclipException:
                last_value = current

            time.sleep(poll_interval)
    except KeyboardInterrupt:
        pass


def main() -> None:
    """
    CLI entrypoint that monitors the clipboard and converts copied HTML
    (e.g. MathJax-rendered HTML) into Markdown.

    On Windows it prefers clipboard_monitor (event-driven). On other
    platforms, or as a fallback, it uses pyperclip with a simple polling
    loop so it remains portable.
    """
    if platform.system() == "Windows":
        _run_windows_clipboard_monitor()
    else:
        _run_portable_clipboard_monitor()


if __name__ == "__main__":  # pragma: no cover - manual invocation
    main()

