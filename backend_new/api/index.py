"""Vercel Serverless Function entry point for FastAPI application."""
import sys
from pathlib import Path

# Add parent directory to Python path to import app module
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from app.main import app as fastapi_app

# Export the FastAPI app for Vercel (must be named 'app')
app = fastapi_app
