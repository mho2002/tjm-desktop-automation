from __future__ import annotations

from PIL import Image

from tjm_automation.config import GroundingConfig
from tjm_automation.grounding.opencv_grounder import LocalGrounder
from tjm_automation.grounding.scoring import iou, nms
from tjm_automation.models import CandidateBox, GroundingResult


def candidate(id_: str, box: tuple[int, int, int, int], confidence: float) -> CandidateBox:
    x1, y1, x2, y2 = box
    return CandidateBox(
        id=id_,
        box=box,
        center=((x1 + x2) // 2, (y1 + y2) // 2),
        confidence=confidence,
        method="test",
        explanation="test candidate",
    )


def test_iou_and_nms() -> None:
    a = candidate("a", (0, 0, 20, 20), 0.9)
    b = candidate("b", (2, 2, 22, 22), 0.8)
    c = candidate("c", (100, 100, 120, 120), 0.7)
    assert iou(a.box, b.box) > 0.5
    assert [item.id for item in nms([b, c, a], threshold=0.35)] == ["a", "c"]


def test_grounding_result_serialization() -> None:
    result = GroundingResult(
        found=True,
        box=(1, 2, 3, 4),
        center=(2, 3),
        confidence=0.9,
        method="test",
        explanation="ok",
        candidates=[candidate("a", (1, 2, 3, 4), 0.9)],
    )
    data = result.to_jsonable()
    assert data["found"] is True
    assert data["candidates"][0]["id"] == "a"


def test_local_grounder_threshold(monkeypatch) -> None:
    monkeypatch.setattr(
        "tjm_automation.grounding.opencv_grounder.generate_candidates",
        lambda image, instruction: [candidate("low", (1, 1, 50, 50), 0.4)],
    )
    result = LocalGrounder(GroundingConfig(confidence_threshold=0.7)).ground(
        "Find the Notepad desktop shortcut icon.",
        Image.new("RGB", (100, 100), "white"),
    )
    assert result.found is False
    assert "below" in result.explanation


def test_local_grounder_ambiguity(monkeypatch) -> None:
    monkeypatch.setattr(
        "tjm_automation.grounding.opencv_grounder.generate_candidates",
        lambda image, instruction: [
            candidate("a", (1, 1, 30, 30), 0.8),
            candidate("b", (50, 50, 80, 80), 0.72),
        ],
    )
    result = LocalGrounder(GroundingConfig(ambiguity_margin=0.15)).ground(
        "Find the Notepad desktop shortcut icon.",
        Image.new("RGB", (100, 100), "white"),
    )
    assert result.found is False
    assert "ambiguous" in result.explanation


def test_local_grounder_collapses_duplicate_hits(monkeypatch) -> None:
    monkeypatch.setattr(
        "tjm_automation.grounding.opencv_grounder.generate_candidates",
        lambda image, instruction: [
            candidate("a", (10, 10, 80, 80), 0.9),
            candidate("duplicate", (20, 20, 90, 90), 0.88),
            candidate("far", (180, 180, 240, 240), 0.65),
        ],
    )
    result = LocalGrounder(GroundingConfig(ambiguity_margin=0.15)).ground(
        "Find the Notepad desktop shortcut icon.",
        Image.new("RGB", (300, 300), "white"),
    )
    assert result.found is True
    assert result.center == (45, 45)


def test_local_grounder_success(monkeypatch) -> None:
    monkeypatch.setattr(
        "tjm_automation.grounding.opencv_grounder.generate_candidates",
        lambda image, instruction: [
            candidate("a", (1, 1, 30, 30), 0.9),
            candidate("b", (50, 50, 80, 80), 0.6),
        ],
    )
    result = LocalGrounder().ground(
        "Find the Notepad desktop shortcut icon.",
        Image.new("RGB", (100, 100), "white"),
    )
    assert result.found is True
    assert result.center == (15, 15)
