"""Local candidate scoring and non-maximum suppression."""

from __future__ import annotations

from math import exp

from tjm_automation.models import CandidateBox


def area(box: tuple[int, int, int, int]) -> int:
    x1, y1, x2, y2 = box
    return max(0, x2 - x1) * max(0, y2 - y1)


def iou(a: tuple[int, int, int, int], b: tuple[int, int, int, int]) -> float:
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    intersection = area((ix1, iy1, ix2, iy2))
    union = area(a) + area(b) - intersection
    if union <= 0:
        return 0.0
    return intersection / union


def nms(candidates: list[CandidateBox], *, threshold: float = 0.35) -> list[CandidateBox]:
    """Keep the highest-confidence non-overlapping candidates."""
    kept: list[CandidateBox] = []
    for candidate in sorted(candidates, key=lambda item: item.confidence, reverse=True):
        if all(iou(candidate.box, existing.box) <= threshold for existing in kept):
            kept.append(candidate)
    return kept


def size_score(width: int, height: int) -> float:
    """Score likely desktop icon/label candidate dimensions."""
    target_w, target_h = 64.0, 74.0
    dw = (width - target_w) / target_w
    dh = (height - target_h) / target_h
    return max(0.0, min(1.0, exp(-2.4 * (dw * dw + dh * dh))))


def edge_density_score(edge_pixels: int, total_pixels: int) -> float:
    if total_pixels <= 0:
        return 0.0
    density = edge_pixels / total_pixels
    if density <= 0.01:
        return 0.0
    if density >= 0.35:
        return 0.5
    return min(1.0, density / 0.12)
