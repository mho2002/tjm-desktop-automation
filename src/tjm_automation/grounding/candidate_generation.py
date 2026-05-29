"""OpenCV/Pillow local candidate generation."""

from __future__ import annotations

import itertools

import cv2
import numpy as np
from PIL import Image

from tjm_automation.grounding.icon_templates import extract_notepad_templates
from tjm_automation.grounding.scoring import edge_density_score, size_score
from tjm_automation.models import CandidateBox


def _pil_to_bgr(image: Image.Image) -> np.ndarray:
    rgb = np.array(image.convert("RGB"))
    return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)


def _clip_box(
    box: tuple[int, int, int, int],
    width: int,
    height: int,
) -> tuple[int, int, int, int] | None:
    x1, y1, x2, y2 = box
    x1, y1 = max(0, x1), max(0, y1)
    x2, y2 = min(width, x2), min(height, y2)
    if x2 <= x1 or y2 <= y1:
        return None
    return x1, y1, x2, y2


def contour_candidates(image: Image.Image) -> list[CandidateBox]:
    """Generate icon-like regions from contours and connected edges."""
    bgr = _pil_to_bgr(image)
    height, width = bgr.shape[:2]
    usable_height = int(height * 0.92)
    gray = cv2.cvtColor(bgr[:usable_height, :, :], cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (3, 3), 0)
    edges = cv2.Canny(blurred, 40, 120)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
    closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel, iterations=2)
    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    candidates: list[CandidateBox] = []
    counter = itertools.count(1)
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        if w < 18 or h < 18 or w > 180 or h > 160:
            continue
        pad_x = max(8, int(w * 0.25))
        pad_y = max(8, int(h * 0.35))
        box = _clip_box((x - pad_x, y - pad_y, x + w + pad_x, y + h + pad_y), width, height)
        if box is None:
            continue
        x1, y1, x2, y2 = box
        crop_edges = edges[max(0, y1):min(usable_height, y2), x1:x2]
        edge_score = edge_density_score(int(np.count_nonzero(crop_edges)), max(1, crop_edges.size))
        shape_score = size_score(x2 - x1, y2 - y1)
        confidence = min(0.82, 0.18 + 0.42 * edge_score + 0.32 * shape_score)
        center = ((x1 + x2) // 2, (y1 + y2) // 2)
        candidates.append(
            CandidateBox(
                id=f"contour_{next(counter)}",
                box=box,
                center=center,
                confidence=confidence,
                method="opencv_contour",
                explanation="Local contour/edge candidate with icon-like dimensions.",
            )
        )
    return candidates


def _template_edges(template: Image.Image, size: tuple[int, int]) -> np.ndarray:
    resized = template.convert("RGBA").resize(size, Image.Resampling.LANCZOS)
    background = Image.new("RGBA", size, (255, 255, 255, 255))
    composited = Image.alpha_composite(background, resized).convert("L")
    gray = np.array(composited)
    return cv2.Canny(gray, 40, 120)


def template_candidates(image: Image.Image, *, instruction: str) -> list[CandidateBox]:
    """Generate candidates by matching locally extracted Notepad icon templates."""
    if "notepad" not in instruction.casefold():
        return []
    templates = extract_notepad_templates()
    if not templates:
        return []
    bgr = _pil_to_bgr(image)
    height, width = bgr.shape[:2]
    usable_height = int(height * 0.92)
    screen = bgr[:usable_height, :, :]
    raw_hits: list[tuple[float, int, int, tuple[int, int], int]] = []
    for template_index, template in enumerate(templates[:6]):
        for size in ((32, 32), (48, 48), (64, 64), (80, 80), (96, 96), (112, 112)):
            if size[0] >= width or size[1] >= usable_height:
                continue
            rgba = template.convert("RGBA").resize(size, Image.Resampling.LANCZOS)
            rgba_array = np.array(rgba)
            templ = cv2.cvtColor(rgba_array[:, :, :3], cv2.COLOR_RGB2BGR)
            alpha = rgba_array[:, :, 3]
            mask = np.where(alpha > 16, 255, 0).astype(np.uint8)
            if np.count_nonzero(mask) < 20:
                continue
            result = cv2.matchTemplate(screen, templ, cv2.TM_SQDIFF_NORMED, mask=mask)
            if result.size == 0:
                continue
            result = np.nan_to_num(result, nan=1.0, posinf=1.0, neginf=1.0)
            min_value, _max_value, min_location, _max_location = cv2.minMaxLoc(result)
            similarity = 1.0 - float(min_value)
            raw_hits.append(
                (similarity, int(min_location[0]), int(min_location[1]), size, template_index)
            )
    if not raw_hits:
        return []

    raw_hits.sort(reverse=True, key=lambda item: item[0])
    best_score = raw_hits[0][0]
    if best_score < 0.58:
        return []

    candidates: list[CandidateBox] = []
    counter = itertools.count(1)
    for score, x, y, size, template_index in raw_hits:
        # Keep only the strongest local peaks. This avoids turning many generic
        # document-looking icons into artificial ambiguity while still surfacing
        # near-tie duplicate Notepad matches.
        if score < best_score - 0.035:
            continue
        pad_x = max(16, size[0] // 5)
        pad_y_top = max(8, size[1] // 10)
        pad_y_bottom = max(34, size[1] // 3)
        box = _clip_box(
            (x - pad_x, y - pad_y_top, x + size[0] + pad_x, y + size[1] + pad_y_bottom),
            width,
            height,
        )
        if box is None:
            continue
        x1, y1, x2, y2 = box
        confidence = max(0.0, min(0.97, 0.15 + score))
        candidates.append(
            CandidateBox(
                id=f"template_{next(counter)}",
                box=box,
                center=((x1 + x2) // 2, (y1 + y2) // 2),
                confidence=confidence,
                method="local_resource_template",
                explanation=(
                    "Matched a locally extracted Notepad icon resource "
                    f"(template {template_index}, score {score:.2f})."
                ),
            )
        )
    return candidates


def generate_candidates(image: Image.Image, *, instruction: str) -> list[CandidateBox]:
    """Generate local candidates from a screenshot only."""
    candidates = template_candidates(image, instruction=instruction)
    candidates.extend(contour_candidates(image))
    return sorted(candidates, key=lambda item: item.confidence, reverse=True)
