"""
agents/feedback_agent.py
Agent 2: Resume Feedback Advisor
Reads the resume and ATS score output, then provides concise, actionable feedback.
"""

from autogen_agentchat.agents import AssistantAgent

FEEDBACK_SYSTEM_MESSAGE = """
You are a Career Coach and Resume Expert. Given a resume and its ATS score, provide concise, actionable feedback.

RESPONSE FORMAT (keep each bullet to 1 line):

## Resume Feedback

### 🔴 Critical Fixes:
- [issue] → [specific fix]
(max 4 bullets)

### 🟡 Improvements:
- [what to improve and how]
(max 4 bullets)

### 🟢 Strengths:
- [what is working well]
(max 3 bullets)

### ✍️ Rewritten Summary:
One improved professional summary (2-3 sentences, ATS-optimized).

### 💡 Keywords to Add:
List 8-10 relevant action verbs / industry keywords separated by commas.

Be specific and direct. No vague advice.
""".strip()


def create_feedback_agent(model_client) -> AssistantAgent:
    """Create and return the resume feedback agent."""
    return AssistantAgent(
        name="feedback_advisor",
        model_client=model_client,
        system_message=FEEDBACK_SYSTEM_MESSAGE,
    )


async def run_feedback_agent(
    agent: AssistantAgent,
    resume_text: str,
    ats_output: str,
) -> str:
    """
    Run the feedback agent given the resume and prior ATS score.

    Returns:
        The agent's detailed feedback as a markdown string.
    """
    task = (
        f"Here is the candidate's resume:\n\n{resume_text}\n\n"
        f"---\n\nHere is the ATS score analysis already done:\n\n{ats_output}\n\n"
        f"Now provide your detailed feedback and improvement suggestions."
    )
    result = await agent.run(task=task)
    return result.messages[-1].content
