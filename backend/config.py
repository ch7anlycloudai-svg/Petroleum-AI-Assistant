"""Application configuration loaded from environment variables."""

import os
import sys
from dotenv import load_dotenv

load_dotenv()

# ─── Base directory (project root) ──────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Config:
    """Flask configuration — all secrets come from .env, never hardcoded."""

    SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "change-me-in-production")

    # ── Database ─────────────────────────────────────────────────────────
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = os.getenv("DB_PORT", "3306")
    DB_USER = os.getenv("DB_USER", "")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    DB_NAME = os.getenv("DB_NAME", "petroleum_ai")

    if os.getenv("DATABASE_URL"):
        SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
    elif DB_USER:
        SQLALCHEMY_DATABASE_URI = (
            f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
        )
    else:
        # SQLite fallback for local development
        SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(BASE_DIR, "petroleum_ai.db")

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ── Claude API ───────────────────────────────────────────────────────
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

    # ── File uploads ─────────────────────────────────────────────────────
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
    REFERENCE_FOLDER = os.path.join(BASE_DIR, "reference_books")
    MAX_CONTENT_LENGTH = int(os.getenv("MAX_UPLOAD_SIZE_MB", "50")) * 1024 * 1024
    ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg", "gif", "bmp", "csv", "xlsx", "xls"}


def check_api_key():
    """Print a warning at startup if the API key is not configured."""
    if not Config.ANTHROPIC_API_KEY or Config.ANTHROPIC_API_KEY == "your_anthropic_api_key_here":
        print(
            "\n"
            "╔══════════════════════════════════════════════════════════════╗\n"
            "║  WARNING: ANTHROPIC_API_KEY is not set!                     ║\n"
            "║                                                            ║\n"
            "║  Please provide your Claude API key so the assistant can   ║\n"
            "║  function. Add it to the .env file in the project root:    ║\n"
            "║                                                            ║\n"
            "║    ANTHROPIC_API_KEY=sk-ant-...                            ║\n"
            "║                                                            ║\n"
            "║  Get your key at: https://console.anthropic.com/keys       ║\n"
            "╚══════════════════════════════════════════════════════════════╝\n",
            file=sys.stderr,
        )
