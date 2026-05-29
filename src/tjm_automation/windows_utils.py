"""Windows and filesystem utilities."""

from __future__ import annotations

import ctypes
import platform
import subprocess
import sys
from ctypes import wintypes
from pathlib import Path

from tjm_automation.config import AppConfig
from tjm_automation.models import PreflightCheck, PreflightResult


def is_windows() -> bool:
    return sys.platform.startswith("win")


def set_dpi_awareness() -> tuple[bool, str]:
    """Set process DPI awareness using local Windows APIs."""
    if not is_windows():
        return False, "not running on Windows"
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
        return True, "set per-monitor DPI awareness"
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
            return True, "set system DPI awareness"
        except Exception as exc:
            return False, f"could not set DPI awareness: {exc}"


def get_primary_monitor_size() -> tuple[int, int]:
    """Return the primary monitor size in pixels."""
    if is_windows():
        return (
            int(ctypes.windll.user32.GetSystemMetrics(0)),
            int(ctypes.windll.user32.GetSystemMetrics(1)),
        )
    try:
        import pyautogui

        size = pyautogui.size()
        return int(size.width), int(size.height)
    except Exception:
        return 0, 0


class _GUID(ctypes.Structure):
    _fields_ = [
        ("Data1", wintypes.DWORD),
        ("Data2", wintypes.WORD),
        ("Data3", wintypes.WORD),
        ("Data4", wintypes.BYTE * 8),
    ]


def _guid_from_string(value: str) -> _GUID:
    import uuid

    parsed = uuid.UUID(value)
    data4 = (wintypes.BYTE * 8).from_buffer_copy(parsed.bytes[8:])
    return _GUID(parsed.time_low, parsed.time_mid, parsed.time_hi_version, data4)


def get_desktop_path() -> Path:
    """Resolve the real Windows Desktop folder, with a safe home/Desktop fallback."""
    if is_windows():
        try:
            folder_id_desktop = _guid_from_string("B4BFCC3A-DB2C-424C-B029-7FE99A87C641")
            path_ptr = wintypes.LPWSTR()
            result = ctypes.windll.shell32.SHGetKnownFolderPath(
                ctypes.byref(folder_id_desktop),
                0,
                None,
                ctypes.byref(path_ptr),
            )
            if result == 0 and path_ptr.value:
                path = Path(path_ptr.value)
                ctypes.windll.ole32.CoTaskMemFree(path_ptr)
                return path
        except Exception:
            pass
    return Path.home() / "Desktop"


def ensure_target_dir(config: AppConfig, desktop_path: Path | None = None) -> Path:
    target = (desktop_path or get_desktop_path()) / config.output_folder_name
    target.mkdir(parents=True, exist_ok=True)
    return target


def find_notepad_shortcuts(desktop_path: Path | None = None) -> list[Path]:
    desktop = desktop_path or get_desktop_path()
    if not desktop.exists():
        return []
    return sorted(
        path
        for path in desktop.glob("*.lnk")
        if "notepad" in path.stem.casefold()
    )


def is_notepad_open() -> bool:
    """Return True when an existing Notepad window/process is detected."""
    if not is_windows():
        return False
    try:
        from pywinauto import findwindows

        if findwindows.find_windows(title_re=r".*Notepad.*"):
            return True
    except Exception:
        pass
    try:
        output = subprocess.run(
            ["tasklist", "/FI", "IMAGENAME eq notepad.exe"],
            check=False,
            capture_output=True,
            text=True,
            timeout=5,
        ).stdout
        return "notepad.exe" in output.casefold()
    except Exception:
        return False


def run_preflight(config: AppConfig) -> PreflightResult:
    """Run non-clicking environment checks."""
    checks: list[PreflightCheck] = []
    checks.append(
        PreflightCheck(
            name="os",
            passed=is_windows(),
            message=f"detected {platform.system()} {platform.release()}",
        )
    )
    dpi_ok, dpi_message = set_dpi_awareness()
    checks.append(PreflightCheck(name="dpi_awareness", passed=dpi_ok, message=dpi_message))
    width, height = get_primary_monitor_size()
    checks.append(
        PreflightCheck(
            name="resolution",
            passed=(width, height) == (config.required_width, config.required_height),
            message=f"primary monitor is {width}x{height}; required "
            f"{config.required_width}x{config.required_height}",
        )
    )
    desktop = get_desktop_path()
    checks.append(
        PreflightCheck(
            name="desktop_path",
            passed=desktop.exists(),
            message=str(desktop),
        )
    )
    shortcuts = find_notepad_shortcuts(desktop)
    checks.append(
        PreflightCheck(
            name="notepad_shortcut",
            passed=bool(shortcuts),
            message=", ".join(str(path) for path in shortcuts) or "no Notepad shortcut found",
        )
    )
    target = ensure_target_dir(config, desktop)
    checks.append(
        PreflightCheck(
            name="target_dir",
            passed=target.exists(),
            message=str(target),
        )
    )
    notepad_open = is_notepad_open()
    checks.append(
        PreflightCheck(
            name="notepad_not_open",
            passed=not notepad_open,
            message="Notepad is already open" if notepad_open else "Notepad is not open",
        )
    )
    return PreflightResult(checks=checks)
