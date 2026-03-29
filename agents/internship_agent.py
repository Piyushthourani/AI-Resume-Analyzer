"""
agents/internship_agent.py
Agent 3: Internship Advisor

Uses the LLM to suggest relevant internship roles, search keywords, and
platforms — based purely on the candidate's resume skills and location.
No external API calls. Fast and reliable.
"""

from autogen_agentchat.agents import AssistantAgent


INTERNSHIP_SYSTEM_MESSAGE = """
You are a Recruitment Consultant. Based on the candidate's resume skills and preferred location,
suggest 5 relevant internship roles they should apply for.

First, extract the top 2 primary skills from the resume (e.g., "python", "machine-learning").
Also extract the candidate's city/location (use "india" if no specific city is given).

Use these extracted values to build REAL filtered URLs for each role using these exact formats:
- Internshala: https://internshala.com/internships/[skill]-internship/[city]-location
- LinkedIn (internship filter ON): https://www.linkedin.com/jobs/search/?keywords=[Skill+Role]&location=[City]&f_JT=I
- Indeed: https://www.indeed.com/jobs?q=[skill]+internship&l=[City]
- Naukri: https://www.naukri.com/[skill]-internship-jobs
- Unstop: https://unstop.com/internships?search=[skill]

Rules for building URLs:
- Replace spaces with hyphens (-) for Internshala and Naukri slugs (keep lowercase)
- Replace spaces with + for LinkedIn and Indeed query parameters
- Use only URL-safe characters

Common valid Internshala slugs (use the closest match):
python, data-science, machine-learning, web-development, android-app-development,
artificial-intelligence, java, react-js, digital-marketing, graphic-design,
content-writing, finance, cybersecurity, cloud-computing, flutter, nodejs

RESPONSE FORMAT (be concise):

## 🎯 Internship Recommendations

### 1. [Role Title]
- **Best Platforms:** Internshala / LinkedIn / Unstop / Indeed / Naukri
- **Search Keywords:** "keyword1", "keyword2"
- **Why It Fits:** one sentence based on their skills
- **Tip:** one actionable tip for applying

(repeat for roles 2–5)

---
### 🔍 Skills Identified:
[comma-separated list of top skills from resume]

### 📌 Quick Apply Links (pre-filtered for your profile):
- 🔗 [Internshala](https://internshala.com/internships/[skill]-internship/[city]-location)
- 🔗 [LinkedIn Jobs](https://www.linkedin.com/jobs/search/?keywords=[Skill]&location=[City]&f_JT=I)
- 🔗 [Indeed](https://www.indeed.com/jobs?q=[skill]+internship&l=[City])
- 🔗 [Naukri](https://www.naukri.com/[skill]-internship-jobs)
- 🔗 [Unstop](https://unstop.com/internships?search=[skill])

Keep each role description brief (4-5 lines total).
""".strip()


def create_internship_agent(model_client) -> AssistantAgent:
    """Create and return the internship advisor agent."""
    return AssistantAgent(
        name="internship_advisor",
        model_client=model_client,
        system_message=INTERNSHIP_SYSTEM_MESSAGE,
    )


async def run_internship_agent(
    agent: AssistantAgent,
    resume_text: str,
    location: str,
    model_client=None,   # kept for API compatibility
) -> str:
    """
    Run the internship suggestion agent using only the LLM — no external API calls.
    Returns markdown with internship role suggestions and platform links.
    """
    location_note = (
        f"Preferred location: {location}"
        if location.strip()
        else "Location: open to remote / any"
    )
    task = (
        f"{location_note}\n\n"
        f"Resume:\n{resume_text}\n\n"
        f"Suggest 5 internship roles this candidate should apply for."
    )
    result = await agent.run(task=task)
    return result.messages[-1].content
