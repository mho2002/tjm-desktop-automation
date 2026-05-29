# Approved Decisions

This file captures the approved decisions for the zero-budget TJM Desktop Automation project.

## Budget and Network

- No OpenAI API.
- No paid API.
- No hosted/cloud model inference.
- No API keys.
- JSONPlaceholder is the only runtime internet call because the assignment requires it.
- If JSONPlaceholder fails after 3 retries, use the bundled local JSON fallback.

## Visual Grounding

- All visual grounding must run locally.
- OpenCV/Pillow is the guaranteed default grounding path.
- The ScreenSeekeR idea is used conceptually only: broad search, candidate regions, crop/narrow, local scoring, NMS, local verification, and evidence output.
- Paper context only: the paper uses GPT-4o/planner behavior, but this project does not use GPT, OpenAI, paid API, cloud inference, hosted inference, or API keys.
- Do not claim exact paper implementation.
- OmniParser is optional only. It must not be installed by default, must not be primary by default, and must not be required for the app to work.
- Any optional local model must be free to use locally and the app must still work without it.
- No OCR.
- No hardcoded coordinates.

## Desktop Automation

- Windows 10/11 at 1920x1080.
- Primary monitor only.
- Set DPI awareness before screenshots/clicks.
- Require a Notepad desktop shortcut before running.
- Use `Win+D` before each fresh desktop screenshot.
- `Win+D` must not replace grounding.
- Fresh screenshot before each Notepad launch.
- Visually ground the Notepad icon every time.
- No direct notepad.exe launch as the main workflow.
- No direct writing of final text files as the main workflow.
- Use PyAutoGUI for mouse/keyboard actions with fail-safe enabled.
- Use pywinauto for Notepad validation and Save As automation.
- Use pyperclip for paste with text clipboard restoration and warning for non-text clipboard.
- Use `mss` for screenshots with PyAutoGUI screenshot fallback.

## Data and Files

- Fetch JSONPlaceholder first.
- Retry JSONPlaceholder 3 times.
- Use bundled local JSON fallback if API fails.
- Use only the first 10 posts.
- Format content exactly:

```text
Title: {title}

{body}
```

- Save as `Desktop/tjm-project/post_{id}.txt`.
- Create `Desktop/tjm-project` if missing.
- Overwrite existing post files.
- Copy the local JSON fallback into `assets/`.
- Include plan and assignment docs in repo.
- Exclude the large reference PDF unless explicitly approved.
- No license file unless explicitly approved.

## Tooling

- Use `uv`, Typer, httpx, Pydantic, pytest, and ruff.
- Save raw screenshots, annotated screenshots, candidate metadata JSON, top candidate crops, JSONL logs, and console logs.
- Candidate crops are saved locally for debugging/evidence only.
- `collect-evidence` captures the current icon position only; the user manually moves the icon.
- Deliver at least 3 annotated screenshots: top-left, bottom-right, center.
- Initialize Git and make one final commit after verification.
