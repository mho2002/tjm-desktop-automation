"""Local OpenCV/Pillow visual grounder."""

from __future__ import annotations

from PIL import Image

from tjm_automation.config import GroundingConfig
from tjm_automation.grounding.candidate_generation import generate_candidates
from tjm_automation.grounding.scoring import iou, nms
from tjm_automation.models import CandidateBox, GroundingResult


def _same_visual_target(a: CandidateBox, b: CandidateBox) -> bool:
    ax, ay = a.center
    bx, by = b.center
    center_distance = ((ax - bx) ** 2 + (ay - by) ** 2) ** 0.5
    return center_distance <= 70 or iou(a.box, b.box) >= 0.15


def _collapse_duplicate_targets(candidates: list[CandidateBox]) -> list[CandidateBox]:
    """Remove multiple template/contour hits that refer to the same visual icon."""
    collapsed: list[CandidateBox] = []
    for candidate in candidates:
        if all(not _same_visual_target(candidate, existing) for existing in collapsed):
            collapsed.append(candidate)
    return collapsed


class LocalGrounder:
    """Zero-budget local visual grounder."""

    def __init__(self, config: GroundingConfig | None = None) -> None:
        self.config = config or GroundingConfig()

    def ground(self, instruction: str, screenshot: Image.Image) -> GroundingResult:
        candidates = _collapse_duplicate_targets(
            nms(generate_candidates(screenshot, instruction=instruction))
        )
        if not candidates:
            return GroundingResult(
                found=False,
                confidence=0.0,
                method="opencv_pillow_local",
                explanation="No local icon-like candidates were found.",
                candidates=[],
            )
        top = candidates[0]
        second_confidence = candidates[1].confidence if len(candidates) > 1 else 0.0
        margin = top.confidence - second_confidence
        if top.confidence < self.config.confidence_threshold:
            return GroundingResult(
                found=False,
                confidence=top.confidence,
                method="opencv_pillow_local",
                explanation=(
                    f"Top candidate confidence {top.confidence:.2f} is below "
                    f"{self.config.confidence_threshold:.2f}."
                ),
                candidates=candidates,
            )
        if len(candidates) > 1 and margin < self.config.ambiguity_margin:
            return GroundingResult(
                found=False,
                confidence=top.confidence,
                method="opencv_pillow_local",
                explanation=(
                    f"Top candidate is ambiguous: margin {margin:.2f} is below "
                    f"{self.config.ambiguity_margin:.2f}."
                ),
                candidates=candidates,
            )
        return GroundingResult(
            found=True,
            box=top.box,
            center=top.center,
            confidence=top.confidence,
            method="opencv_pillow_local",
            explanation="Selected highest-confidence local candidate.",
            candidates=candidates,
        )
