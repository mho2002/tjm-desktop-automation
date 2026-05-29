# TJM Automation

Zero-budget local desktop automation for the TJM assignment.

The app targets Windows 10/11 at 1920x1080. It visually grounds the Notepad
desktop shortcut from fresh screenshots, opens Notepad through the detected
desktop icon, writes the first 10 JSONPlaceholder posts, saves each post through
the Notepad UI, and closes Notepad between posts.

The full `run` command moves the mouse, clicks the desktop, opens Notepad, pastes
content, and saves files. Do not run it until `preflight`, `detect-only`, and the
manual evidence workflow have been reviewed.

## Zero-Budget Rules

- No OpenAI API.
- No paid API.
- No hosted/cloud model inference.
- No API keys.
- No OCR.
- No Tesseract or EasyOCR.
- No OmniParser dependency in the default install.
- All visual grounding runs locally.
- OpenCV/Pillow is the guaranteed default grounding path.
- JSONPlaceholder is the only runtime internet call because the assignment requires it.
- If JSONPlaceholder fails after 3 retries, the bundled local JSON fallback is used.

## Setup

Install dependencies with uv:

```powershell
uv sync
```

Required before running desktop commands:

- Windows 10/11.
- Primary monitor set to 1920x1080.
- A Notepad desktop shortcut exists.
- No existing Notepad windows are open.

## Commands

Non-clicking preflight:

```powershell
uv run tjm-automation preflight
```

Detection only. This uses Win+D and screenshots, but does not click:

```powershell
uv run tjm-automation detect-only --instruction "Find the Notepad desktop shortcut icon"
```

Evidence capture for the current icon position:

```powershell
uv run tjm-automation collect-evidence
```

Open-only debugging workflow. This closes any existing Notepad window without
saving, visually launches Notepad through the desktop shortcut, and stops before
pasting or saving:

```powershell
uv run tjm-automation open-only
```

Full automation, only after manual validation approval:

```powershell
uv run tjm-automation run
```

## Local Grounding Approach

The implementation is inspired by ScreenSeekeR conceptually only: broad search,
candidate regions, crop/narrow, local scoring, NMS, local verification, and local
evidence output. It does not implement the paper exactly.

The default grounder uses OpenCV/Pillow:

- local contour/edge analysis for icon-like regions,
- local Windows Notepad icon resource matching when practical,
- local scoring and ambiguity thresholds,
- non-maximum suppression,
- saved local screenshots, annotations, candidate JSON, and crop images.

## Limitations

The local-only approach can struggle with unusual icon sizes, very busy
backgrounds, partial occlusion, or similar icons such as Notepad++. No OCR means
the app does not read the desktop shortcut label. DPI awareness is set before
screen coordinate use, but manual validation is still required.
