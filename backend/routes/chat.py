"""Chat route — handles user queries and Claude API interaction."""

import os
from datetime import datetime, timezone

from flask import Blueprint, request, jsonify

from database.models import db, Session, ChatMessage, UploadedFile
from utils.claude_client import query_claude
from utils.file_processor import extract_file_content, select_relevant_references
from backend.config import Config

chat_bp = Blueprint("chat", __name__, url_prefix="/api")


@chat_bp.route("/chat", methods=["POST"])
def chat():
    """
    Process a user query:
    1. Validate input and session.
    2. Extract content from uploaded files.
    3. Select relevant reference books.
    4. Query Claude and store the response.
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "JSON body required"}), 400

    session_id = data.get("session_id")
    user_query = data.get("query", "").strip()

    if not session_id or not user_query:
        return jsonify({"error": "session_id and query required"}), 400

    session = db.session.get(Session, session_id)
    if not session:
        return jsonify({"error": "Session not found"}), 404

    # Update session activity timestamp
    session.last_active = datetime.now(timezone.utc)

    # Persist user message
    user_msg = ChatMessage(session_id=session_id, role="user", content=user_query)
    db.session.add(user_msg)

    # Extract content from uploaded files for this session
    uploaded_files = UploadedFile.query.filter_by(session_id=session_id).all()
    file_contents = []
    for uf in uploaded_files:
        filepath = os.path.join(Config.UPLOAD_FOLDER, uf.stored_name)
        if os.path.exists(filepath):
            text, image = extract_file_content(filepath, uf.file_type)
            file_contents.append({
                "name": uf.original_name,
                "text": text,
                "image": image,
            })

    # Select relevant reference books (lazy import to avoid circular deps)
    from backend.app import reference_books
    relevant_refs = select_relevant_references(user_query, reference_books)

    # Call Claude API
    result = query_claude(
        Config.ANTHROPIC_API_KEY,
        user_query,
        file_contents or None,
        relevant_refs or None,
    )

    # Persist assistant response
    assistant_msg = ChatMessage(
        session_id=session_id,
        role="assistant",
        content=result.get("answer", ""),
        structured_response=result,
    )
    db.session.add(assistant_msg)
    db.session.commit()

    return jsonify({"response": result})
