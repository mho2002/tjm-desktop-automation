"""Project path helpers."""

from pathlib import Path


PACKAGE_ROOT = Path(__file__).resolve().parent
REPO_ROOT = PACKAGE_ROOT.parents[1]
ASSETS_DIR = REPO_ROOT / "assets"
DEFAULT_POSTS_FALLBACK = ASSETS_DIR / "posts_fallback.json"
DEFAULT_ARTIFACTS_DIR = REPO_ROOT / "artifacts"
