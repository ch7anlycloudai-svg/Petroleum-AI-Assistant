"""Flask application factory."""

import os
from flask import Flask
from flask_cors import CORS

from backend.config import Config, check_api_key
from database.models import db
from utils.file_processor import load_reference_books


# Module-level store for preloaded reference books
reference_books = []


def create_app(config_class=Config):
    """
    Create and configure the Flask application.

    This factory:
    1. Loads config from the given class.
    2. Initialises extensions (DB, CORS).
    3. Registers route blueprints.
    4. Preloads reference books.
    5. Warns if the API key is missing.
    """
    app = Flask(
        __name__,
        template_folder=os.path.join(Config.UPLOAD_FOLDER, "..", "frontend", "templates"),
        static_folder=os.path.join(Config.UPLOAD_FOLDER, "..", "frontend", "static"),
    )
    app.config.from_object(config_class)

    # ── Extensions ───────────────────────────────────────────────────────
    CORS(app)
    db.init_app(app)

    # ── Register blueprints ──────────────────────────────────────────────
    from backend.routes.session import session_bp
    from backend.routes.upload import upload_bp
    from backend.routes.chat import chat_bp
    from backend.routes.report import report_bp
    from backend.routes.pages import pages_bp

    app.register_blueprint(pages_bp)
    app.register_blueprint(session_bp)
    app.register_blueprint(upload_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(report_bp)

    # ── Startup tasks ────────────────────────────────────────────────────
    with app.app_context():
        db.create_all()

        global reference_books
        reference_books = load_reference_books(config_class.REFERENCE_FOLDER)
        print(f"Loaded {len(reference_books)} reference books")

    os.makedirs(config_class.UPLOAD_FOLDER, exist_ok=True)

    check_api_key()

    return app
