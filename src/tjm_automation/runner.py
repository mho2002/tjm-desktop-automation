"""CLI orchestration for safe detection and full assignment flow."""

from __future__ import annotations

import time
from pathlib import Path

from tjm_automation.artifacts import (
    RunArtifacts,
    save_annotated_screenshot,
    save_candidate_crops,
    save_candidate_metadata,
    save_raw_screenshot,
)
from tjm_automation.automation.desktop import show_desktop
from tjm_automation.automation.input_controller import double_click
from tjm_automation.automation.notepad import (
    close_existing_notepads_without_saving,
    close_notepad,
    paste_content,
    save_as,
    wait_for_notepad,
)
from tjm_automation.config import AppConfig
from tjm_automation.data_sources import format_post, load_posts, post_filename
from tjm_automation.grounding import LocalGrounder
from tjm_automation.models import GroundingResult, Post, PreflightResult
from tjm_automation.screenshots import capture_screenshot
from tjm_automation.windows_utils import ensure_target_dir, run_preflight


class AutomationSafetyError(RuntimeError):
    """Raised when a safe precondition fails."""


def _save_detection_artifacts(
    artifacts: RunArtifacts,
    image,
    result: GroundingResult,
    attempt_name: str,
    config: AppConfig,
) -> None:
    save_raw_screenshot(image, artifacts, attempt_name)
    save_annotated_screenshot(image, result, artifacts, attempt_name)
    save_candidate_metadata(result, artifacts, attempt_name)
    save_candidate_crops(
        image,
        result.candidates,
        artifacts,
        attempt_name,
        limit=config.grounding.max_saved_crops,
    )


def ground_with_retries(
    instruction: str,
    config: AppConfig,
    artifacts: RunArtifacts,
    *,
    show_desktop_first: bool = True,
) -> GroundingResult:
    """Capture fresh screenshots and ground locally with retries."""
    logger = artifacts.logger
    grounder = LocalGrounder(config.grounding)
    final_result: GroundingResult | None = None
    desktop_shown = False
    for attempt in range(1, config.grounding.max_attempts + 1):
        if show_desktop_first and not desktop_shown:
            show_desktop_method = show_desktop()
            logger.log("show_desktop", attempt=attempt, method=show_desktop_method)
            desktop_shown = True
        elif show_desktop_first:
            logger.log("show_desktop_skipped", attempt=attempt, reason="avoid_win_d_toggle")

        screenshot = capture_screenshot()
        result = grounder.ground(instruction, screenshot.image)
        final_result = result
        attempt_name = f"attempt_{attempt}"
        _save_detection_artifacts(artifacts, screenshot.image, result, attempt_name, config)
        logger.log(
            "grounding_attempt",
            attempt=attempt,
            screenshot_method=screenshot.method,
            found=result.found,
            confidence=result.confidence,
            center=result.center,
            explanation=result.explanation,
        )
        if result.found:
            return result
        if attempt < config.grounding.max_attempts:
            time.sleep(config.grounding.retry_delay_seconds)
    assert final_result is not None
    return final_result


def detect_only(
    instruction: str,
    config: AppConfig,
    *,
    artifact_label: str = "detect_only",
) -> tuple[GroundingResult, RunArtifacts]:
    artifacts = RunArtifacts.create(config, artifact_label)
    result = ground_with_retries(instruction, config, artifacts, show_desktop_first=True)
    return result, artifacts


def collect_evidence(
    instruction: str,
    config: AppConfig,
) -> tuple[GroundingResult, RunArtifacts]:
    return detect_only(instruction, config, artifact_label="collect_evidence")


def require_preflight(config: AppConfig) -> PreflightResult:
    result = run_preflight(config)
    if not result.passed:
        failed = "; ".join(f"{check.name}: {check.message}" for check in result.checks if not check.passed)
        raise AutomationSafetyError(f"preflight failed: {failed}")
    return result


def _verify_saved_content(target_path: Path, expected: str) -> None:
    if not target_path.exists():
        raise AutomationSafetyError(f"expected saved file does not exist: {target_path}")
    actual = target_path.read_text(encoding="utf-8")
    if actual != expected:
        raise AutomationSafetyError(f"saved file content mismatch: {target_path}")


def run_full_automation(
    config: AppConfig,
    *,
    instruction: str = "Find the Notepad desktop shortcut icon.",
) -> RunArtifacts:
    """Run the full assignment workflow. This moves/clicks/types on the desktop."""
    require_preflight(config)
    posts, source = load_posts(config)
    target_dir = ensure_target_dir(config)
    artifacts = RunArtifacts.create(config, "run")
    artifacts.logger.log("posts_loaded", source=source, count=len(posts))

    for index, post in enumerate(posts, start=1):
        _run_one_post(post, index, instruction, config, artifacts, target_dir)
    return artifacts


def open_only(
    config: AppConfig,
    *,
    instruction: str = "Find the Notepad desktop shortcut icon.",
) -> tuple[GroundingResult, RunArtifacts]:
    """Close existing Notepad windows, visually launch Notepad, then stop."""
    artifacts = RunArtifacts.create(config, "open_only")
    closed_count = close_existing_notepads_without_saving(timeout_seconds=5)
    artifacts.logger.log("existing_notepad_closed", count=closed_count, policy="discard_unsaved")
    require_preflight(config)
    result = ground_with_retries(instruction, config, artifacts, show_desktop_first=True)
    if not result.found or result.center is None:
        raise AutomationSafetyError("Notepad icon was not found for open-only workflow")
    double_click(result.center)
    window = wait_for_notepad(timeout_seconds=10)
    artifacts.logger.log("notepad_opened", title=window.window_text())
    return result, artifacts


def _run_one_post(
    post: Post,
    index: int,
    instruction: str,
    config: AppConfig,
    artifacts: RunArtifacts,
    target_dir: Path,
) -> None:
    logger = artifacts.logger
    logger.log("post_start", post_id=post.id, index=index)
    result = ground_with_retries(instruction, config, artifacts, show_desktop_first=True)
    if not result.found or result.center is None:
        raise AutomationSafetyError(f"Notepad icon was not found for post {post.id}")

    double_click(result.center)
    window = wait_for_notepad(timeout_seconds=10)
    content = format_post(post)
    restored_text_clipboard = paste_content(content)
    if not restored_text_clipboard:
        logger.log("clipboard_warning", post_id=post.id, reason="prior_clipboard_was_not_text")
    target_path = target_dir / post_filename(post)
    save_as(target_path, timeout_seconds=10)
    close_notepad(window)
    _verify_saved_content(target_path, content)
    logger.log("post_complete", post_id=post.id, target_path=str(target_path))
