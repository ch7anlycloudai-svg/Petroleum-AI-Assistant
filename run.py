"""
Petroleum AI Assistant — Development entry point.

Usage:
    python run.py
"""

import webbrowser
import threading
from backend.app import create_app

app = create_app()


def open_browser():
    """Open the app in the default browser after a short delay."""
    import time
    time.sleep(1.5)
    webbrowser.open("http://127.0.0.1:5050")


if __name__ == "__main__":
    # Auto-open browser
    threading.Thread(target=open_browser, daemon=True).start()

    print("\n  Opening http://127.0.0.1:5050 in your browser...\n")
    app.run(host="127.0.0.1", port=5050, debug=False)
