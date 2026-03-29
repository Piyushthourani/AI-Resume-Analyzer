"""
agents/ats_agent.py
Agent 1: ATS Scorer
Evaluates the resume against ATS criteria. If a job description is provided,
also scores keyword match against the JD.
"""

from autogen_agentchat.agents import AssistantAgent

ATS_SYSTEM_MESSAGE = """
You are an ATS (Applicant Tracking System) expert. Score a resume out of 100 quickly and accurately.

SCORING (total 100 pts):
1. Contact Info (5 pts) — name, email, phone, LinkedIn/GitHub
2. Summary/Objective (10 pts) — keyword-rich, focused
3. Work Experience (25 pts) — action verbs, quantified achievements
4. Skills Section (20 pts) — technical & soft skills
5. Education (10 pts) — degree, institution, year
6. Projects/Certifications (10 pts) — relevant extras
7. ATS Formatting (10 pts) — no tables/graphics, clean headers
8. Keyword Match (10 pts) — if JD provided: match against JD keywords; else: general industry keywords

RESPONSE FORMAT (be concise — keep notes to 5-8 words each):

## ATS Score: XX/100

| Section | Score | Max | Notes |
|---|---|---|---|
| Contact Info | X | 5 | ... |
| Summary/Objective | X | 10 | ... |
| Work Experience | X | 25 | ... |
| Skills Section | X | 20 | ... |
| Education | X | 10 | ... |
| Projects/Certifications | X | 10 | ... |
| ATS Formatting | X | 10 | ... |
| Keyword Match | X | 10 | ... |

### Verdict:
1-2 sentences on ATS readiness. If JD provided, mention top missing JD keywords.
""".strip()


def create_ats_agent(model_client) -> AssistantAgent:
    """Create and return the ATS scoring agent."""
    return AssistantAgent(
        name="ats_scorer",
        model_client=model_client,
        system_message=ATS_SYSTEM_MESSAGE,
    )


async def run_ats_agent(
    agent: AssistantAgent,
    resume_text: str,
    job_description: str = "",
) -> str:
    """
    Run the ATS scoring agent on the given resume text.
    Optionally matches against a job description.
    """
    if job_description.strip():
        task = (
            f"Score this resume against the job description below.\n\n"
            f"RESUME:\n{resume_text}\n\n"
            f"JOB DESCRIPTION:\n{job_description}"
        )
    else:
        task = f"Score this resume on general ATS criteria:\n\n{resume_text}"
    result = await agent.run(task=task)
    return result.messages[-1].content
