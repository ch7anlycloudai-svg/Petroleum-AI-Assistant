"""File upload routes — upload and delete user files."""

from flask import Blueprint, request, jsonify

from database.models import db, Session, UploadedFile
from utils.file_processor import allowed_file, save_uploaded_file, cleanup_files
from backend.config import Config

upload_bp = Blueprint("upload", __name__, url_prefix="/api")


@upload_bp.route("/upload", methods=["POST"])
def upload_file():
    """Accept a file upload and associate it with a session."""
    session_id = request.form.get("session_id")
    if not session_id:
        return jsonify({"error": "session_id required"}), 400

    session = db.session.get(Session, session_id)
    if not session:
        return jsonify({"error": "Session not found"}), 404

    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    if not allowed_file(file.filename, Config.ALLOWED_EXTENSIONS):
        allowed = ", ".join(sorted(Config.ALLOWED_EXTENSIONS))
        return jsonify({"error": f"File type not allowed. Supported: {allowed}"}), 400

    stored_name, file_type, file_size = save_uploaded_file(file, Config.UPLOAD_FOLDER)

    uploaded = UploadedFile(
        session_id=session_id,
        original_name=file.filename,
        stored_name=stored_name,
        file_type=file_type,
        file_size=file_size,
    )
    db.session.add(uploaded)
    db.session.commit()

    return jsonify({
        "file_id": uploaded.id,
        "original_name": file.filename,
        "file_type": file_type,
        "file_size": file_size,
    })


@upload_bp.route("/upload/<int:file_id>", methods=["DELETE"])
def delete_file(file_id):
    """Delete a single uploaded file by its ID."""
    uploaded = db.session.get(UploadedFile, file_id)
    if not uploaded:
        return jsonify({"error": "File not found"}), 404

    cleanup_files(Config.UPLOAD_FOLDER, [uploaded.stored_name])
    db.session.delete(uploaded)
    db.session.commit()
    return jsonify({"status": "deleted"})
