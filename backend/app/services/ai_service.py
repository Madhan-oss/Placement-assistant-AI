"""
Wraps OpenAI calls for:
  - Core Feature 5: AI Job Summary
  - Core Feature 6: Resume Match Score

Keeps prompt construction + JSON parsing in one place so routes stay thin.
"""
import json
import logging
from flask import current_app
from openai import OpenAI

logger = logging.getLogger(__name__)


def _get_client():
    api_key = current_app.config.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is not set. Add it to your environment before using AI features."
        )
    return OpenAI(api_key=api_key)


def _chat_json(system_prompt: str, user_prompt: str) -> dict:
    client = _get_client()
    model = current_app.config.get("OPENAI_MODEL", "gpt-4o-mini")

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.2,
    )
    raw = response.choices[0].message.content
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        logger.error("OpenAI returned non-JSON content: %s", raw)
        raise RuntimeError("AI service returned an unexpected response format")


def summarize_job(description: str) -> dict:
    """
    Returns: {"summary": str, "skills": [str], "rounds": [str], "important_dates": [str]}
    """
    system_prompt = (
        "You are an assistant that extracts structured information from college "
        "placement job postings. Always respond with valid JSON only, matching "
        "this schema: {\"summary\": string, \"skills\": [string], "
        "\"rounds\": [string], \"important_dates\": [string]}. "
        "Keep the summary to 1-2 sentences. List skills as short keywords. "
        "List selection rounds in order (e.g. OA, Technical Interview, HR Interview). "
        "If information is not present in the text, return an empty list/string for that field — "
        "never invent details that aren't in the source text."
    )
    user_prompt = f"Job description:\n\n{description}"
    return _chat_json(system_prompt, user_prompt)


def match_resume_to_job(resume_text: str, job_description: str) -> dict:
    """
    Returns: {"match_score": int, "missing_skills": [str], "matching_skills": [str], "suggestions": [str]}
    """
    system_prompt = (
        "You are an assistant that compares a candidate's resume against a job "
        "description for a college placement application. Always respond with "
        "valid JSON only, matching this schema: {\"match_score\": integer (0-100), "
        "\"matching_skills\": [string], \"missing_skills\": [string], "
        "\"suggestions\": [string]}. Base the score only on overlap between the "
        "resume content and the job's stated requirements. Suggestions should be "
        "concrete and actionable (e.g. 'Add a project demonstrating AWS usage')."
    )
    user_prompt = (
        f"Resume text:\n\n{resume_text}\n\n---\n\nJob description:\n\n{job_description}"
    )
    return _chat_json(system_prompt, user_prompt)
