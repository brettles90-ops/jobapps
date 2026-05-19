#!/usr/bin/env python3
import os
import sys
from pathlib import Path

import click
from anthropic import Anthropic
from rich.console import Console

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from agents.orchestrator import run_application, run_analysis


console = Console()


def _read_file(path: str, label: str) -> str:
    try:
        return Path(path).read_text(encoding="utf-8")
    except FileNotFoundError:
        console.print(f"[red]Error:[/] {label} file not found: {path}")
        sys.exit(1)
    except Exception as e:
        console.print(f"[red]Error reading {label}:[/] {e}")
        sys.exit(1)


def _get_client() -> Anthropic:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        console.print(
            "[red]Error:[/] ANTHROPIC_API_KEY environment variable is not set.\n"
            "Set it with: export ANTHROPIC_API_KEY=your-key-here"
        )
        sys.exit(1)
    return Anthropic(api_key=api_key)


@click.group()
def cli():
    """APS Job Application Tool — generate tailored APS application documents using AI."""


@cli.command()
@click.option(
    "--job-ad", "-j",
    required=True,
    help="Path to job advertisement text file.",
    metavar="FILE",
)
@click.option(
    "--resume", "-r",
    required=True,
    help="Path to resume/CV text file.",
    metavar="FILE",
)
@click.option(
    "--type", "-t",
    "doc_type",
    type=click.Choice(["pitch", "criteria", "cover-letter"]),
    default=None,
    help="Document type to generate (auto-detected from job ad if not specified).",
)
@click.option(
    "--output", "-o",
    default=None,
    help="Output file path. Prints to terminal if not specified.",
    metavar="FILE",
)
@click.option(
    "--no-review",
    is_flag=True,
    default=False,
    help="Skip the review and refinement step (faster, lower cost).",
)
def apply(job_ad, resume, doc_type, output, no_review):
    """Generate an APS job application document.

    Analyses the job advertisement and your resume, then writes a tailored
    pitch, selection criteria responses, or cover letter.

    Example:

        python main.py apply --job-ad job.txt --resume resume.txt --output pitch.txt
    """
    client = _get_client()
    job_text = _read_file(job_ad, "job advertisement")
    resume_text = _read_file(resume, "resume")
    output_path = Path(output) if output else None

    console.print("[bold]APS Job Application Tool[/]\n")

    run_application(
        client=client,
        job_text=job_text,
        resume_text=resume_text,
        doc_type=doc_type,
        output_path=output_path,
        review=not no_review,
        console=console,
    )


@cli.command()
@click.option(
    "--job-ad", "-j",
    required=True,
    help="Path to job advertisement text file.",
    metavar="FILE",
)
def analyze(job_ad):
    """Analyse an APS job advertisement.

    Extracts key information: role details, selection criteria, themes,
    and application format requirements.

    Example:

        python main.py analyze --job-ad job.txt
    """
    client = _get_client()
    job_text = _read_file(job_ad, "job advertisement")

    console.print("[bold]APS Job Ad Analyser[/]\n")

    run_analysis(client=client, job_text=job_text, console=console)


if __name__ == "__main__":
    cli()
