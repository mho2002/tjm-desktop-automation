# Implementation Risks

This file lists known risks for the zero-budget TJM Desktop Automation project.

## Local-Only Grounding Limits

- Risk: Local-only grounding may be less flexible than non-local MLLM verification approaches.
- Detection: Candidate confidence is low, candidates are ambiguous, or the selected candidate is wrong during manual evidence runs.
- Mitigation: Save raw screenshots, annotated screenshots, candidate JSON, and top crop images for diagnosis; tune local scoring and fail rather than click when confidence is insufficient.

## OpenCV/Pillow Robustness

- Risk: OpenCV/Pillow-only matching may struggle with unusual icon sizes, busy backgrounds, partially hidden icons, or similar icons such as Notepad++.
- Detection: Multiple candidates score closely, the Notepad shortcut is not found after retries, or evidence screenshots show the wrong box.
- Mitigation: Use candidate grouping, crop/narrow search, non-maximum suppression, stricter ambiguity thresholds, and clear failure artifacts.

## Optional Local Models

- Risk: Optional local models like OmniParser may have installation, hardware, model-download, or license risks.
- Detection: Setup fails, model download is unavailable, inference is too slow, GPU/CPU compatibility fails, or license terms are unclear.
- Mitigation: Keep OmniParser optional only; default to OpenCV/Pillow and ensure the app works without it.

## No OCR

- Risk: No OCR means the system cannot rely on reading the "Notepad" label.
- Detection: The icon is visually similar to another desktop shortcut and local image scoring cannot distinguish it confidently.
- Mitigation: Use icon visual features, shortcut layout heuristics, candidate consistency checks, and ambiguity failure with evidence.

## Win+D Toggle Behavior

- Risk: `Win+D` may behave like a toggle, so repeated blind presses can restore windows instead of showing the desktop.
- Detection: Screenshot analysis shows the desktop is not visible or foreground windows still cover the icon.
- Mitigation: Check screen state after pressing `Win+D`; avoid repeated blind toggling; retry with clear logs and evidence.

## DPI and Scaling

- Risk: DPI/scaling problems can break click accuracy if DPI awareness is not set correctly.
- Detection: Annotated screenshot center does not match the physical click location, or Notepad launch validation fails after clicking a visually correct icon.
- Mitigation: Set DPI awareness before screenshots/clicks, use physical pixel coordinates, and preflight the primary monitor resolution.

## Clipboard Restoration

- Risk: Clipboard restoration may not fully preserve non-text clipboard content.
- Detection: Original clipboard content cannot be read as text before paste.
- Mitigation: Restore text clipboard content when possible and warn if prior clipboard content was non-text.

## JSONPlaceholder Availability

- Risk: JSONPlaceholder may be unavailable or slow.
- Detection: HTTP timeout/error after 3 retries.
- Mitigation: Use bundled local JSON fallback copied into `assets/` and log that fallback was used.

## Notepad Save Dialog Automation

- Risk: Save As dialog controls may differ across Windows/Notepad versions.
- Detection: pywinauto cannot find expected controls or saved file verification fails.
- Mitigation: Use robust window/control matching, log failures, and verify final file content.
