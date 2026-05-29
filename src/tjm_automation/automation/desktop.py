"""Desktop state helpers."""

from __future__ import annotations

import time


def show_desktop(*, settle_seconds: float = 0.8) -> None:
    """Use Win+D once and wait briefly before screenshotting."""
    import pyautogui

    pyautogui.FAILSAFE = True
    pyautogui.hotkey("win", "d")
    time.sleep(settle_seconds)
