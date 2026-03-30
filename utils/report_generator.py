"""Generate PDF and Excel reports from chat session data."""

import os
import tempfile

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
import xlsxwriter


# ─── PDF Report ──────────────────────────────────────────────────────────────

def generate_pdf_report(session_id, messages):
    """
    Build a styled PDF report from a list of ChatMessage objects.

    Returns the path to the generated PDF file.
    """
    filepath = os.path.join(tempfile.gettempdir(), f"report_{session_id[:8]}.pdf")
    doc = SimpleDocTemplate(
        filepath, pagesize=A4,
        topMargin=0.75 * inch, bottomMargin=0.75 * inch,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "CustomTitle", parent=styles["Title"],
        fontSize=20, textColor=HexColor("#1a1a2e"), spaceAfter=20,
    )
    heading_style = ParagraphStyle(
        "CustomHeading", parent=styles["Heading2"],
        fontSize=13, textColor=HexColor("#16213e"), spaceBefore=15, spaceAfter=8,
    )
    body_style = ParagraphStyle(
        "CustomBody", parent=styles["Normal"],
        fontSize=10, leading=14, spaceAfter=6,
    )
    issue_style = ParagraphStyle(
        "IssueStyle", parent=styles["Normal"],
        fontSize=10, leading=14, textColor=HexColor("#c0392b"), spaceAfter=4,
    )
    rec_style = ParagraphStyle(
        "RecStyle", parent=styles["Normal"],
        fontSize=10, leading=14, textColor=HexColor("#27ae60"), spaceAfter=4,
    )

    elements = [
        Paragraph("Petroleum AI Assistant - Analysis Report", title_style),
        Spacer(1, 10),
    ]

    exchange_num = 0
    for msg in messages:
        if msg.role == "user":
            exchange_num += 1
            elements.append(Paragraph(f"Query #{exchange_num}", heading_style))
            elements.append(Paragraph(msg.content, body_style))

        elif msg.role == "assistant" and msg.structured_response:
            sr = msg.structured_response
            elements.append(Paragraph("Answer:", heading_style))

            for para in sr.get("answer", msg.content).split("\n"):
                if para.strip():
                    elements.append(Paragraph(para, body_style))

            if sr.get("sources_used"):
                elements.append(Paragraph("Sources Used:", heading_style))
                for s in sr["sources_used"]:
                    elements.append(Paragraph(f"  - {s}", body_style))

            if sr.get("issues_detected"):
                elements.append(Paragraph("Issues Detected:", heading_style))
                for issue in sr["issues_detected"]:
                    elements.append(Paragraph(f"  &#x26A0; {issue}", issue_style))

            if sr.get("recommendations"):
                elements.append(Paragraph("Recommendations:", heading_style))
                for rec in sr["recommendations"]:
                    elements.append(Paragraph(f"  &#x2713; {rec}", rec_style))

            elements.append(Spacer(1, 20))

    doc.build(elements)
    return filepath


# ─── Excel Report ────────────────────────────────────────────────────────────

def generate_excel_report(session_id, messages):
    """
    Build an Excel report from a list of ChatMessage objects.

    Returns the path to the generated .xlsx file.
    """
    filepath = os.path.join(tempfile.gettempdir(), f"report_{session_id[:8]}.xlsx")
    workbook = xlsxwriter.Workbook(filepath)

    # Cell formats
    title_fmt = workbook.add_format({
        "bold": True, "font_size": 16,
        "font_color": "#1a1a2e", "bottom": 2,
    })
    header_fmt = workbook.add_format({
        "bold": True, "font_size": 11,
        "bg_color": "#1a1a2e", "font_color": "white", "border": 1,
    })
    wrap_fmt = workbook.add_format({"text_wrap": True, "valign": "top", "border": 1})
    issue_fmt = workbook.add_format({
        "text_wrap": True, "valign": "top",
        "font_color": "#c0392b", "border": 1,
    })
    rec_fmt = workbook.add_format({
        "text_wrap": True, "valign": "top",
        "font_color": "#27ae60", "border": 1,
    })

    ws = workbook.add_worksheet("Analysis Report")
    ws.set_column("A:A", 8)
    ws.set_column("B:B", 40)
    ws.set_column("C:C", 60)
    ws.set_column("D:D", 30)
    ws.set_column("E:E", 40)
    ws.set_column("F:F", 40)

    ws.merge_range(0, 0, 0, 5, "Petroleum AI Assistant - Analysis Report", title_fmt)

    headers = ["#", "Query", "Answer", "Sources", "Issues Detected", "Recommendations"]
    for col, h in enumerate(headers):
        ws.write(2, col, h, header_fmt)

    row = 3
    exchange_num = 0
    current_query = ""

    for msg in messages:
        if msg.role == "user":
            exchange_num += 1
            current_query = msg.content
        elif msg.role == "assistant" and msg.structured_response:
            sr = msg.structured_response
            ws.write(row, 0, exchange_num, wrap_fmt)
            ws.write(row, 1, current_query, wrap_fmt)
            ws.write(row, 2, sr.get("answer", msg.content), wrap_fmt)
            ws.write(row, 3, "\n".join(sr.get("sources_used", [])), wrap_fmt)
            ws.write(row, 4, "\n".join(sr.get("issues_detected", [])), issue_fmt)
            ws.write(row, 5, "\n".join(sr.get("recommendations", [])), rec_fmt)
            ws.set_row(row, 100)
            row += 1

    workbook.close()
    return filepath
