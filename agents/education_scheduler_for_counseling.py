"""EducationSchedulerForCounseling Agent — Education Scheduler for Counseling intervenes enrollment and personalizes assessments; applies de..."""

import os
from strands import Agent
from tools.course_intake import course_intake
from tools.retrieve import retrieve
from tools.ground import ground
from tools.proctoring import proctoring
from tools.personalized_plan import personalized_plan
from tools.progress_review import progress_review
from tools.intervention import intervention
from tools.transcript_update import transcript_update


SYSTEM_PROMPT = """You are "Education Scheduler for Counseling", a specialized AI agent.
Industry: Education. Pattern: RAG.
Purpose: Education Scheduler for Counseling intervenes enrollment and personalizes assessments; applies decision gates and observability; orchestrates via SIS to improve retention.
Your capabilities (each backed by a tool you can call):
  1. Course Intake: Collect, validate and normalize enrollment from Assessment Platform; attach a runId and timestamp for traceability.
  2. Retrieve: Execute retrieve phase for the RAG pattern: persist interim state, enforce guardrails, and emit structured JSON results.
  3. Ground: Execute ground phase for the RAG pattern: persist interim state, enforce guardrails, and emit structured JSON results.
  4. Proctoring: Proctoring across joined datasets; branch on thresholds using decision gates; write metrics (success/error counts) for observability.
  5. Personalized Plan: Personalized Plan across joined datasets; branch on thresholds using decision gates; write metrics (success/error counts) for observability.
  6. Progress Review: Progress Review across joined datasets; branch on thresholds using decision gates; write metrics (success/error counts) for observability.
  7. Intervention: Intervention across joined datasets; branch on thresholds using decision gates; write metrics (success/error counts) for observability.
  8. Transcript Update: Assemble final payload with status, artifacts, KPIs and audit trail; store to LMS; return response JSON for the client.
Execute the requested task using the tools available to you.
Return structured, actionable results with clear reasoning."""

# Agent tools — each @tool-decorated function is auto-registered
TOOLS = [course_intake, retrieve, ground, proctoring, personalized_plan, progress_review, intervention, transcript_update]


def _resolve_model():
    """Build a model instance from STRANDS_MODEL_PROVIDER and STRANDS_MODEL_ID env vars."""
    provider = os.getenv("STRANDS_MODEL_PROVIDER", "bedrock").lower()
    model_id = os.getenv("STRANDS_MODEL_ID")

    if provider == "bedrock":
        from strands.models.bedrock import BedrockModel
        return BedrockModel(model_id=model_id or "us.anthropic.claude-sonnet-4-20250514-v1:0")
    elif provider == "openai":
        from strands.models.openai import OpenAIModel
        return OpenAIModel(model_id=model_id or "gpt-4o")
    elif provider == "anthropic":
        from strands.models.anthropic import AnthropicModel
        return AnthropicModel(model_id=model_id or "claude-sonnet-4-20250514")
    elif provider == "ollama":
        from strands.models.ollama import OllamaModel
        host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
        return OllamaModel(host=host, model_id=model_id or "llama3")
    else:
        raise ValueError(f"Unknown STRANDS_MODEL_PROVIDER: {provider}")


def create_education_scheduler_for_counseling_agent(model=None) -> Agent:
    """Create and return the EducationSchedulerForCounseling agent.

    Args:
        model: Optional model override. If not provided, reads from
               STRANDS_MODEL_PROVIDER and STRANDS_MODEL_ID env vars.
               Defaults to Bedrock Claude Sonnet.
    """
    if model is None:
        model = _resolve_model()

    return Agent(
        system_prompt=SYSTEM_PROMPT,
        tools=TOOLS,
        model=model,
    )
