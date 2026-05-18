# agent/client.py
"""
Groq API client singleton.

Creates a single Groq client instance that is reused across
all modules. This avoids creating multiple connections and
scattering the API key lookup across files.

Usage:
    from agent.client import client, is_client_ready
"""

import os
from groq import Groq
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Read the API key
_api_key = os.environ.get("GROQ_API_KEY", "")
_is_placeholder = (_api_key == "your_groq_api_key_here" or not _api_key.strip())

# Create the client - but do NOT crash on startup if the key is missing.
# Instead, create a flag so the app can show a helpful message.
client = None
if not _is_placeholder:
    try:
        client = Groq(api_key=_api_key)
    except Exception:
        client = None


def is_client_ready() -> bool:
    """Check if the Groq client is properly initialized."""
    return client is not None


def get_setup_message() -> str:
    """Return a helpful setup message if the client is not ready."""
    if _is_placeholder:
        return (
            "GROQ_API_KEY is not configured. "
            "Open the .env file and replace 'your_groq_api_key_here' "
            "with your actual key from https://console.groq.com"
        )
    return "Groq client failed to initialize. Check your API key."
