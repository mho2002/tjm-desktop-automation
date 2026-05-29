"""Local icon template extraction from Windows resources.

This module reads icon resources locally. It never launches Notepad.
"""

from __future__ import annotations

import ctypes
import os
from ctypes import wintypes
from pathlib import Path

from PIL import Image


BI_RGB = 0
DIB_RGB_COLORS = 0
DI_NORMAL = 0x0003


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ("biSize", wintypes.DWORD),
        ("biWidth", wintypes.LONG),
        ("biHeight", wintypes.LONG),
        ("biPlanes", wintypes.WORD),
        ("biBitCount", wintypes.WORD),
        ("biCompression", wintypes.DWORD),
        ("biSizeImage", wintypes.DWORD),
        ("biXPelsPerMeter", wintypes.LONG),
        ("biYPelsPerMeter", wintypes.LONG),
        ("biClrUsed", wintypes.DWORD),
        ("biClrImportant", wintypes.DWORD),
    ]


class BITMAPINFO(ctypes.Structure):
    _fields_ = [("bmiHeader", BITMAPINFOHEADER), ("bmiColors", wintypes.DWORD * 3)]


def _notepad_resource_paths() -> list[Path]:
    windir = os.environ.get("WINDIR", r"C:\Windows")
    candidates = [
        Path(windir) / "System32" / "notepad.exe",
        Path(windir) / "notepad.exe",
    ]
    return [path for path in candidates if path.exists()]


def _hicon_to_image(hicon: int, size: int) -> Image.Image | None:
    user32 = ctypes.windll.user32
    gdi32 = ctypes.windll.gdi32
    screen_dc = user32.GetDC(None)
    mem_dc = gdi32.CreateCompatibleDC(screen_dc)
    bits = ctypes.c_void_p()
    bmi = BITMAPINFO()
    bmi.bmiHeader.biSize = ctypes.sizeof(BITMAPINFOHEADER)
    bmi.bmiHeader.biWidth = size
    bmi.bmiHeader.biHeight = -size
    bmi.bmiHeader.biPlanes = 1
    bmi.bmiHeader.biBitCount = 32
    bmi.bmiHeader.biCompression = BI_RGB
    bitmap = gdi32.CreateDIBSection(screen_dc, ctypes.byref(bmi), DIB_RGB_COLORS, ctypes.byref(bits), None, 0)
    if not bitmap:
        gdi32.DeleteDC(mem_dc)
        user32.ReleaseDC(None, screen_dc)
        return None
    old = gdi32.SelectObject(mem_dc, bitmap)
    try:
        user32.DrawIconEx(mem_dc, 0, 0, hicon, size, size, 0, None, DI_NORMAL)
        raw = ctypes.string_at(bits, size * size * 4)
        return Image.frombuffer("RGBA", (size, size), raw, "raw", "BGRA", 0, 1).copy()
    finally:
        gdi32.SelectObject(mem_dc, old)
        gdi32.DeleteObject(bitmap)
        gdi32.DeleteDC(mem_dc)
        user32.ReleaseDC(None, screen_dc)


def extract_notepad_templates() -> list[Image.Image]:
    """Extract Notepad icon images locally when running on Windows."""
    if not hasattr(ctypes, "windll"):
        return []
    shell32 = ctypes.windll.shell32
    user32 = ctypes.windll.user32
    templates: list[Image.Image] = []
    for resource_path in _notepad_resource_paths():
        large = (wintypes.HICON * 1)()
        small = (wintypes.HICON * 1)()
        count = shell32.ExtractIconExW(str(resource_path), 0, large, small, 1)
        if count <= 0:
            continue
        for hicon in (large[0], small[0]):
            if not hicon:
                continue
            try:
                for size in (32, 48, 64):
                    image = _hicon_to_image(int(hicon), size)
                    if image is not None:
                        templates.append(image)
            finally:
                user32.DestroyIcon(hicon)
    return templates
