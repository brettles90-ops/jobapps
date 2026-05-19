import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from typing import List
from anthropic import Anthropic
from rich.console import Console
from models import JobAnalysis, ProfileAnalysis
from aps_context import (
    APS_VALUES,
    PITCH_FORMAT_GUIDE,
    CRITERIA_FORMAT_GUIDE,
    get_level_context,
)


def _build_profile_context(job_analysis: JobAnalysis, profile_analysis: ProfileAnalysis) -> str:
    matches = "\n".join(
        f"- {m.requirement}: {m.evidence} (strength: {m.strength})"
        for m in profile_analysis.experience_matches
    )
    achievements = "\n".join(f"- {a}" for a in profile_analysis.key_achievements)
    skills = ", ".join(profile_analysis.key_skills)
    gaps = "\n".join(f"- {g}" for g in profile_analysis.gaps) if profile_analysis.gaps else "None identified"
    return (
        f"APPLICANT: {profile_analysis.applicant_name}\n"
        f"Current role: {profile_analysis.current_role}\n"
        f"Years experience: {profile_analysis.years_experience}\n"
        f"Key skills: {skills}\n\n"
        f"KEY ACHIEVEMENTS:\n{achievements}\n\n"
        f"EXPERIENCE MATCHES:\n{matches}\n\n"
        f"GAPS TO ADDRESS (frame positively or minimise):\n{gaps}\n\n"
        f"OVERALL FIT: {profile_analysis.overall_fit}"
    )


def write_pitch(
    client: Anthropic,
    job_analysis: JobAnalysis,
    profile_analysis: ProfileAnalysis,
    console: Console,
) -> str:
    level_context = get_level_context(job_analysis.aps_level)
    profile_context = _build_profile_context(job_analysis, profile_analysis)
    word_limit = job_analysis.word_limit or 750
    themes = ", ".join(job_analysis.key_themes) if job_analysis.key_themes else "not specified"
    criteria_titles = ", ".join(c.title for c in job_analysis.selection_criteria)

    system_prompt = (
        "You are an expert APS application writer. "
        "You write compelling, evidence-based two-page pitches that win jobs. "
        "Your writing is precise, confident, and tailored to the specific role and agency.\n\n"
        f"{APS_VALUES}\n\n"
        f"PITCH FORMAT:\n{PITCH_FORMAT_GUIDE}\n\n"
        f"TARGET LEVEL STANDARD:\n{level_context}"
    )

    user_prompt = (
        f"Write a two-page pitch for this APS role.\n\n"
        f"ROLE: {job_analysis.role_title}\n"
        f"AGENCY: {job_analysis.agency}\n"
        f"LEVEL: {job_analysis.aps_level.value}\n"
        f"KEY THEMES: {themes}\n"
        f"SELECTION CRITERIA TITLES: {criteria_titles}\n"
        f"WORD LIMIT: {word_limit} words\n\n"
        f"APPLICANT PROFILE:\n{profile_context}\n\n"
        "Write the full pitch now. Address all key themes and selection criteria titles. "
        "Use specific examples from the applicant's experience. "
        f"Stay within {word_limit} words. Write in first person, active voice."
    )

    content_parts = []
    with client.messages.stream(
        model="claude-opus-4-7",
        max_tokens=16000,
        thinking={"type": "adaptive"},
        output_config={"effort": "high"},
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    ) as stream:
        for text in stream.text_stream:
            console.print(text, end="", highlight=False)
            content_parts.append(text)
        console.print()

    return "".join(content_parts)


def write_criteria_responses(
    client: Anthropic,
    job_analysis: JobAnalysis,
    profile_analysis: ProfileAnalysis,
    console: Console,
) -> List[str]:
    level_context = get_level_context(job_analysis.aps_level)
    profile_context = _build_profile_context(job_analysis, profile_analysis)
    word_limit_per = job_analysis.word_limit or 350

    system_prompt = (
        "You are an expert APS application writer specialising in selection criteria responses. "
        "You write targeted, evidence-based responses using the STAR method.\n\n"
        f"{APS_VALUES}\n\n"
        f"CRITERIA FORMAT:\n{CRITERIA_FORMAT_GUIDE}\n\n"
        f"TARGET LEVEL STANDARD:\n{level_context}"
    )

    responses = []
    for criterion in job_analysis.selection_criteria:
        console.print(f"\n[bold cyan]Writing response for:[/] {criterion.title}\n")

        user_prompt = (
            f"Write a selection criteria response for:\n\n"
            f"CRITERION: {criterion.title}\n"
            f"DESCRIPTION: {criterion.description}\n"
            f"ESSENTIAL: {'Yes' if criterion.is_essential else 'Desirable'}\n"
            f"WORD LIMIT: approximately {word_limit_per} words\n\n"
            f"ROLE: {job_analysis.role_title} at {job_analysis.agency} ({job_analysis.aps_level.value})\n\n"
            f"APPLICANT PROFILE:\n{profile_context}\n\n"
            "Write a compelling STAR-method response. Use a specific, recent example. "
            "Be concrete and quantify outcomes where possible."
        )

        content_parts = []
        with client.messages.stream(
            model="claude-opus-4-7",
            max_tokens=8000,
            thinking={"type": "adaptive"},
            output_config={"effort": "high"},
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        ) as stream:
            for text in stream.text_stream:
                console.print(text, end="", highlight=False)
                content_parts.append(text)
            console.print()

        responses.append("".join(content_parts))

    return responses


def write_cover_letter(
    client: Anthropic,
    job_analysis: JobAnalysis,
    profile_analysis: ProfileAnalysis,
    console: Console,
) -> str:
    level_context = get_level_context(job_analysis.aps_level)
    profile_context = _build_profile_context(job_analysis, profile_analysis)
    themes = ", ".join(job_analysis.key_themes) if job_analysis.key_themes else "not specified"

    system_prompt = (
        "You are an expert APS application writer. "
        "You write focused, professional cover letters that complement the main pitch or criteria responses.\n\n"
        f"{APS_VALUES}\n\n"
        f"TARGET LEVEL STANDARD:\n{level_context}"
    )

    user_prompt = (
        f"Write a professional cover letter for this APS role.\n\n"
        f"ROLE: {job_analysis.role_title}\n"
        f"AGENCY: {job_analysis.agency}\n"
        f"LEVEL: {job_analysis.aps_level.value}\n"
        f"KEY THEMES: {themes}\n\n"
        f"APPLICANT PROFILE:\n{profile_context}\n\n"
        "Write a concise cover letter (300-400 words). "
        "Express genuine interest, highlight the top 2-3 strengths, and show alignment with the agency's mission. "
        "Professional APS tone throughout."
    )

    content_parts = []
    with client.messages.stream(
        model="claude-opus-4-7",
        max_tokens=4000,
        thinking={"type": "adaptive"},
        output_config={"effort": "high"},
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    ) as stream:
        for text in stream.text_stream:
            console.print(text, end="", highlight=False)
            content_parts.append(text)
        console.print()

    return "".join(content_parts)
