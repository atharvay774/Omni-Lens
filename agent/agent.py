# agent/agent.py
"""
High-level orchestrator for the Multimodal AI Agent.

This is the only file that imports from all other modules.
It sequences the calls and exposes clean entry points to the outside world.

Usage:
    from agent.agent import run_from_bytes, run_from_path

    # From Streamlit UI (bytes):
    result = run_from_bytes(image_bytes, filename, instruction, context)

    # From script (file path):
    result = run_from_path("/path/to/image.jpg", "What's in this image?")
"""

from agent.image import load_from_path, load_from_bytes
from agent.prompt import build_messages
from agent.llm import call_and_parse


def run_from_path(
    image_path: str,
    instruction: str,
    context: str = "",
) -> dict:
    """
    Run the agent with an image file path.

    Use this for scripts, tests, and programmatic use.

    Args:
        image_path: Path to the image file on disk.
        instruction: The user's question or instruction about the image.
        context: Optional additional context.

    Returns:
        A Python dict with the agent's structured response.
    """
    base64_image, media_type = load_from_path(image_path)
    messages = build_messages(base64_image, media_type, instruction, context)
    return call_and_parse(messages)


def run_from_bytes(
    image_bytes: bytes,
    filename: str,
    instruction: str,
    context: str = "",
) -> dict:
    """
    Run the agent with raw image bytes.

    Use this from the Streamlit UI - Streamlit gives us bytes,
    not a file path.

    Args:
        image_bytes: Raw image bytes (from uploaded_file.getvalue()).
        filename: Original filename (used to determine format).
        instruction: The user's question or instruction about the image.
        context: Optional additional context.

    Returns:
        A Python dict with the agent's structured response.
    """
    base64_image, media_type = load_from_bytes(image_bytes, filename)
    messages = build_messages(base64_image, media_type, instruction, context)
    return call_and_parse(messages)
