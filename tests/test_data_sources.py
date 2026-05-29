from __future__ import annotations

import json

import httpx
import pytest

from tjm_automation.config import AppConfig
from tjm_automation.data_sources import (
    PostLoadError,
    first_ten_posts,
    format_post,
    load_local_posts,
    load_posts,
    post_filename,
)
from tjm_automation.models import Post


def _raw_posts(count: int = 12) -> list[dict[str, object]]:
    return [
        {"userId": 1, "id": index, "title": f"title {index}", "body": f"body {index}"}
        for index in range(1, count + 1)
    ]


def test_api_success_uses_first_ten() -> None:
    transport = httpx.MockTransport(
        lambda request: httpx.Response(200, json=_raw_posts(12))
    )
    client = httpx.Client(transport=transport)
    posts, source = load_posts(AppConfig(), client=client, retry_delay_seconds=0)
    assert source == "api"
    assert len(posts) == 10
    assert posts[0].id == 1
    assert posts[-1].id == 10


def test_api_failure_uses_local_fallback(tmp_path) -> None:
    fallback = tmp_path / "posts.json"
    fallback.write_text(json.dumps(_raw_posts(11)), encoding="utf-8")
    transport = httpx.MockTransport(lambda request: httpx.Response(500))
    client = httpx.Client(transport=transport)
    config = AppConfig(fallback_posts_path=fallback)
    posts, source = load_posts(config, client=client, retry_delay_seconds=0)
    assert source == "fallback"
    assert [post.id for post in posts] == list(range(1, 11))


def test_invalid_local_json_raises(tmp_path) -> None:
    fallback = tmp_path / "posts.json"
    fallback.write_text('{"not": "a list"}', encoding="utf-8")
    with pytest.raises(PostLoadError):
        load_local_posts(fallback)


def test_first_ten_selection() -> None:
    posts = [Post(id=index, title="title", body="body") for index in range(1, 13)]
    assert [post.id for post in first_ten_posts(posts)] == list(range(1, 11))


def test_formatting_and_filename() -> None:
    post = Post(id=7, title="Hello", body="Line 1\nLine 2")
    assert format_post(post) == "Title: Hello\n\nLine 1\nLine 2"
    assert post_filename(post) == "post_7.txt"
