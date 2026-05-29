"""Blog post loading, validation, and formatting."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import httpx
from pydantic import ValidationError

from tjm_automation.config import AppConfig
from tjm_automation.models import Post


class PostLoadError(RuntimeError):
    """Raised when posts cannot be loaded or validated."""


def validate_posts(raw_posts: Any) -> list[Post]:
    """Validate a JSON-like list of posts."""
    if not isinstance(raw_posts, list):
        raise PostLoadError("posts payload must be a list")
    try:
        return [Post.model_validate(item) for item in raw_posts]
    except ValidationError as exc:
        raise PostLoadError(f"invalid post payload: {exc}") from exc


def load_local_posts(path: Path) -> list[Post]:
    """Load posts from a local JSON fallback file."""
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise PostLoadError(f"could not read fallback posts file: {path}") from exc
    except json.JSONDecodeError as exc:
        raise PostLoadError(f"fallback posts file is not valid JSON: {path}") from exc
    return validate_posts(raw)


def fetch_posts_from_api(
    api_url: str,
    *,
    retries: int,
    timeout_seconds: float,
    client: httpx.Client | None = None,
    retry_delay_seconds: float = 0.2,
) -> list[Post]:
    """Fetch and validate posts from JSONPlaceholder with bounded retries."""
    owns_client = client is None
    http_client = client or httpx.Client(timeout=timeout_seconds)
    last_error: Exception | None = None
    try:
        for attempt in range(1, retries + 1):
            try:
                response = http_client.get(api_url, timeout=timeout_seconds)
                response.raise_for_status()
                return validate_posts(response.json())
            except (httpx.HTTPError, ValueError, PostLoadError) as exc:
                last_error = exc
                if attempt < retries:
                    time.sleep(retry_delay_seconds)
        raise PostLoadError(f"API fetch failed after {retries} attempts: {last_error}")
    finally:
        if owns_client:
            http_client.close()


def load_posts(
    config: AppConfig,
    *,
    client: httpx.Client | None = None,
    retry_delay_seconds: float = 0.2,
) -> tuple[list[Post], str]:
    """Load posts from the API, falling back to the bundled local JSON file."""
    try:
        posts = fetch_posts_from_api(
            config.api_url,
            retries=config.api_retries,
            timeout_seconds=config.api_timeout_seconds,
            client=client,
            retry_delay_seconds=retry_delay_seconds,
        )
        return first_ten_posts(posts), "api"
    except PostLoadError:
        return first_ten_posts(load_local_posts(config.fallback_posts_path)), "fallback"


def first_ten_posts(posts: list[Post]) -> list[Post]:
    """Return the first 10 posts."""
    return posts[:10]


def format_post(post: Post) -> str:
    """Format a post exactly as required by the assignment."""
    return f"Title: {post.title}\n\n{post.body}"


def post_filename(post: Post) -> str:
    """Return the required filename for a post."""
    return f"post_{post.id}.txt"
