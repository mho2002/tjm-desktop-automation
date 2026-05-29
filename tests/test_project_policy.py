from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_no_forbidden_dependencies_in_pyproject() -> None:
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8").casefold()
    forbidden = ["openai", "easyocr", "pytesseract", "tesseract", "omniparser"]
    assert not any(term in pyproject for term in forbidden)


def test_no_direct_notepad_launch_in_source() -> None:
    source = "\n".join(
        path.read_text(encoding="utf-8")
        for path in (ROOT / "src").rglob("*.py")
    ).casefold()
    assert "popen(['notepad.exe'" not in source
    assert 'popen(["notepad.exe"' not in source
    assert "run(['notepad.exe'" not in source
    assert 'run(["notepad.exe"' not in source


def test_no_direct_final_file_writes_in_runner() -> None:
    runner = (ROOT / "src" / "tjm_automation" / "runner.py").read_text(
        encoding="utf-8"
    )
    assert ".write_text(" not in runner
