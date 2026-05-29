# TJM Assignment Implementation Plan for Codex

## Summary

Build a Python desktop automation app for Windows 10/11 at 1920x1080 resolution. For each of the first 10 JSONPlaceholder posts, the app must show the desktop, capture a fresh screenshot, visually locate the Notepad desktop shortcut, double-click the detected center point, validate that Notepad launched, paste/type the post content, save through the Notepad UI, close Notepad, and repeat.

This is a zero-budget, local-first implementation plan.

- No OpenAI API.
- No paid API.
- No hosted/cloud model inference.
- No API keys.
- JSONPlaceholder is the only runtime internet call because the assignment requires it.
- If JSONPlaceholder fails after 3 retries, use the bundled local JSON fallback.
- All visual grounding must run locally.
- OpenCV/Pillow is the guaranteed default grounding path.
- OmniParser is optional only. It must not be installed by default, must not be primary by default, and must not be required for the app to work.
- Any optional local model must be free to use locally and the app must still work without it.
- No OCR.
- No hardcoded coordinates.
- No direct notepad.exe launch as the main workflow.
- No direct writing of final files as the main workflow.

## Paper Context

The ScreenSeekeR paper is used conceptually only. Paper context only: the paper uses GPT-4o/planner behavior, but this project does not use GPT, OpenAI, paid API, cloud inference, hosted inference, or API keys. Do not claim this is the exact paper implementation.

The approved local adaptation keeps only the general search pattern: broad screenshot search, local candidate regions, crop/narrow search, local scoring, non-maximum suppression, local verification, and evidence output.

---

## Source-Derived Requirements

From `assigment.md`:

- Build a Python application.
- Target Windows 10/11 at 1920x1080 resolution.
- Use the primary monitor only.
- Set DPI awareness before screenshots or click coordinate use.
- Require a Notepad desktop shortcut before running.
- Launch Notepad via the desktop shortcut, not by directly running `notepad.exe`.
- Use `Win+D` before each fresh desktop screenshot.
- `Win+D` must not replace grounding; after `Win+D`, still capture a screenshot and visually locate the Notepad icon.
- Capture a fresh screenshot before each Notepad launch.
- Visually ground the Notepad icon every time.
- Return center coordinates `(x, y)` for clicking.
- Fetch posts from `https://jsonplaceholder.typicode.com/posts`.
- Retry JSONPlaceholder 3 times.
- Use bundled local JSON fallback if the API fails after retries.
- Use only the first 10 posts.
- Format content exactly:

```text
Title: {title}

{body}
```

- Save as `Desktop/tjm-project/post_{id}.txt`.
- Create `Desktop/tjm-project` if missing.
- Overwrite existing post files.
- Use PyAutoGUI for mouse/keyboard actions with fail-safe enabled.
- Use pywinauto for Notepad validation and Save As automation.
- Use pyperclip for paste with text clipboard restoration and warning for non-text clipboard.
- Use `mss` for screenshots with PyAutoGUI screenshot fallback.
- Use `uv`, Typer, httpx, Pydantic, pytest, and ruff.
- Save raw screenshots, annotated screenshots, candidate metadata JSON, top candidate crops, JSONL logs, and console logs.
- `collect-evidence` captures the current icon position only; the user manually moves the icon.
- Deliver at least 3 annotated screenshots: top-left, bottom-right, center.
- Initialize Git and make one final commit after verification.
- Include no license file unless explicitly approved.
- Copy the local JSON fallback into `assets/`.
- Include plan and assignment docs in repo.
- Exclude the large reference PDF unless explicitly approved.

---

## Grounding Architecture

The detector must expose a general interface:

```text
ground(instruction: str, screenshot: Image) -> GroundingResult
```

For this assignment, the instruction is:

```text
Find the Notepad desktop shortcut icon.
```

The approved default path is local OpenCV/Pillow candidate generation and local-only verifier/scorer logic. OmniParser is optional experimental extra only.

### Result Shape

```text
GroundingResult:
  found: bool
  box: [x1, y1, x2, y2] or None
  center: [x, y] or None
  confidence: float
  method: str
  explanation: str
  candidates: list[CandidateBox]
```

### Default Local Pipeline

1. Set DPI awareness.
2. Use `Win+D` carefully to show the desktop.
3. Capture a fresh screenshot with `mss`, falling back to PyAutoGUI screenshot if needed.
4. Generate local candidate regions with OpenCV/Pillow image processing:
   - icon-sized contour/blob candidates,
   - edge/shape/color contrast features,
   - approximate icon-and-label grouping without OCR,
   - screen-boundary and desktop-region filtering,
   - optional weak diagnostic template-like signals, never the primary strategy.
5. Score candidates locally using visual features and consistency checks.
6. Crop/narrow promising regions.
7. Apply non-maximum suppression.
8. Verify locally using thresholds and ambiguity rules.
9. Return the winning center coordinate only if confidence is sufficient.
10. Save raw screenshot, annotated screenshot, candidate metadata JSON, and top candidate crop images locally for debugging/evidence only.

### Optional Local Model Rule

OmniParser may be explored later only as an optional local model path:

- not installed by default,
- not primary by default,
- not required for success,
- free to use locally,
- no required account or credential,
- app still works without it through OpenCV/Pillow.

