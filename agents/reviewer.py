import json
import re
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from anthropic import Anthropic
from rich.console import Console
from models import JobAnalysis, ProfileAnalysis, ReviewedApplication
from aps_context import APS_VALUES, PITCH_FORMAT_GUIDE, CRITERIA_FORMAT_GUIDE, get_level_context


def _extract_json(text: str) -> dict:
    text = re.sub(r'```(?:json)?\s*', '', text)
    text = re.sub(r'```\s*', '', text)
    start = text.find('{')
    end = text.rfind('}') + 1
    if start >= 0 and end > start:
        return json.loads(text[start:end])
    raise ValueError("No JSON object found in response")


def review_and_refine(
    client: Anthropic,
    content: str,
    job_analysis: JobAnalysis,
    profile_analysis: ProfileAnalysis,
    doc_type: str,
    console: Console,
) -> str:
    level_context = get_level_context(job_analysis.aps_level)
    format_guide = PITCH_FORMAT_GUIDE if doc_type == "pitch" else CRITERIA_FORMAT_GUIDE
    word_limit = job_analysis.word_limit or (750 if doc_type == "pitch" else 350)
    themes = ", ".join(job_analysis.key_themes) if job_analysis.key_themes else "not specified"
    criteria_titles = ", ".join(c.title for c in job_analysis.selection_criteria)

    system_prompt = (
        "You are a senior APS recruitment panel member and application coach. "
        "You review applications with a critical eye, assessing them against APS standards "
        "and providing concrete improvements. Return only valid JSON.\n\n"
        f"{APS_VALUES}\n\n"
        f"FORMAT GUIDE:\n{format_guide}\n\n"
        f"TARGET LEVEL STANDARD:\n{level_context}"
    )

    review_prompt = (
        f"Review this APS {doc_type} for the role of {job_analysis.role_title} "
        f"at {job_analysis.agency} ({job_analysis.aps_level.value}).\n\n"
        f"KEY THEMES TO ADDRESS: {themes}\n"
        f"SELECTION CRITERIA: {criteria_titles}\n"
        f"WORD LIMIT: {word_limit} words\n\n"
        f"DRAFT CONTENT:\n{content}\n\n"
        "Review and return a JSON object with:\n"
        "{\n"
        '  "strengths": ["list of what works well"],\n'
        '  "improvements": ["list of specific issues to fix"],\n'
        '  "aps_compliance": "assessment of APS standards compliance"\n'
        "}"
    )

    review_response = client.messages.create(
        model="claude-opus-4-7",
        max_tokens=3000,
        thinking={"type": "adaptive"},
        output_config={"effort": "high"},
        system=system_prompt,
        messages=[{"role": "user", "content": review_prompt}],
    )

    review_text = next(
        (block.text for block in review_response.content if block.type == "text"), ""
    )
    review_data = _extract_json(review_text)

    if review_data.get("improvements"):
        improvements_text = "\n".join(f"- {i}" for i in review_data["improvements"])
        strengths_text = "\n".join(f"- {s}" for s in review_data.get("strengths", []))
        console.print(f"\n[bold yellow]Review complete.[/] Applying {len(review_data['improvements'])} improvement(s)...")

        refine_prompt = (
            f"Rewrite this APS {doc_type} incorporating all the improvements below. "
            f"Maintain all strengths. Stay within {word_limit} words.\n\n"
            f"ORIGINAL DRAFT:\n{content}\n\n"
            f"STRENGTHS TO KEEP:\n{strengths_text}\n\n"
            f"IMPROVEMENTS TO MAKE:\n{improvements_text}\n\n"
            f"APS COMPLIANCE NOTE: {review_data.get('aps_compliance', '')}\n\n"
            f"Write the complete revised {doc_type} now. No preamble, just the document."
        )

        refined_parts = []
        with client.messages.stream(
            model="claude-opus-4-7",
            max_tokens=16000,
            thinking={"type": "adaptive"},
            output_config={"effort": "high"},
            system=(
                "You are an expert APS application writer. "
                "Rewrite the draft incorporating the specified improvements. "
                "Write the document directly with no preamble."
            ),
            messages=[{"role": "user", "content": refine_prompt}],
        ) as stream:
            for text in stream.text_stream:
                console.print(text, end="", highlight=False)
                refined_parts.append(text)
            console.print()

        return "".join(refined_parts)

    console.print("[green]Draft looks strong — no major revisions needed.[/]")
    return content
