"""Application configuration."""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, Field

from tjm_automation.paths import DEFAULT_ARTIFACTS_DIR, DEFAULT_POSTS_FALLBACK


class GroundingConfig(BaseModel):
    """Thresholds for local visual grounding."""

    confidence_threshold: float = Field(default=0.70, ge=0.0, le=1.0)
    ambiguity_margin: float = Field(default=0.15, ge=0.0, le=1.0)
    strict_local_threshold: float = Field(default=0.85, ge=0.0, le=1.0)
    max_attempts: int = Field(default=3, ge=1)
    retry_delay_seconds: float = Field(default=1.0, ge=0.0)
    max_saved_crops: int = Field(default=8, ge=0)


class AppConfig(BaseModel):
    """Top-level settings used by the CLI and orchestration layer."""

    api_url: str = "https://jsonplaceholder.typicode.com/posts"
    api_retries: int = Field(default=3, ge=1)
    api_timeout_seconds: float = Field(default=10.0, gt=0.0)
    fallback_posts_path: Path = DEFAULT_POSTS_FALLBACK
    artifacts_dir: Path = DEFAULT_ARTIFACTS_DIR
    output_folder_name: str = "tjm-project"
    required_width: int = 1920
    required_height: int = 1080
    grounding: GroundingConfig = Field(default_factory=GroundingConfig)
