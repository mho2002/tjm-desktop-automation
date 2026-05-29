# TJM Submission Checklist

## Repository

- Source code uses a clear `src/tjm_automation/` layout.
- Tests are under `tests/`.
- Documentation is included in `README.md`, `MANUAL_VALIDATION.md`, `APPROVED_DECISIONS.md`, and `IMPLEMENTATION_RISKS.md`.
- Assignment and implementation plan docs are included under `docs/`.
- Local fallback posts JSON is included at `assets/posts_fallback.json`.
- No license file is included.
- The large reference PDF is not included.

## uv Configuration

- `pyproject.toml` is present.
- `uv.lock` is present.
- CLI entrypoint is `tjm-automation`.

## Annotated Screenshot Evidence

The required annotated screenshots are included here:

- `submission/annotated_screenshots/notepad_top_left_annotated.png`
  - Source run: `artifacts/runs/20260529_202532_collect_evidence`
  - Detected center: `(204, 84)`
  - Confidence: `0.9486`

- `submission/annotated_screenshots/notepad_center_annotated.png`
  - Source run: `artifacts/runs/20260529_205021_collect_evidence`
  - Detected center: `(643, 477)`
  - Confidence: `0.9700`

- `submission/annotated_screenshots/notepad_bottom_right_annotated.png`
  - Source run: `artifacts/runs/20260529_211234_run`
  - Detected center: `(1185, 883)`
  - Confidence: `0.9700`

## Zero-Budget Compliance

- No OpenAI API.
- No paid API.
- No hosted/cloud model inference.
- No API keys.
- No OCR.
- No Tesseract or EasyOCR.
- No OmniParser default dependency.
- All visual grounding runs locally.

## Validation Commands

Run before submission:

```powershell
uv sync
uv run pytest
uv run ruff check .
uv run tjm-automation preflight
```

## GitHub Upload

This folder is ready to push to GitHub from the project root. No remote is configured
in this local repository yet.
