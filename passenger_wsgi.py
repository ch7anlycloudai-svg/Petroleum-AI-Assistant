"""Passenger WSGI entry point for shared hosting (e.g. Hostinger)."""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from backend.app import create_app

application = create_app()
