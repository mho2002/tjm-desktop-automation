from __future__ import annotations

from PIL import Image

from tjm_automation.artifacts import (
    RunArtifacts,
    save_annotated_screenshot,
    save_candidate_crops,
    save_candidate_metadata,
    save_raw_screenshot,
)
from tjm_automation.config import AppConfig
from tjm_automation.models import CandidateBox, GroundingResult


def test_artifact_writers(tmp_path) -> None:
    config = AppConfig(artifacts_dir=tmp_path)
    artifacts = RunArtifacts.create(config, "test")
    image = Image.new("RGB", (64, 64), "white")
    candidate = CandidateBox(
        id="c1",
        box=(5, 5, 30, 30),
        center=(17, 17),
        confidence=0.8,
        method="test",
        explanation="test",
    )
    result = GroundingResult(
        found=True,
        box=candidate.box,
        center=candidate.center,
        confidence=0.8,
        method="test",
        explanation="ok",
        candidates=[candidate],
    )
    assert save_raw_screenshot(image, artifacts, "raw").exists()
    assert save_annotated_screenshot(image, result, artifacts, "ann").exists()
    assert save_candidate_metadata(result, artifacts, "meta").exists()
    assert save_candidate_crops(image, [candidate], artifacts, "crop", limit=1)[0].exists()
