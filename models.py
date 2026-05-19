from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class APSLevel(str, Enum):
    APS1 = "APS1"
    APS2 = "APS2"
    APS3 = "APS3"
    APS4 = "APS4"
    APS5 = "APS5"
    APS6 = "APS6"
    EL1 = "EL1"
    EL2 = "EL2"
    SES_BAND_1 = "SES Band 1"
    SES_BAND_2 = "SES Band 2"
    SES_BAND_3 = "SES Band 3"
    UNKNOWN = "Unknown"


class SelectionCriterion(BaseModel):
    title: str
    description: str
    is_essential: bool = True


class JobAnalysis(BaseModel):
    role_title: str
    agency: str
    aps_level: APSLevel = APSLevel.UNKNOWN
    location: str = ""
    reference_number: str = ""
    closing_date: str = ""
    key_duties: List[str] = Field(default_factory=list)
    selection_criteria: List[SelectionCriterion] = Field(default_factory=list)
    mandatory_requirements: List[str] = Field(default_factory=list)
    application_format: str = "pitch"  # "pitch" or "criteria"
    word_limit: Optional[int] = None
    key_themes: List[str] = Field(default_factory=list)
    agency_priorities: List[str] = Field(default_factory=list)


class ExperienceMatch(BaseModel):
    requirement: str
    matching_experience: str
    strength: str  # "strong", "moderate", "weak"
    evidence: str


class ProfileAnalysis(BaseModel):
    applicant_name: str = ""
    current_role: str = ""
    years_experience: int = 0
    key_skills: List[str] = Field(default_factory=list)
    key_achievements: List[str] = Field(default_factory=list)
    experience_matches: List[ExperienceMatch] = Field(default_factory=list)
    overall_fit: str = ""
    gaps: List[str] = Field(default_factory=list)


class ApplicationDraft(BaseModel):
    document_type: str
    content: str
    word_count: int = 0


class ReviewedApplication(BaseModel):
    revised_content: str
    strengths: List[str] = Field(default_factory=list)
    improvements: List[str] = Field(default_factory=list)
    aps_compliance: str = ""
