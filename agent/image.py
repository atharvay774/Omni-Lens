# agent/image.py
"""
Image loading and base64 encoding module.

Provides two public functions:
    load_from_path  - Load an image from a file path on disk
    load_from_bytes - Load an image from raw bytes (Streamlit uploader)

Both return (base64_string, media_type) so the rest of the agent
doesn't need to know which source was used.

Groq API limits:
    - Maximum base64 image size: 4MB
    - Maximum resolution: 33 megapixels
    - Maximum images per request: 5
"""

import base64
from pathlib import Path

# Map file extensions to MIME types.
# The API needs to know what kind of image it is receiving.
SUPPORTED_FORMATS = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".gif": "image/gif",
}

# Maximum image size in bytes (4MB) after base64 encoding
MAX_IMAGE_SIZE_BYTES = 4 * 1024 * 1024  # 4MB


def load_from_path(image_path: str) -> tuple[str, str]:
    """
    Load an image from a file path on disk.

    Args:
        image_path: Path to the image file.

    Returns:
        A tuple of (base64_string, media_type).

    Raises:
        FileNotFoundError: If the file doesn't exist.
        ValueError: If the format is unsupported or the file is too large.
    """
    path = Path(image_path)

    if not path.exists():
        raise FileNotFoundError(f"Image not found: '{image_path}'")

    media_type = SUPPORTED_FORMATS.get(path.suffix.lower())
    if not media_type:
        raise ValueError(
            f"Unsupported format: '{path.suffix}'. "
            f"Supported formats: {list(SUPPORTED_FORMATS.keys())}"
        )

    with open(path, "rb") as f:
        image_bytes = f.read()

    base64_str = _encode(image_bytes)
    _validate_size(base64_str)

    return base64_str, media_type


def load_from_bytes(image_bytes: bytes, filename: str) -> tuple[str, str]:
    """
    Load an image from raw bytes.

    Args:
        image_bytes: Raw image bytes (from Streamlit's uploaded_file.getvalue()).
        filename: Original filename (used to determine format).

    Returns:
        A tuple of (base64_string, media_type).

    Raises:
        ValueError: If the format is unsupported or the file is too large.
    """
    suffix = Path(filename).suffix.lower()
    media_type = SUPPORTED_FORMATS.get(suffix)

    if not media_type:
        raise ValueError(
            f"Unsupported format: '{suffix}'. "
            f"Supported formats: {list(SUPPORTED_FORMATS.keys())}"
        )

    base64_str = _encode(image_bytes)
    _validate_size(base64_str)

    return base64_str, media_type


def _encode(image_bytes: bytes) -> str:
    """Convert raw bytes to a base64 string."""
    return base64.b64encode(image_bytes).decode("utf-8")


def _validate_size(base64_str: str) -> None:
    """
    Validate that the base64-encoded image is within API limits.

    Raises:
        ValueError: If the image exceeds the 4MB limit.
    """
    size_bytes = len(base64_str.encode("utf-8"))
    if size_bytes > MAX_IMAGE_SIZE_BYTES:
        size_mb = size_bytes / (1024 * 1024)
        raise ValueError(
            f"Image too large: {size_mb:.1f}MB (base64). "
            f"Groq API limit is 4MB. "
            f"Try compressing the image or using a lower resolution."
        )
