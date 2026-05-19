from models import APSLevel

APS_VALUES = """
The APS Values (SERAI):
- Stewardship: The APS builds its capability and institutional knowledge, and supports the ability of future governments to serve the Australian people.
- Ethical: The APS is open and accountable to the Australian community under the law and within the framework of Ministerial responsibility.
- Respectful: The APS respects all people, including their rights and their heritage.
- Accountable: The APS delivers intended results and is transparent about its actions.
- Impartial: The APS is apolitical and provides the Government with frank, fearless, and evidence-based advice.
"""

WORK_LEVEL_STANDARDS = {
    APSLevel.APS6: """
APS6 Work Level Standard:
- Undertakes complex work under limited direction
- May supervise or coordinate small teams
- Exercises sound judgment in interpreting policy
- Provides policy and/or operational advice
- Contributes to team objectives
- Applies knowledge and experience to handle complex issues
- Scope: Works within established frameworks with some latitude
    """,
    APSLevel.EL1: """
EL1 (Executive Level 1) Work Level Standard:
- Manages teams and resources to achieve outcomes
- Accountable for the performance and outputs of a work area
- Exercises significant judgment in complex situations
- Provides high-quality advice and recommendations
- Contributes to strategic planning
- Represents the organisation and builds relationships
- Scope: Significant autonomy; accountable for section/team outcomes
    """,
    APSLevel.EL2: """
EL2 (Executive Level 2) Work Level Standard:
- Senior management responsibility for complex programs or significant work areas
- Leads teams and sets direction for a branch or significant function
- Provides strategic advice to senior leadership
- Significant accountability for outcomes and resources
- Leads stakeholder engagement at senior levels
- Champions change and drives organisational improvement
- Scope: Broad autonomy; accountable for branch/program outcomes with significant resource responsibility
    """,
}

PITCH_FORMAT_GUIDE = """
APS Two-Page Pitch Format Guide:
The two-page pitch has replaced traditional selection criteria responses in most APS agencies.

STRUCTURE:
1. Opening Hook (1-2 sentences): A compelling statement about why you're the right candidate
2. Who You Are (1 paragraph): Brief professional background relevant to the role
3. What You Bring (2-3 paragraphs): Your key skills and experiences mapped to the role's requirements
   - Use specific examples with quantifiable outcomes where possible
   - Reference the STAR method within each example (Situation, Task, Action, Result)
   - Address key themes from the job ad
4. Why This Role/Agency (1 paragraph): Genuine alignment with the agency's mission and role purpose
5. Closing Statement (1-2 sentences): Confident summary of your value proposition

TONE AND STYLE:
- Active voice, first person
- Confident but not arrogant
- Specific and evidence-based, not generic
- APS professional register
- Avoid jargon unless it's APS-standard terminology

LENGTH:
- Strictly 600-800 words for a two-page pitch (typical limit)
- Every word must earn its place

APS-SPECIFIC LANGUAGE TO USE:
- "deliver outcomes", "stakeholder engagement", "whole-of-government"
- "evidence-based", "frank and fearless advice", "public interest"
- Level-appropriate language (see Work Level Standards)
"""

CRITERIA_FORMAT_GUIDE = """
APS Selection Criteria Response Guide (STAR Method):

For each criterion, structure your response as:

SITUATION: Set the scene briefly (1-2 sentences). What was the context?
TASK: What was your specific responsibility? (1-2 sentences)
ACTION: What did YOU specifically do? (3-5 sentences, most detailed section)
  - Use "I" not "we"
  - Describe your specific contributions
  - Highlight decisions you made and why
RESULT: What was the measurable outcome? (2-3 sentences)
  - Quantify where possible (%, $, time saved, team size)
  - Link to broader organisational benefit

Length: 250-400 words per criterion (unless specified otherwise)

TIPS:
- Use past tense for completed actions
- Focus on what YOU did, not the team
- Choose examples that directly address the criterion
- Ensure recency - ideally within last 3-5 years
- Align language with the APS level being applied for
"""


def get_level_context(level: APSLevel) -> str:
    standard = WORK_LEVEL_STANDARDS.get(level, "")
    if not standard:
        if level in (APSLevel.APS1, APSLevel.APS2, APSLevel.APS3):
            standard = "Entry/junior level: follows procedures, learns on the job, supervised work."
        elif level in (APSLevel.APS4, APSLevel.APS5):
            standard = "Mid-level: increasingly independent, applies skills, contributes to team outcomes."
        elif level in (APSLevel.SES_BAND_1, APSLevel.SES_BAND_2, APSLevel.SES_BAND_3):
            standard = "SES: Senior executive, whole-of-organisation leadership, significant resource accountability, external stakeholder engagement."
    return standard
