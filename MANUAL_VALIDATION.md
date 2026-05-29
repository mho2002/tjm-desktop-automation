# Manual Validation

Do not run full automation until these checks pass.

## 1. Preflight

1. Confirm Windows 10/11.
2. Confirm the primary monitor is 1920x1080.
3. Confirm a Notepad desktop shortcut exists.
4. Close all existing Notepad windows.
5. Run:

```powershell
uv run tjm-automation preflight
```

All checks should pass.

## 2. Detection Evidence

The app does not move desktop icons. You move the icon manually, then run the
evidence command.

1. Move the Notepad icon to the top-left area.
2. Run:

```powershell
uv run tjm-automation collect-evidence
```

3. Review the annotated screenshot under `artifacts/runs/.../annotated/`.
4. Move the Notepad icon to the bottom-right area.
5. Run `collect-evidence` again.
6. Review the annotated screenshot.
7. Move the Notepad icon to the center of the desktop.
8. Run `collect-evidence` again.
9. Review the annotated screenshot.

## 3. Full Automation

Optional open-only debugging check:

```powershell
uv run tjm-automation open-only
```

This command closes any existing Notepad window without saving, reopens Notepad
through the visually detected desktop shortcut, and stops without saving files.

Only after the detection evidence is acceptable, run:

```powershell
uv run tjm-automation run
```

The command will move the mouse, click the detected Notepad desktop shortcut,
paste content, save files through Notepad, and close Notepad.

## 4. Output Verification

Verify that `Desktop/tjm-project` contains:

```text
post_1.txt
post_2.txt
post_3.txt
post_4.txt
post_5.txt
post_6.txt
post_7.txt
post_8.txt
post_9.txt
post_10.txt
```

Each file should exactly match:

```text
Title: {title}

{body}
```
