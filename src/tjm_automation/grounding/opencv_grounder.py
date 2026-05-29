"""Local OpenCV/Pillow visual grounder."""

from __future__ import annotations

from PIL import Image

from tjm_automation.config import GroundingConfig
from tjm_automation.grounding.candidate_generation import generate_candidates
from tjm_automation.grounding.scoring import nms
from tjm_automation.models import GroundingResult


class LocalGrounder:
    """Zero-budget local visual grounder."""

    def __init__(self, config: GroundingConfig | None = None) -> None:
        self.config = config or GroundingConfig()

    def ground(self, instruction: str, screenshot: Image.Image) -> GroundingResult:
        candidates = nms(generate_candidates(screenshot, instruction=instruction))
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
