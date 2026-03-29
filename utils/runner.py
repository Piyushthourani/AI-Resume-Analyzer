"""
utils/runner.py
Async orchestration bridge between Streamlit and AutoGen agents.

Pipeline (faster — ATS and Internship run in parallel):
  1. ATS Scorer  ─┐  (parallel)
  3. Internship  ─┘
  2. Feedback       (sequential — needs ATS output)
"""

import asyncio
import os

import nest_asyncio
from dotenv import load_dotenv
from autogen_ext.models.openai import OpenAIChatCompletionClient
from autogen_core.models import ModelInfo

from agents.ats_agent import create_ats_agent, run_ats_agent
from agents.feedback_agent import create_feedback_agent, run_feedback_agent
from agents.internship_agent import create_internship_agent, run_internship_agent

# Allow asyncio.run() inside Streamlit's event loop
nest_asyncio.apply()

load_dotenv()


def build_model_client(api_key: str) -> OpenAIChatCompletionClient:
    """
    Build an OpenRouter-backed model client using the OpenAI-compatible API.
    Uses meta-llama/llama-3.3-70b-instruct:free (free tier on OpenRouter).
    """
    return OpenAIChatCompletionClient(
        model="arcee-ai/trinity-large-preview:free",
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
        model_info=ModelInfo(
            vision=False,
            function_calling=True,
            json_output=False,
            family="unknown",
            structured_output=False,
        ),
    )


async def _run_pipeline(
    resume_text: str,
    location: str,
    api_key: str,
    job_description: str = "",
) -> tuple[str, str, str]:
    """
    Internal async pipeline.
    ATS + Internship run in parallel; Feedback runs after ATS.

    Returns:
        (ats_result, feedback_result, internship_result)
    """
    model_client = build_model_client(api_key)

    try:
        # Run ATS and Internship agents in parallel
        ats_agent = create_ats_agent(model_client)
        internship_agent = create_internship_agent(model_client)

        ats_result, internship_result = await asyncio.gather(
            run_ats_agent(ats_agent, resume_text, job_description),
            run_internship_agent(internship_agent, resume_text, location),
        )

        # Feedback depends on ATS result — runs after
        feedback_agent = create_feedback_agent(model_client)
        feedback_result = await run_feedback_agent(
            feedback_agent, resume_text, ats_result
        )

    finally:
        await model_client.close()

    return ats_result, feedback_result, internship_result


def run_all_agents(
    resume_text: str,
    location: str,
    api_key: str,
    job_description: str = "",
) -> tuple[str, str, str]:
    """Synchronous wrapper — runs all 3 agents and returns all results at once."""
    return asyncio.get_event_loop().run_until_complete(
        _run_pipeline(resume_text, location, api_key, job_description)
    )


# ── Individual per-agent sync wrappers (for progressive Streamlit UI) ─────────

def run_ats_only(
    resume_text: str,
    api_key: str,
    job_description: str = "",
) -> tuple[str, object]:
    """
    Run only the ATS Scorer.
    Returns (ats_result, model_client) so the client can be reused.
    """
    async def _run():
        client = build_model_client(api_key)
        agent = create_ats_agent(client)
        result = await run_ats_agent(agent, resume_text, job_description)
        return result, client

    return asyncio.get_event_loop().run_until_complete(_run())


def run_feedback_only(
    resume_text: str,
    ats_result: str,
    model_client: object,
) -> str:
    """Run only the Feedback Advisor, reusing an existing model_client."""
    async def _run():
        agent = create_feedback_agent(model_client)
        return await run_feedback_agent(agent, resume_text, ats_result)

    return asyncio.get_event_loop().run_until_complete(_run())


def run_internships_only(
    resume_text: str,
    location: str,
    model_client: object,
) -> str:
    """
    Run only the Internship Advisor, reusing an existing model_client.
    Closes the model_client when done.
    """
    async def _run():
        try:
            agent = create_internship_agent(model_client)
            return await run_internship_agent(agent, resume_text, location)
        finally:
            await model_client.close()

    return asyncio.get_event_loop().run_until_complete(_run())
