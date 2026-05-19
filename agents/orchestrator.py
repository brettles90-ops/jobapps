import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pathlib import Path
from typing import Optional
from anthropic import Anthropic
from rich.console import Console

from models import JobAnalysis, ProfileAnalysis
from agents.analyzer import analyze_job, analyze_profile
from agents.writer import write_pitch, write_criteria_responses, write_cover_letter
from agents.reviewer import review_and_refine


def run_application(
    client: Anthropic,
    job_text: str,
    resume_text: str,
    doc_type: Optional[str],
    output_path: Optional[Path],
    review: bool,
    console: Console,
) -> None:
    # Step 1: Analyse the job ad
    console.rule("[bold blue]Step 1: Analysing Job Advertisement[/]")
    job_analysis = analyze_job(client, job_text)
    _print_job_summary(job_analysis, console)

    # Step 2: Analyse the applicant profile
    console.rule("[bold blue]Step 2: Analysing Applicant Profile[/]")
    profile_analysis = analyze_profile(client, resume_text, job_analysis)
    _print_profile_summary(profile_analysis, console)

    # Determine document type
    effective_type = doc_type or (
        "criteria" if job_analysis.application_format == "criteria" else "pitch"
    )

    # Step 3: Write the document(s)
    console.rule(f"[bold blue]Step 3: Writing {effective_type.title()}[/]")
    content = _write_document(client, effective_type, job_analysis, profile_analysis, console)

    # Step 4: Review and refine (optional)
    if review and effective_type != "cover-letter":
        console.rule("[bold blue]Step 4: Reviewing and Refining[/]")
        review_type = "pitch" if effective_type in ("pitch", "cover-letter") else "criteria"
        content = review_and_refine(
            client, content, job_analysis, profile_analysis, review_type, console
        )

    # Save output
    if output_path:
        output_path.write_text(content, encoding="utf-8")
        console.print(f"\n[bold green]Saved to:[/] {output_path}")
    else:
        console.rule("[bold green]Final Document[/]")
        console.print(content)


def run_analysis(
    client: Anthropic,
    job_text: str,
    console: Console,
) -> None:
    console.rule("[bold blue]Analysing Job Advertisement[/]")
    job_analysis = analyze_job(client, job_text)
    _print_job_summary(job_analysis, console)

    console.print("\n[bold]Key Themes:[/]")
    for theme in job_analysis.key_themes:
        console.print(f"  • {theme}")

    if job_analysis.agency_priorities:
        console.print("\n[bold]Agency Priorities:[/]")
        for priority in job_analysis.agency_priorities:
            console.print(f"  • {priority}")

    if job_analysis.selection_criteria:
        console.print("\n[bold]Selection Criteria:[/]")
        for c in job_analysis.selection_criteria:
            essential = "[red]Essential[/]" if c.is_essential else "[yellow]Desirable[/]"
            console.print(f"  {essential} — {c.title}")

    if job_analysis.mandatory_requirements:
        console.print("\n[bold]Mandatory Requirements:[/]")
        for req in job_analysis.mandatory_requirements:
            console.print(f"  [red]•[/] {req}")


def _write_document(
    client: Anthropic,
    doc_type: str,
    job_analysis: JobAnalysis,
    profile_analysis: ProfileAnalysis,
    console: Console,
) -> str:
    if doc_type == "pitch":
        return write_pitch(client, job_analysis, profile_analysis, console)
    elif doc_type == "criteria":
        responses = write_criteria_responses(client, job_analysis, profile_analysis, console)
        return "\n\n---\n\n".join(responses)
    elif doc_type == "cover-letter":
        return write_cover_letter(client, job_analysis, profile_analysis, console)
    else:
        raise ValueError(f"Unknown document type: {doc_type}")


def _print_job_summary(job_analysis: JobAnalysis, console: Console) -> None:
    console.print(f"[bold]Role:[/] {job_analysis.role_title}")
    console.print(f"[bold]Agency:[/] {job_analysis.agency}")
    console.print(f"[bold]Level:[/] {job_analysis.aps_level.value}")
    if job_analysis.location:
        console.print(f"[bold]Location:[/] {job_analysis.location}")
    if job_analysis.closing_date:
        console.print(f"[bold]Closing:[/] {job_analysis.closing_date}")
    console.print(
        f"[bold]Format:[/] {job_analysis.application_format.title()}"
        + (f" ({job_analysis.word_limit} words)" if job_analysis.word_limit else "")
    )


def _print_profile_summary(profile_analysis: ProfileAnalysis, console: Console) -> None:
    console.print(f"[bold]Applicant:[/] {profile_analysis.applicant_name}")
    console.print(f"[bold]Current role:[/] {profile_analysis.current_role}")
    console.print(f"[bold]Overall fit:[/] {profile_analysis.overall_fit}")
    strong = [m for m in profile_analysis.experience_matches if m.strength == "strong"]
    moderate = [m for m in profile_analysis.experience_matches if m.strength == "moderate"]
    weak = [m for m in profile_analysis.experience_matches if m.strength == "weak"]
    console.print(
        f"[bold]Experience matches:[/] "
        f"[green]{len(strong)} strong[/], "
        f"[yellow]{len(moderate)} moderate[/], "
        f"[red]{len(weak)} weak[/]"
    )
    if profile_analysis.gaps:
        console.print(f"[bold]Gaps:[/] {', '.join(profile_analysis.gaps)}")
