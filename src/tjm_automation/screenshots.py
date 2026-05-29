"""Screenshot capture helpers."""

from __future__ import annotations

from dataclasses import dataclass

from PIL import Image


@dataclass(frozen=True)
class ScreenshotResult:
    image: Image.Image
    method: str


class ScreenshotError(RuntimeError):
    """Raised when all screenshot methods fail."""


def capture_screenshot() -> ScreenshotResult:
    """Capture the primary monitor using mss, with PyAutoGUI fallback."""
    try:
        import mss

        with mss.mss() as sct:
            monitor = sct.monitors[1]
            grabbed = sct.grab(monitor)
            image = Image.frombytes("RGB", grabbed.size, grabbed.rgb)
            return ScreenshotResult(image=image, method="mss")
    except Exception as primary_error:
        try:
            import pyautogui

            image = pyautogui.screenshot().convert("RGB")
            return ScreenshotResult(image=image, method="pyautogui")
        except Exception as fallback_error:
            raise ScreenshotError(
                f"screenshot failed with mss ({primary_error}) and PyAutoGUI ({fallback_error})"
            ) from fallback_error
