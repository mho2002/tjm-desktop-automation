"""Run artifact management for screenshots, candidates, crops, and logs."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from tjm_automation.config import AppConfig
from tjm_automation.logging_setup import JsonlLogger
from tjm_automation.models import CandidateBox, GroundingResult


@dataclass(frozen=True)
class RunArtifacts:
    """Directory layout for one run or detection attempt group."""

    root: Path
    screenshots_dir: Path
    annotated_dir: Path
    candidates_dir: Path
    crops_dir: Path
    logs_path: Path

    @classmethod
    def create(cls, config: AppConfig, label: str) -> "RunArtifacts":
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_label = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in label)
        root = config.artifacts_dir / "runs" / f"{timestamp}_{safe_label}"
        screenshots_dir = root / "screenshots"
        annotated_dir = root / "annotated"
        candidates_dir = root / "candidates"
        crops_dir = root / "crops"
        for directory in (screenshots_dir, annotated_dir, candidates_dir, crops_dir):
            directory.mkdir(parents=True, exist_ok=True)
        return cls(
            root=root,
            screenshots_dir=screenshots_dir,
            annotated_dir=annotated_dir,
            candidates_dir=candidates_dir,
            crops_dir=crops_dir,
            logs_path=root / "logs.jsonl",
        )

    @property
    def logger(self) -> JsonlLogger:
        return JsonlLogger(self.logs_path)


def save_raw_screenshot(image: Image.Image, artifacts: RunArtifacts, name: str) -> Path:
    path = artifacts.screenshots_dir / f"{name}.png"
    image.save(path)
    return path


def save_candidate_metadata(
    result: GroundingResult,
    artifacts: RunArtifacts,
    name: str,
) -> Path:
    path = artifacts.candidates_dir / f"{name}.json"
    path.write_text(
        json.dumps(result.to_jsonable(), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return path


def save_candidate_crops(
    image: Image.Image,
    candidates: list[CandidateBox],
    artifacts: RunArtifacts,
    name: str,
    *,
    limit: int,
) -> list[Path]:
    paths: list[Path] = []
    for candidate in candidates[:limit]:
        crop = image.crop(candidate.box)
        path = artifacts.crops_dir / f"{name}_{candidate.id}.png"
        crop.save(path)
        paths.append(path)
    return paths


def save_annotated_screenshot(
    image: Image.Image,
    result: GroundingResult,
    artifacts: RunArtifacts,
    name: str,
) -> Path:
    annotated = image.convert("RGB").copy()
    draw = ImageDraw.Draw(annotated)
    font = ImageFont.load_default()
    for index, candidate in enumerate(result.candidates[:20], start=1):
        color = "lime" if result.found and candidate.box == result.box else "orange"
        draw.rectangle(candidate.box, outline=color, width=3)
        label = f"{index}:{candidate.confidence:.2f}"
        draw.text((candidate.box[0], max(0, candidate.box[1] - 12)), label, fill=color, font=font)
    if result.center:
        x, y = result.center
        draw.line((x - 8, y, x + 8, y), fill="red", width=2)
        draw.line((x, y - 8, x, y + 8), fill="red", width=2)
    summary = f"{result.method} found={result.found} conf={result.confidence:.2f}"
    draw.rectangle((0, 0, min(annotated.width, 520), 22), fill="black")
    draw.text((6, 5), summary, fill="white", font=font)
    path = artifacts.annotated_dir / f"{name}.png"
    annotated.save(path)
    return path
