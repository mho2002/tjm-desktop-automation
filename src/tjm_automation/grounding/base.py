"""Grounder protocol."""

from __future__ import annotations

from typing import Protocol

from PIL import Image

from tjm_automation.models import GroundingResult


class Grounder(Protocol):
    def ground(self, instruction: str, screenshot: Image.Image) -> GroundingResult:
        """Return a visual grounding result for an instruction and screenshot."""
