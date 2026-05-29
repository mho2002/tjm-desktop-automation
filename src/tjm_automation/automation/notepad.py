"""Local Notepad window validation and Save As automation."""

from __future__ import annotations

import ctypes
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


def find_notepad_windows():
    """Return visible Notepad windows without opening a new Notepad process."""
    from pywinauto import Desktop

    windows = []
    for window in Desktop(backend="uia").windows():
        try:
            title = window.window_text()
            class_name = window.element_info.class_name
            if "notepad" in title.casefold() and class_name == "Notepad":
                windows.append(window)
        except Exception:
            pass
    return windows


def _click_discard_save_prompt(timeout_seconds: float = 3.0) -> bool:
    from pywinauto import Desktop

    desktop = Desktop(backend="uia")
    button_titles = (
        "Don't Save",
        "Don't save",
        "Do not save",
        "No",
        "Discard",
    )
    deadline = time.monotonic() + timeout_seconds
    while time.monotonic() < deadline:
        for window in desktop.windows():
            for title in button_titles:
                try:
                    button = window.child_window(title=title, control_type="Button")
                    if button.exists(timeout=0.1):
                        button.click_input()
                        return True
                except Exception:
                    pass
        time.sleep(0.1)
    return False


def close_existing_notepads_without_saving(timeout_seconds: float = 5.0) -> int:
    """Close already-open Notepad windows and discard unsaved prompts."""
    closed_count = 0
    for window in find_notepad_windows():
        try:
            window.set_focus()
            window.close()
            _click_discard_save_prompt(timeout_seconds=2.0)
            deadline = time.monotonic() + timeout_seconds
            while time.monotonic() < deadline:
                try:
                    if not window.exists(timeout=0.2):
                        closed_count += 1
                        break
                    _click_discard_save_prompt(timeout_seconds=0.5)
                except Exception:
                    closed_count += 1
                    break
            else:
                raise NotepadAutomationError("existing Notepad window did not close")
        except Exception as exc:
            raise NotepadAutomationError(f"could not close existing Notepad: {exc}") from exc
    return closed_count


def paste_content(content: str) -> bool:
    """Paste content into the focused Notepad window and restore text clipboard."""
    from tjm_automation.automation.input_controller import clipboard_text, paste_text

    with clipboard_text(content) as restored_text_clipboard:
        paste_text()
    return restored_text_clipboard


def _set_save_dialog_filename(dialog, target_path: Path) -> None:
    import pyautogui

    from tjm_automation.automation.input_controller import clipboard_text

    target_value = str(target_path)
    edit = _find_filename_edit(dialog)
    edit.set_focus()
    try:
        edit.set_edit_text(target_value)
    except Exception:
        pass

    # Windows 11 common dialogs may expose several Edit controls with the same
    # automation id. Keyboard replacement after focusing the real File name box
    # makes the path assignment visible to the dialog itself.
    with clipboard_text(target_value):
        pyautogui.hotkey("ctrl", "a")
        pyautogui.hotkey("ctrl", "v")


def _find_filename_edit(dialog):
    for candidate in (
        dict(title="File name:", auto_id="1001", control_type="Edit"),
        dict(title="File name:", control_type="Edit"),
        dict(auto_id="FileNameControlHost", control_type="ComboBox"),
    ):
        try:
            control = dialog.child_window(**candidate)
            control.wait("ready", timeout=2)
            if candidate.get("control_type") == "ComboBox":
                edit = control.child_window(control_type="Edit")
                edit.wait("ready", timeout=2)
                return edit
            return control
        except Exception:
            pass

    for edit in dialog.descendants(control_type="Edit"):
        try:
            info = edit.element_info
            if edit.window_text() == "File name:" or info.automation_id == "1001":
                edit.wait("ready", timeout=2)
                return edit
        except Exception:
            pass
    raise NotepadAutomationError("Save As filename edit control was not found")


def _foreground_window_info() -> tuple[int, str, str]:
    user32 = ctypes.windll.user32
    hwnd = int(user32.GetForegroundWindow())
    title = ctypes.create_unicode_buffer(512)
    class_name = ctypes.create_unicode_buffer(256)
    if hwnd:
        user32.GetWindowTextW(hwnd, title, len(title))
        user32.GetClassNameW(hwnd, class_name, len(class_name))
    return hwnd, title.value, class_name.value


def _window_info(hwnd: int) -> tuple[str, str, bool]:
    user32 = ctypes.windll.user32
    title = ctypes.create_unicode_buffer(512)
    class_name = ctypes.create_unicode_buffer(256)
    user32.GetWindowTextW(hwnd, title, len(title))
    user32.GetClassNameW(hwnd, class_name, len(class_name))
    return title.value, class_name.value, bool(user32.IsWindowVisible(hwnd))


def _is_save_dialog(title: str, class_name: str) -> bool:
    return class_name == "#32770" and "save" in title.casefold()


def _find_visible_save_dialog_handle() -> int | None:
    user32 = ctypes.windll.user32
    handles: list[int] = []
    callback_type = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

    def callback(hwnd, _lparam) -> bool:
        title, class_name, visible = _window_info(int(hwnd))
        if visible and _is_save_dialog(title, class_name):
            handles.append(int(hwnd))
            return False
        return True

    user32.EnumWindows(callback_type(callback), None)
    return handles[0] if handles else None


def _wait_for_save_dialog(timeout_seconds: float):
    from pywinauto import Desktop

    desktop = Desktop(backend="uia")
    deadline = time.monotonic() + timeout_seconds
    while time.monotonic() < deadline:
        hwnd, title, class_name = _foreground_window_info()
        if hwnd and _is_save_dialog(title, class_name):
            return desktop.window(handle=hwnd)
        save_dialog_handle = _find_visible_save_dialog_handle()
        if save_dialog_handle is not None:
            return desktop.window(handle=save_dialog_handle)
        for window in desktop.windows():
            try:
                if _is_save_dialog(window.window_text(), window.element_info.class_name):
                    return window
            except Exception:
                pass
        time.sleep(0.1)
    raise NotepadAutomationError("Save As dialog was not found")


def save_as(target_path: Path, timeout_seconds: float = 10.0) -> None:
    """Save the current Notepad document through the Save As dialog."""
    import pyautogui
    from pywinauto import Desktop

    desktop = Desktop(backend="uia")
    try:
        try:
            dialog = _wait_for_save_dialog(0.5)
        except Exception:
            pyautogui.hotkey("ctrl", "shift", "s")
            try:
                dialog = _wait_for_save_dialog(timeout_seconds)
            except Exception:
                pyautogui.hotkey("ctrl", "s")
                dialog = _wait_for_save_dialog(timeout_seconds)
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
    confirmation_clicked = False
    for _ in range(20):
        try:
            confirm = desktop.window(title_re=r".*(Confirm|Replace|Save As).*")
            if confirm.exists(timeout=0.2):
                for title in ("Yes", "Replace", "OK"):
                    try:
                        confirm.child_window(title=title, control_type="Button").click_input()
                        confirmation_clicked = True
                        break
                    except Exception:
                        pass
                if confirmation_clicked:
                    break
        except Exception:
            pass
        time.sleep(0.1)

    deadline = time.monotonic() + timeout_seconds
    while time.monotonic() < deadline:
        if target_path.exists():
            return
        time.sleep(0.1)
    raise NotepadAutomationError(f"Save As did not create the expected file: {target_path}")


def close_notepad(window) -> None:
    """Close a saved Notepad window."""
    try:
        window.close()
    except Exception as exc:
        raise NotepadAutomationError(f"could not close Notepad: {exc}") from exc
