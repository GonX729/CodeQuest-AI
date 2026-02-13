"""
Vercel Serverless Function Entry Point
=======================================
Wraps the FastAPI application for Vercel's Python runtime.
"""

import sys
import os

# Add backend directory to Python path so imports work correctly
backend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'backend')
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

# Set environment to production on Vercel
os.environ.setdefault("APP_ENV", "production")

from app.main import app

# Vercel expects the ASGI app to be named `app`
# The FastAPI instance is already an ASGI application
