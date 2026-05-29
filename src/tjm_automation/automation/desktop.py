"""Desktop state helpers."""

from __future__ import annotations

import ctypes
import platform
import time


DESKTOP_WINDOW_CLASSES = {"Progman", "WorkerW"}


def foreground_window_class() -> str | None:
    """Return the current foreground window class on Windows."""
    if platform.system().lower() != "windows":
        return None
    user32 = ctypes.windll.user32
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return None
    buffer = ctypes.create_unicode_buffer(256)
    length = user32.GetClassNameW(hwnd, buffer, len(buffer))
    if length <= 0:
        return None
    return buffer.value


def is_desktop_foreground() -> bool:
    """Check whether Win+D would likely toggle away from an already visible desktop."""
    return foreground_window_class() in DESKTOP_WINDOW_CLASSES


def show_desktop(*, settle_seconds: float = 0.8) -> str:
    """Use Win+D when needed and wait briefly before screenshotting."""
    import pyautogui

    pyautogui.FAILSAFE = True
    if is_desktop_foreground():
        time.sleep(min(settle_seconds, 0.2))
        return "already_desktop"
    pyautogui.hotkey("win", "d")
    time.sleep(settle_seconds)
    return "win+d"
