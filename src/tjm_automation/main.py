"""Command-line interface for TJM desktop automation."""

from typing import Annotated

import typer

from tjm_automation.config import AppConfig
from tjm_automation.runner import collect_evidence as collect_evidence_workflow
from tjm_automation.runner import detect_only as detect_only_workflow
from tjm_automation.runner import open_only as open_only_workflow
from tjm_automation.runner import run_full_automation
from tjm_automation.windows_utils import run_preflight


app = typer.Typer(
    help="Zero-budget local desktop automation for the TJM assignment."
)


@app.command()
def run() -> None:
    """Run the full desktop automation workflow.

    This command moves the mouse, clicks the detected desktop icon, opens Notepad,
    pastes text, saves files, and closes Notepad. Do not run until manual validation
    is complete.
    """
    config = AppConfig()
    artifacts = run_full_automation(config)
    typer.echo(f"Completed full automation. Artifacts: {artifacts.root}")


@app.command()
def preflight() -> None:
    """Run non-clicking environment checks."""
    result = run_preflight(AppConfig())
    for check in result.checks:
        status = "PASS" if check.passed else "FAIL"
        typer.echo(f"{status} {check.name}: {check.message}")
    raise typer.Exit(code=0 if result.passed else 1)


@app.command("detect-only")
def detect_only(
    instruction: Annotated[
        str,
        typer.Option(
            "--instruction",
            help="Future grounding instruction.",
        ),
    ] = "Find the Notepad desktop shortcut icon.",
) -> None:
    """Show desktop, screenshot, ground locally, and save evidence without clicking."""
    result, artifacts = detect_only_workflow(instruction, AppConfig())
    if result.found:
        typer.echo(
            f"Detected center={result.center} confidence={result.confidence:.2f} "
            f"artifacts={artifacts.root}"
        )
    else:
        typer.echo(
            f"Not found confidence={result.confidence:.2f} reason={result.explanation} "
            f"artifacts={artifacts.root}"
        )
        raise typer.Exit(code=2)


@app.command("collect-evidence")
def collect_evidence() -> None:
    """Capture evidence for the current icon position without moving icons or clicking."""
    instruction = "Find the Notepad desktop shortcut icon."
    result, artifacts = collect_evidence_workflow(instruction, AppConfig())
    status = "found" if result.found else "not found"
    typer.echo(
        f"Evidence capture {status}; confidence={result.confidence:.2f}; artifacts={artifacts.root}"
    )
    if not result.found:
        raise typer.Exit(code=2)


@app.command("open-only")
def open_only(
    instruction: Annotated[
        str,
        typer.Option(
            "--instruction",
            help="Future grounding instruction.",
        ),
    ] = "Find the Notepad desktop shortcut icon.",
) -> None:
    """Close any open Notepad, visually launch Notepad, and stop before saving."""
    result, artifacts = open_only_workflow(AppConfig(), instruction=instruction)
    typer.echo(
        f"Opened Notepad center={result.center} confidence={result.confidence:.2f} "
        f"artifacts={artifacts.root}"
    )


def cli() -> None:
    """Console script entrypoint."""
    app()
