"""Mouse, keyboard, and clipboard helpers."""

from __future__ import annotations

import ctypes
from contextlib import contextmanager
from typing import Iterator


CF_UNICODETEXT = 13


def clipboard_has_text() -> bool:
    try:
        return bool(ctypes.windll.user32.IsClipboardFormatAvailable(CF_UNICODETEXT))
    except Exception:
        return True


def double_click(center: tuple[int, int]) -> None:
    import pyautogui

    pyautogui.FAILSAFE = True
    pyautogui.doubleClick(center[0], center[1])


def paste_text() -> None:
    import pyautogui

    pyautogui.FAILSAFE = True
    pyautogui.hotkey("ctrl", "v")


@contextmanager
def clipboard_text(content: str) -> Iterator[bool]:
    """Temporarily set text clipboard content.

    Yields True when the previous clipboard had text and was restorable.
    """
    import pyperclip

    had_text = clipboard_has_text()
    previous_text: str | None = None
    if had_text:
        try:
            previous_text = pyperclip.paste()
        except Exception:
            had_text = False
    pyperclip.copy(content)
    try:
        yield had_text
    finally:
        if had_text and previous_text is not None:
            pyperclip.copy(previous_text)
