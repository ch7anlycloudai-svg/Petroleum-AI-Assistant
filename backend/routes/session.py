"""Session management routes — create, read history, delete."""

import uuid
from flask import Blueprint, jsonify

from database.models import db, Session, ChatMessage, UploadedFile
from utils.file_processor import cleanup_files
from backend.config import Config

session_bp = Blueprint("session", __name__, url_prefix="/api")


@session_bp.route("/session", methods=["POST"])
def create_session():
    """Create a new chat session and return its ID."""
    session_id = uuid.uuid4().hex
    session = Session(id=session_id)
    db.session.add(session)
    db.session.commit()
    return jsonify({"session_id": session_id})


@session_bp.route("/session/<session_id>/history", methods=["GET"])
def get_history(session_id):
    """Return the full message history for a session."""
    session = db.session.get(Session, session_id)
    if not session:
        return jsonify({"error": "Session not found"}), 404

    messages = (
        ChatMessage.query
        .filter_by(session_id=session_id)
        .order_by(ChatMessage.created_at)
        .all()
    )

    return jsonify({
        "messages": [
            {
                "role": m.role,
                "content": m.content,
                "structured_response": m.structured_response,
                "created_at": m.created_at.isoformat(),
            }
            for m in messages
        ]
    })


@session_bp.route("/session/<session_id>", methods=["DELETE"])
def delete_session(session_id):
    """Delete a session and all its associated files and messages."""
    session = db.session.get(Session, session_id)
    if not session:
        return jsonify({"error": "Session not found"}), 404

    # Clean up uploaded files from disk
    files = UploadedFile.query.filter_by(session_id=session_id).all()
    cleanup_files(Config.UPLOAD_FOLDER, [f.stored_name for f in files])

    db.session.delete(session)
    db.session.commit()
    return jsonify({"status": "deleted"})
