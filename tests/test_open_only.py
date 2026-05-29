from __future__ import annotations

from tjm_automation import runner
from tjm_automation.config import AppConfig
from tjm_automation.models import GroundingResult, PreflightCheck, PreflightResult


class FakeWindow:
    def window_text(self) -> str:
        return "Untitled - Notepad"


def test_open_only_closes_existing_notepad_and_does_not_save(monkeypatch, tmp_path) -> None:
    calls: list[object] = []
    config = AppConfig(artifacts_dir=tmp_path)

    monkeypatch.setattr(
        runner,
        "close_existing_notepads_without_saving",
        lambda timeout_seconds: calls.append(("close_existing", timeout_seconds)) or 1,
    )
    monkeypatch.setattr(
        runner,
        "run_preflight",
        lambda _config: PreflightResult(
            checks=[PreflightCheck(name="ok", passed=True, message="ok")]
        ),
    )
    monkeypatch.setattr(
        runner,
        "ground_with_retries",
        lambda *_args, **_kwargs: GroundingResult(
            found=True,
            box=(10, 10, 30, 30),
            center=(20, 20),
            confidence=0.9,
            method="test",
            explanation="ok",
            candidates=[],
        ),
    )
    monkeypatch.setattr(runner, "double_click", lambda center: calls.append(("click", center)))
    monkeypatch.setattr(
        runner,
        "wait_for_notepad",
        lambda timeout_seconds: calls.append(("wait", timeout_seconds)) or FakeWindow(),
    )
    monkeypatch.setattr(
        runner,
        "save_as",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(AssertionError("save_as called")),
    )

    result, artifacts = runner.open_only(config)

    assert result.found is True
    assert artifacts.root.exists()
    assert calls == [("close_existing", 5), ("click", (20, 20)), ("wait", 10)]
