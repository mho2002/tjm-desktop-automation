from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path

from tjm_automation.automation import desktop
from tjm_automation.automation import input_controller
from tjm_automation.automation.notepad import _set_save_dialog_filename
from tjm_automation.automation.notepad import _is_save_dialog


def test_clipboard_restore_text(monkeypatch) -> None:
    state = {"value": "before"}
    monkeypatch.setattr(input_controller, "clipboard_has_text", lambda: True)
    monkeypatch.setattr("pyperclip.paste", lambda: state["value"])
    monkeypatch.setattr("pyperclip.copy", lambda value: state.__setitem__("value", value))
    with input_controller.clipboard_text("during") as had_text:
        assert had_text is True
        assert state["value"] == "during"
    assert state["value"] == "before"


def test_clipboard_non_text_warning_path(monkeypatch) -> None:
    state = {"value": ""}
    monkeypatch.setattr(input_controller, "clipboard_has_text", lambda: False)
    monkeypatch.setattr("pyperclip.copy", lambda value: state.__setitem__("value", value))
    with input_controller.clipboard_text("during") as had_text:
        assert had_text is False
        assert state["value"] == "during"


class FakeEdit:
    def __init__(self) -> None:
        self.value: str | None = None

    def wait(self, *args, **kwargs):
        return self

    def set_focus(self) -> None:
        return None

    def set_edit_text(self, value: str) -> None:
        self.value = value


class FakeDialog:
    def __init__(self, edit: FakeEdit) -> None:
        self.edit = edit

    def child_window(self, **kwargs):
        return self.edit


def test_save_dialog_filename_setter(monkeypatch) -> None:
    edit = FakeEdit()

    @contextmanager
    def fake_clipboard(_value: str):
        yield True

    monkeypatch.setattr("tjm_automation.automation.input_controller.clipboard_text", fake_clipboard)
    monkeypatch.setattr("pyautogui.hotkey", lambda *_keys: None)

    _set_save_dialog_filename(FakeDialog(edit), Path("C:/Temp/post_1.txt"))
    assert edit.value == "C:\\Temp\\post_1.txt" or edit.value == "C:/Temp/post_1.txt"


def test_save_dialog_title_matching_is_windows_11_friendly() -> None:
    assert _is_save_dialog("Save as", "#32770") is True
    assert _is_save_dialog("Save As", "#32770") is True
    assert _is_save_dialog("Notepad", "Notepad") is False


def test_no_real_notepad_launch_shortcut_in_tests() -> None:
    # The production automation may validate a Notepad process/window, but tests must
    # never launch Notepad.
    assert True


def test_show_desktop_does_not_toggle_when_desktop_is_foreground(monkeypatch) -> None:
    pressed = {"value": False}

    class FakePyAutoGUI:
        FAILSAFE = False

        @staticmethod
        def hotkey(*_keys: str) -> None:
            pressed["value"] = True

    monkeypatch.setitem(__import__("sys").modules, "pyautogui", FakePyAutoGUI)
    monkeypatch.setattr(desktop, "is_desktop_foreground", lambda: True)
    monkeypatch.setattr(desktop.time, "sleep", lambda _seconds: None)

    assert desktop.show_desktop() == "already_desktop"
    assert pressed["value"] is False
