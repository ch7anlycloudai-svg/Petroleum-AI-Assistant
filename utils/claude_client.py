"""Claude API client — sends queries and parses structured JSON responses."""

import json
import anthropic
from utils.prompt_builder import SYSTEM_PROMPT, build_messages


def _empty_response(answer, is_error=False):
    """Return a response dict with the required keys."""
    resp = {
        "answer": answer,
        "sources_used": [],
        "issues_detected": [],
        "recommendations": [],
    }
    if is_error:
        resp["error"] = True
    return resp


def _parse_response_text(raw_text):
    """
    Try to parse Claude's output as JSON.
    Falls back to wrapping plain text if parsing fails.
    """
    text = raw_text.strip()

    # Strip markdown code fences that Claude sometimes adds
    if text.startswith("```"):
        text = text.split("\n", 1)[1]
        if text.endswith("```"):
            text = text[:-3].strip()

    try:
        result = json.loads(text)
        result.setdefault("answer", raw_text)
        result.setdefault("sources_used", [])
        result.setdefault("issues_detected", [])
        result.setdefault("recommendations", [])
        return result
    except json.JSONDecodeError:
        return _empty_response(raw_text)


def query_claude(api_key, user_query, file_contents=None, reference_excerpts=None):
    """
    Send a query to the Claude API and return a structured response dict.

    Parameters
    ----------
    api_key : str
        Anthropic API key.
    user_query : str
        The user's question.
    file_contents : list[dict] | None
        Extracted file data (text / images).
    reference_excerpts : list[dict] | None
        Relevant reference book excerpts.

    Returns
    -------
    dict  with keys: answer, sources_used, issues_detected, recommendations
    """
    client = anthropic.Anthropic(api_key=api_key)
    messages = build_messages(user_query, file_contents, reference_excerpts)

    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            messages=messages,
        )
        return _parse_response_text(response.content[0].text)

    except anthropic.APIError as e:
        return _empty_response(f"API Error: {e}", is_error=True)
    except Exception as e:
        return _empty_response(f"An unexpected error occurred: {e}", is_error=True)