If any of those conditions is uncertain, keep OmniParser out of the normal install and document it as a risk.

---

## Runtime Dependencies

Use only free/open-source tooling and libraries that do not require accounts or credentials:

- `uv`
- Typer
- httpx
- Pydantic
- pytest
- ruff
- `mss`
- PyAutoGUI
- pywinauto
- pyperclip
- OpenCV
- Pillow

Do not add normal dependencies for OCR, OmniParser, remote AI services, or external screenshot/crop analysis.

For Milestone 1, include only the dependencies needed for the placeholder CLI and local quality checks.

---

## Fallbacks

- Screenshot capture: primary `mss`, fallback PyAutoGUI screenshot.
- Blog data: JSONPlaceholder first, 3 retries, then bundled local JSON fallback.
- Grounding: OpenCV/Pillow local path is normal operation. Optional local models are not required and are not a fallback from any remote service.
- Candidate crops: save locally for debugging/evidence only.
- Files: create `Desktop/tjm-project` if missing and overwrite `post_{id}.txt`.
- Clipboard: restore prior text clipboard content when possible and warn for non-text clipboard state.

---

## Privacy and Logging

All artifacts remain local:

- raw screenshots,
- annotated screenshots,
- candidate metadata JSON,
- top candidate crop images,
- JSONL logs,
- console logs.

Logs should include timestamps, screen size, DPI status, screenshot method, candidate boxes, local confidence scores, NMS decisions, selected center coordinate, retries, API fallback use, Notepad validation result, save verification result, and failure reasons.

---

## Implementation Phases

### Milestone 1: Scaffold Only

- Create the `uv` Python project structure inside `D:\tjm laps\project files`.
- Create `src/tjm_automation/`.
- Create CLI entrypoint `tjm-automation`.
- Add placeholder commands:
  - `run`
  - `detect-only`
  - `collect-evidence`
- Add `pyproject.toml` with only free/open-source dependencies needed for Milestone 1.
- Add or update `APPROVED_DECISIONS.md`.
- Add or update `IMPLEMENTATION_RISKS.md`.
- Copy assignment and plan docs into `docs/`.
- Copy the local JSON fallback into `assets/`.
- Do not copy the large reference PDF.
- Do not implement grounding.
- Do not implement Notepad automation.
- Do not add OpenAI, remote AI service, OCR, or OmniParser as a normal dependency.

### Later Milestones

Later milestones require user approval before starting:

- data source implementation,
- screenshot/artifact implementation,
- local grounding implementation,
- Notepad automation,
- tests beyond the scaffold smoke tests,
- evidence generation workflow.

---

## Test Plan

Use pytest and ruff.

Planned tests for later milestones:

- exact post formatting,
- local JSON fallback loading,
- JSONPlaceholder retry/fallback behavior with mocked failures,
- first-10 selection,
- file naming and overwrite policy,
- coordinate mapping from crop to full screenshot,
- local candidate scoring,
- non-maximum suppression,
- ambiguity handling,
- config validation,
- artifact path generation,
- JSONL log record shape,
- mocked screenshot fallback,
- mocked Notepad launch validation,
- mocked Save As automation,
- clipboard restoration behavior.

Manual validation later must include moving the Notepad icon to top-left, bottom-right, and center, then saving annotated screenshots for each position before running the full automation.

---

## Assumptions

- The Notepad desktop shortcut exists before running.
- The primary monitor is 1920x1080.
- The operating system is Windows 10/11.
- The local JSON fallback is copied into `assets/`.
- The user manually moves the icon for evidence screenshots.
- The large reference PDF stays outside the repo.
- No license file is added unless explicitly approved.

---

## Risks

- Local-only grounding may be less flexible than non-local MLLM verification approaches.
- OpenCV/Pillow-only matching may struggle with unusual icon sizes, busy backgrounds, partially hidden icons, or similar icons such as Notepad++.
- Optional local models like OmniParser may have installation, hardware, model-download, or license risks.
- No OCR means the system cannot rely on reading the "Notepad" label.
- `Win+D` may behave like a toggle, so the app must avoid blindly pressing it repeatedly without checking the screen state.
- DPI/scaling problems can break click accuracy if DPI awareness is not set correctly.
- Clipboard restoration may not fully preserve non-text clipboard content.
- Similar desktop icons can cause ambiguous candidates; the app should fail with evidence rather than click when confidence is insufficient.

---

## Acceptance Criteria

The finished implementation is acceptable only if:

- It runs on Windows 10/11 at 1920x1080 on the primary monitor.
- It uses `uv`.
- It visually detects the Notepad desktop shortcut from a screenshot.
- It clicks the detected center, not a hardcoded coordinate.
- It takes a fresh screenshot before each post.
- It writes/saves exactly the first 10 posts.
- It saves files in `Desktop/tjm-project` as `post_{id}.txt`.
- It validates that Notepad launched before entering content.
- It closes Notepad after each post.
- It handles icon-not-found with 3 retries and 1-second delays.
- It uses bundled local JSON fallback if JSONPlaceholder fails after retries.
- It overwrites existing target post files.
- It produces at least 3 annotated detection screenshots: top-left, bottom-right, and center.
- It has clear local logs explaining candidates, confidence, retries, and failures.
- It has a README explaining setup, run commands, local architecture, zero-budget design, limitations, and interview discussion points.
