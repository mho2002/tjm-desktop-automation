from __future__ import annotations

from pathlib import Path

from tjm_automation.config import AppConfig
from tjm_automation.windows_utils import ensure_target_dir, run_preflight


def test_ensure_target_dir_creates_folder(tmp_path) -> None:
    config = AppConfig(output_folder_name="tjm-project")
    target = ensure_target_dir(config, tmp_path)
    assert target == tmp_path / "tjm-project"
    assert target.exists()


def test_preflight_fails_when_notepad_open(monkeypatch, tmp_path) -> None:
    shortcut = tmp_path / "Notepad.lnk"
    shortcut.write_text("", encoding="utf-8")
    monkeypatch.setattr("tjm_automation.windows_utils.is_windows", lambda: True)
    monkeypatch.setattr("tjm_automation.windows_utils.set_dpi_awareness", lambda: (True, "ok"))
    monkeypatch.setattr("tjm_automation.windows_utils.get_primary_monitor_size", lambda: (1920, 1080))
    monkeypatch.setattr("tjm_automation.windows_utils.get_desktop_path", lambda: tmp_path)
    monkeypatch.setattr("tjm_automation.windows_utils.is_notepad_open", lambda: True)
    result = run_preflight(AppConfig())
    checks = {check.name: check for check in result.checks}
    assert result.passed is False
    assert checks["notepad_not_open"].passed is False


def test_find_shortcut_preflight_passes_when_clean(monkeypatch, tmp_path) -> None:
    (tmp_path / "Notepad.lnk").write_text("", encoding="utf-8")
    monkeypatch.setattr("tjm_automation.windows_utils.is_windows", lambda: True)
    monkeypatch.setattr("tjm_automation.windows_utils.set_dpi_awareness", lambda: (True, "ok"))
    monkeypatch.setattr("tjm_automation.windows_utils.get_primary_monitor_size", lambda: (1920, 1080))
    monkeypatch.setattr("tjm_automation.windows_utils.get_desktop_path", lambda: tmp_path)
    monkeypatch.setattr("tjm_automation.windows_utils.is_notepad_open", lambda: False)
    result = run_preflight(AppConfig())
    assert result.passed is True
    assert Path(result.checks[-2].message).exists()
