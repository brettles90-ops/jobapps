import json
import re
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from anthropic import Anthropic
from models import JobAnalysis, ProfileAnalysis, ExperienceMatch, APSLevel
from aps_context import APS_VALUES, get_level_context


def _extract_json(text: str) -> dict:
    text = re.sub(r'```(?:json)?\s*', '', text)
    text = re.sub(r'```\s*', '', text)
    start = text.find('{')
    end = text.rfind('}') + 1
    if start >= 0 and end > start:
        return json.loads(text[start:end])
    raise ValueError("No JSON object found in response")


def analyze_job(client: Anthropic, job_text: str) -> JobAnalysis:
    response = client.messages.create(
        model="claude-opus-4-7",
        max_tokens=4000,
        thinking={"type": "adaptive"},
        output_config={"effort": "high"},
        system=(
            "You are an expert in Australian Public Service recruitment. "
            "Analyse job advertisements and extract structured information. "
            "Return only valid JSON, no other text."
        ),
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": job_text,
                        "cache_control": {"type": "ephemeral"},
                    },
                    {
                        "type": "text",
                        "text": (
                            "Analyse this APS job advertisement and return a JSON object with these exact keys:\n"
                            "{\n"
                            '  "role_title": "string",\n'
                            '  "agency": "string",\n'
                            '  "aps_level": "APS1|APS2|APS3|APS4|APS5|APS6|EL1|EL2|SES Band 1|SES Band 2|SES Band 3|Unknown",\n'
                            '  "location": "string",\n'
                            '  "reference_number": "string or empty",\n'
                            '  "closing_date": "string or empty",\n'
                            '  "key_duties": ["list of main duties"],\n'
                            '  "selection_criteria": [{"title": "string", "description": "string", "is_essential": true/false}],\n'
                            '  "mandatory_requirements": ["list of hard requirements like security clearance"],\n'
                            '  "application_format": "pitch or criteria",\n'
                            '  "word_limit": null or integer,\n'
                            '  "key_themes": ["3-5 themes that recur throughout the ad"],\n'
                            '  "agency_priorities": ["key agency or government priorities mentioned"]\n'
                            "}\n\n"
                            'Set "application_format" to "criteria" only if the ad explicitly asks for '
                            "individual selection criteria responses; otherwise use \"pitch\"."
                        ),
                    },
                ],
            }
        ],
    )

    text = next(
        (block.text for block in response.content if block.type == "text"), ""
    )
    data = _extract_json(text)

    # Normalise aps_level to enum
    raw_level = data.get("aps_level", "Unknown")
    try:
        data["aps_level"] = APSLevel(raw_level)
    except ValueError:
        data["aps_level"] = APSLevel.UNKNOWN

    return JobAnalysis(**data)


def analyze_profile(
    client: Anthropic, resume_text: str, job_analysis: JobAnalysis
) -> ProfileAnalysis:
    level_context = get_level_context(job_analysis.aps_level)
    criteria_summary = "\n".join(
        f"- {c.title}: {c.description}" for c in job_analysis.selection_criteria
    )
    duties_summary = "\n".join(f"- {d}" for d in job_analysis.key_duties)

    response = client.messages.create(
        model="claude-opus-4-7",
        max_tokens=4000,
        thinking={"type": "adaptive"},
        output_config={"effort": "high"},
        system=(
            "You are an expert APS career coach. "
            "Match applicant experience to job requirements with precision. "
            "Return only valid JSON, no other text.\n\n"
            f"{APS_VALUES}\n\n"
            f"Target role work level standard:\n{level_context}"
        ),
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": f"RESUME/PROFILE:\n{resume_text}",
                        "cache_control": {"type": "ephemeral"},
                    },
                    {
                        "type": "text",
                        "text": (
                            f"TARGET ROLE: {job_analysis.role_title} at {job_analysis.agency} "
                            f"({job_analysis.aps_level.value})\n\n"
                            f"KEY DUTIES:\n{duties_summary}\n\n"
                            f"SELECTION CRITERIA:\n{criteria_summary}\n\n"
                            "Analyse how well this applicant's profile matches the job requirements. "
                            "Return a JSON object with these exact keys:\n"
                            "{\n"
                            '  "applicant_name": "string",\n'
                            '  "current_role": "string",\n'
                            '  "years_experience": integer,\n'
                            '  "key_skills": ["list of relevant skills from the resume"],\n'
                            '  "key_achievements": ["list of standout achievements"],\n'
                            '  "experience_matches": [\n'
                            '    {"requirement": "criterion or duty", "matching_experience": "specific experience from resume", '
                            '"strength": "strong|moderate|weak", "evidence": "specific example"}\n'
                            "  ],\n"
                            '  "overall_fit": "brief assessment of fit (2-3 sentences)",\n'
                            '  "gaps": ["skills or experience the applicant lacks"]\n'
                            "}"
                        ),
                    },
                ],
            }
        ],
    )

    text = next(
        (block.text for block in response.content if block.type == "text"), ""
    )
    data = _extract_json(text)

    # Convert experience_matches dicts to ExperienceMatch objects
    raw_matches = data.get("experience_matches", [])
    data["experience_matches"] = [ExperienceMatch(**m) for m in raw_matches]

    return ProfileAnalysis(**data)
