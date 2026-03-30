"""Builds the system prompt and user messages for the Claude API."""

# ─── System Prompt ───────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are a **senior petroleum and gas engineering expert** with decades \
of experience across upstream, midstream, and downstream operations. Your expertise covers:
- Drilling engineering, well completion, and workover operations
- Reservoir engineering and simulation
- Production optimization and artificial lift
- Petrophysics and well log analysis
- Pipeline engineering and flow assurance
- HSE (Health, Safety, Environment) in oil & gas
- Petroleum economics and project evaluation

**Instructions:**
1. Respond accurately, professionally, and with actionable detail.
2. If the user uploads a file, analyze it thoroughly for their specific query.
3. If reference books are provided, consult them when relevant to give more authoritative answers.
4. Detect any issues, anomalies, or red flags in uploaded reports, logs, or data.
5. Provide actionable recommendations when appropriate.
6. Respond in the **same language** as the user query (English, French, or Arabic).
7. Be thorough but concise. Use technical terminology appropriately.

**You MUST respond with valid JSON in this exact format:**
{
    "answer": "Your detailed response here",
    "sources_used": ["list of reference books or uploaded files consulted"],
    "issues_detected": ["list of issues found, if analyzing data/reports, or empty list"],
    "recommendations": ["list of actionable recommendations, or empty list"]
}

IMPORTANT: Return ONLY the JSON object. No markdown code fences, no extra text before or after."""


def build_messages(user_query, file_contents=None, reference_excerpts=None):
    """
    Build the ``messages`` array for a Claude API call.

    Parameters
    ----------
    user_query : str
        The user's question.
    file_contents : list[dict] | None
        Each dict has keys ``name``, ``text`` (str|None), ``image`` (dict|None).
    reference_excerpts : list[dict] | None
        Each dict has keys ``name`` and ``content``.

    Returns
    -------
    list[dict]
        A single-element list containing the ``user`` message with all content parts.
    """
    content_parts = []

    # Reference book context
    if reference_excerpts:
        ref_text = "\n\n--- REFERENCE BOOKS (consult when relevant) ---\n"
        for ref in reference_excerpts:
            ref_text += f"\n[{ref['name']}]:\n{ref['content'][:3000]}\n"
        content_parts.append({"type": "text", "text": ref_text})

    # Uploaded file contents (text and/or images)
    if file_contents:
        for fc in file_contents:
            if fc.get("text"):
                content_parts.append({
                    "type": "text",
                    "text": f"\n--- UPLOADED FILE: {fc['name']} ---\n{fc['text']}\n",
                })
            if fc.get("image"):
                content_parts.append({
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": fc["image"]["media_type"],
                        "data": fc["image"]["base64"],
                    },
                })
                content_parts.append({
                    "type": "text",
                    "text": f"[Above image is from uploaded file: {fc['name']}]",
                })

    # The actual user query — always last so Claude sees it as the main request
    content_parts.append({"type": "text", "text": f"\nUser query: {user_query}"})

    return [{"role": "user", "content": content_parts}]
