"""Report download routes — PDF and Excel exports."""

from flask import Blueprint, request, jsonify, send_file

from database.models import db, Session, ChatMessage
from utils.report_generator import generate_pdf_report, generate_excel_report

report_bp = Blueprint("report", __name__, url_prefix="/api")


@report_bp.route("/report/<session_id>", methods=["GET"])
def download_report(session_id):
    """Generate and download a report in PDF or Excel format."""
    fmt = request.args.get("format", "pdf")

    session = db.session.get(Session, session_id)
    if not session:
        return jsonify({"error": "Session not found"}), 404

    messages = (
        ChatMessage.query
        .filter_by(session_id=session_id)
        .order_by(ChatMessage.created_at)
        .all()
    )

    if not messages:
        return jsonify({"error": "No messages in session"}), 404

    if fmt == "excel":
        filepath = generate_excel_report(session_id, messages)
        mimetype = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        download_name = f"petroleum_ai_report_{session_id[:8]}.xlsx"
    else:
        filepath = generate_pdf_report(session_id, messages)
        mimetype = "application/pdf"
        download_name = f"petroleum_ai_report_{session_id[:8]}.pdf"

    return send_file(filepath, mimetype=mimetype, as_attachment=True, download_name=download_name)
