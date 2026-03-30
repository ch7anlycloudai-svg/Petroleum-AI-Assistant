"""Page routes — serves the frontend HTML."""

from flask import Blueprint, render_template

pages_bp = Blueprint("pages", __name__)


@pages_bp.route("/")
def index():
    """Serve the main single-page application."""
    return render_template("index.html")
