"""File handling utilities — upload, extract content, manage reference books."""

import os
import uuid
import base64

import pandas as pd
from PyPDF2 import PdfReader
from werkzeug.utils import secure_filename


# ─── Upload Helpers ──────────────────────────────────────────────────────────

def allowed_file(filename, allowed_extensions):
    """Return True if the filename has an allowed extension."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed_extensions


def save_uploaded_file(file, upload_folder):
    """
    Save an uploaded file with a UUID-based name.

    Returns
    -------
    tuple (stored_name, file_type, file_size)
    """
    original = secure_filename(file.filename)
    ext = original.rsplit(".", 1)[1].lower() if "." in original else ""
    stored_name = f"{uuid.uuid4().hex}.{ext}"
    path = os.path.join(upload_folder, stored_name)
    file.save(path)
    return stored_name, ext, os.path.getsize(path)


def cleanup_files(upload_folder, stored_names):
    """Delete a list of stored files from the upload folder."""
    for name in stored_names:
        path = os.path.join(upload_folder, name)
        if os.path.exists(path):
            try:
                os.remove(path)
            except OSError:
                pass


# ─── Content Extraction ──────────────────────────────────────────────────────

_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "bmp"}

_MIME_TYPES = {
    "png": "image/png",
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "gif": "image/gif",
    "bmp": "image/bmp",
}


def extract_file_content(filepath, ext):
    """
    Extract content from a supported file.

    Returns
    -------
    tuple (text_content: str | None, image_data: dict | None)
    """
    if ext == "pdf":
        return _extract_pdf(filepath), None
    elif ext in ("csv", "xlsx", "xls"):
        return _extract_tabular(filepath, ext), None
    elif ext in _IMAGE_EXTENSIONS:
        return None, _encode_image(filepath, ext)
    else:
        return "[Unsupported file type]", None


def _extract_pdf(filepath, max_pages=50):
    """Extract text from a PDF file, up to *max_pages* pages."""
    try:
        reader = PdfReader(filepath)
        pages = []
        for i, page in enumerate(reader.pages[:max_pages]):
            text = page.extract_text()
            if text:
                pages.append(f"--- Page {i + 1} ---\n{text}")
        return "\n\n".join(pages)
    except Exception as e:
        return f"[Error reading PDF: {e}]"


def _extract_tabular(filepath, ext):
    """Extract a text summary from a CSV or Excel file."""
    try:
        if ext == "csv":
            df = pd.read_csv(filepath, nrows=500)
        else:
            df = pd.read_excel(filepath, nrows=500)

        parts = [
            f"Shape: {df.shape[0]} rows x {df.shape[1]} columns",
            f"Columns: {', '.join(df.columns.tolist())}",
            f"\nData types:\n{df.dtypes.to_string()}",
            f"\nStatistical summary:\n{df.describe().to_string()}",
            f"\nFirst 20 rows:\n{df.head(20).to_string()}",
        ]

        null_cols = df.columns[df.isnull().any()].tolist()
        if null_cols:
            parts.append(f"\nColumns with missing values: {', '.join(null_cols)}")

        return "\n".join(parts)
    except Exception as e:
        return f"[Error reading file: {e}]"


def _encode_image(filepath, ext):
    """Encode an image to base64 with its MIME type."""
    with open(filepath, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("utf-8")
    return {"base64": b64, "media_type": _MIME_TYPES.get(ext, "image/png")}


# ─── Reference Books ─────────────────────────────────────────────────────────

def load_reference_books(reference_folder, max_chars_per_file=5000):
    """
    Load and index reference PDFs/TXT files from *reference_folder*.

    Returns a list of dicts with keys: name, content, type.
    """
    references = []
    if not os.path.exists(reference_folder):
        return references

    for filename in os.listdir(reference_folder):
        filepath = os.path.join(reference_folder, filename)
        if not os.path.isfile(filepath):
            continue

        ext = filename.rsplit(".", 1)[1].lower() if "." in filename else ""

        if ext == "pdf":
            text = _extract_pdf(filepath, max_pages=20)
            if text and not text.startswith("[Error"):
                references.append({
                    "name": filename,
                    "content": text[:max_chars_per_file],
                    "type": "pdf",
                })

        elif ext == "txt":
            try:
                with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                    text = f.read(max_chars_per_file)
                references.append({
                    "name": filename,
                    "content": text,
                    "type": "txt",
                })
            except Exception:
                pass

    return references


def select_relevant_references(query, reference_books, max_results=5):
    """
    Return reference books relevant to *query* using keyword matching.

    Petroleum-specific keywords (English, French, Arabic) are checked first;
    if the query doesn't touch petroleum topics, an empty list is returned.
    """
    if not reference_books:
        return []

    query_lower = query.lower()

    petroleum_keywords = [
        # English
        "drill", "reservoir", "production", "completion", "well", "log",
        "petrophysic", "seismic", "formation", "mud", "casing", "cement",
        "perforation", "fractur", "stimulation", "injection", "eor", "ior",
        "pipeline", "flow", "pressure", "temperature", "porosity", "permeability",
        "saturation", "api", "gravity", "viscosity", "pvt", "dst", "rft",
        "wireline", "coil", "tubing", "packer", "blowout", "bop", "kick",
        # French
        "forage", "puits", "gisement", "complétion",
        # Arabic
        "حفر", "خزان", "إنتاج", "بئر", "تكملة",
    ]

    if not any(kw in query_lower for kw in petroleum_keywords):
        return []

    # Score each book by word overlap with the query
    query_words = set(query_lower.split())
    scored = []
    for ref in reference_books:
        content_sample = ref["content"][:2000].lower()
        score = sum(1 for w in query_words if len(w) > 3 and w in content_sample)
        scored.append((score, ref))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [ref for _, ref in scored[:max_results]]
