"""Shared data models."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Post(BaseModel):
    """JSONPlaceholder post used by the assignment."""

    id: int
    title: str
    body: str

    @field_validator("title", "body")
    @classmethod
    def non_empty_text(cls, value: str) -> str:
        if not isinstance(value, str) or not value.strip():
            raise ValueError("must be non-empty text")
        return value


class CandidateBox(BaseModel):
    """A candidate visual target found in a screenshot."""

    id: str
    box: tuple[int, int, int, int]
    center: tuple[int, int]
    confidence: float = Field(ge=0.0, le=1.0)
    method: str
    explanation: str

    model_config = ConfigDict(frozen=True)

    @field_validator("box")
    @classmethod
    def valid_box(cls, value: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
        x1, y1, x2, y2 = value
        if x2 <= x1 or y2 <= y1:
            raise ValueError("box must have positive width and height")
        return value


class GroundingResult(BaseModel):
    """Result returned by every grounder."""

    found: bool
    box: tuple[int, int, int, int] | None = None
    center: tuple[int, int] | None = None
    confidence: float = Field(ge=0.0, le=1.0)
    method: str
    explanation: str
    candidates: list[CandidateBox] = Field(default_factory=list)

    def to_jsonable(self) -> dict[str, Any]:
        """Return a stable JSON-friendly representation."""
        return self.model_dump(mode="json")


class PreflightCheck(BaseModel):
    """One preflight check result."""

    name: str
    passed: bool
    message: str


class PreflightResult(BaseModel):
    """Preflight summary."""

    checks: list[PreflightCheck]

    @property
    def passed(self) -> bool:
        return all(check.passed for check in self.checks)
