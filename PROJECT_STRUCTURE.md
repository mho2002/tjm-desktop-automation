# Project Structure

```text
src/tjm_automation/
  automation/          Windows desktop, input, clipboard, and Notepad automation
  grounding/           Local OpenCV/Pillow visual grounding pipeline
  artifacts.py         Evidence and run artifact writers
  config.py            Runtime configuration
  data_sources.py      JSONPlaceholder fetch, fallback loading, formatting
  main.py              Typer CLI
  runner.py            Workflow orchestration
  screenshots.py       mss screenshot capture with fallback
  windows_utils.py     DPI, desktop path, preflight, and Windows helpers

tests/                 Unit and mocked automation tests
assets/                Bundled local JSON fallback
docs/                  Assignment and implementation plan documents
submission/            Submission checklist and required annotated screenshots
```

The project is configured with `uv` through `pyproject.toml` and `uv.lock`.
