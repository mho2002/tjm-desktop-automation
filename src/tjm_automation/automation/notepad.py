"""Local Notepad window validation and Save As automation."""

from __future__ import annotations

import time
from pathlib import Path


class NotepadAutomationError(RuntimeError):
    """Raised when Notepad GUI automation fails."""


def wait_for_notepad(timeout_seconds: float = 10.0):
    """Wait for a visible Notepad window after visual desktop launch."""
    from pywinauto import Desktop

    deadline = time.monotonic() + timeout_seconds
    last_error: Exception | None = None
    while time.monotonic() < deadline:
        try:
            window = Desktop(backend="uia").window(title_re=r".*Notepad.*")
            window.wait("visible", timeout=1)
            window.set_focus()
            return window
        except Exception as exc:
            last_error = exc
            time.sleep(0.25)
    raise NotepadAutomationError(f"Notepad did not launch in time: {last_error}")


def paste_content(content: str) -> bool:
    """Paste content into the focused Notepad window and restore text clipboard."""
    from tjm_automation.automation.input_controller import clipboard_text, paste_text

    with clipboard_text(content) as restored_text_clipboard:
        paste_text()
    return restored_text_clipboard


def _set_save_dialog_filename(dialog, target_path: Path) -> None:
    edit = None
    for candidate in (
        dict(auto_id="1001", control_type="Edit"),
        dict(control_type="Edit"),
    ):
        try:
            edit = dialog.child_window(**candidate)
            edit.wait("ready", timeout=2)
            break
        except Exception:
            edit = None
    if edit is None:
        raise NotepadAutomationError("Save As filename edit control was not found")
    edit.set_edit_text(str(target_path))


def save_as(target_path: Path, timeout_seconds: float = 10.0) -> None:
    """Save the current Notepad document through the Save As dialog."""
    import pyautogui
    from pywinauto import Desktop

    pyautogui.hotkey("ctrl", "s")
    desktop = Desktop(backend="uia")
    dialog = desktop.window(title_re=r".*(Save As|Save).*")
    try:
        dialog.wait("visible", timeout=timeout_seconds)
        dialog.set_focus()
        _set_save_dialog_filename(dialog, target_path)
        try:
            dialog.child_window(title_re=r"Save", control_type="Button").click_input()
        except Exception:
            pyautogui.press("enter")
    except Exception as exc:
        raise NotepadAutomationError(f"Save As automation failed: {exc}") from exc

    # Handle overwrite confirmation if it appears.
    for _ in range(20):
        try:
            confirm = desktop.window(title_re=r".*(Confirm|Replace|Save As).*")
            if confirm.exists(timeout=0.2):
                for title in ("Yes", "Replace", "OK"):
                    try:
                        confirm.child_window(title=title, control_type="Button").click_input()
                        return
                    except Exception:
                        pass
        except Exception:
            pass
        time.sleep(0.1)


def close_notepad(window) -> None:
    """Close a saved Notepad window."""
    try:
        window.close()
    except Exception as exc:
        raise NotepadAutomationError(f"could not close Notepad: {exc}") from exc
