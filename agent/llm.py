# agent/llm.py
"""
LLM API caller and JSON response parser.

Sends the multimodal message list to Llama 4 Scout via Groq
and returns the parsed JSON response as a Python dict.

Features:
- Auto-recovery: extracts failed_generation from Groq 400 errors and fixes math expressions
- Automatic retry with corrected prompt on JSON validation failures
- Safe math expression evaluation (no eval() used)
- Fallback error handling with structured error dicts

Usage:
    from agent.llm import call_and_parse
    result = call_and_parse(messages)
"""

import json
import re
from agent.client import client, is_client_ready, get_setup_message
from agent.prompt import build_retry_messages

# Default model configuration
DEFAULT_MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"
DEFAULT_TEMPERATURE = 0.2
DEFAULT_MAX_TOKENS = 1024
MAX_RETRIES = 1


def _safe_eval_math(expression: str) -> str:
    """
    Safely evaluate a simple math expression containing only numbers
    and +, -, *, / operators. No eval() is used.

    Args:
        expression: A string like "18386 + 151" or "100 * 0.18"

    Returns:
        The computed result as a string, or the original expression if
        it cannot be safely evaluated.
    """
    # Only allow digits, decimal points, spaces, and basic math operators
    if not re.match(r'^[\d\s\+\-\*\/\.]+$', expression):
        return expression

    try:
        # Split into tokens and compute step by step
        # This is safe because we already validated the characters
        tokens = expression.strip().split()

        # Must be alternating: number, operator, number, operator, number...
        if len(tokens) < 3 or len(tokens) % 2 == 0:
            return expression

        result = float(tokens[0])
        i = 1
        while i < len(tokens) - 1:
            op = tokens[i]
            num = float(tokens[i + 1])
            if op == '+':
                result += num
            elif op == '-':
                result -= num
            elif op == '*':
                result *= num
            elif op == '/':
                if num == 0:
                    return expression
                result /= num
            else:
                return expression
            i += 2

        # Return int if the result is a whole number, else float
        if result == int(result):
            return str(int(result))
        return str(result)

    except (ValueError, IndexError, ZeroDivisionError):
        return expression


def _try_fix_and_parse(raw_text: str) -> dict | None:
    """
    Attempt to fix common JSON issues in raw text and parse it.

    Handles:
    - Mathematical expressions like "18386 + 151" -> computed to 18537
    - Trailing commas before } or ]
    - Extra whitespace

    Args:
        raw_text: The raw text to attempt to parse.

    Returns:
        Parsed dict if successful, None otherwise.
    """
    if not raw_text or not raw_text.strip():
        return None

    text = raw_text.strip()

    # Try direct parse first
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Fix math expressions in JSON values.
    # Pattern: after a colon and optional space, find number op number patterns
    # Example: "total": 18386 + 151  ->  "total": 18537
    def replace_math(match):
        return _safe_eval_math(match.group(0))

    # Match: number (operator number)+ after a colon
    text = re.sub(
        r'(?<=: )(\d+(?:\.\d+)?(?:\s*[+\-*/]\s*\d+(?:\.\d+)?)+)',
        replace_math,
        text
    )

    # Fix trailing commas before } or ]
    text = re.sub(r',\s*([}\]])', r'\1', text)

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return None


def _extract_failed_generation(error: Exception) -> str:
    """
    Extract the 'failed_generation' field from a Groq API 400 error.

    When Groq's JSON mode rejects the output, the error body contains
    the model's attempted output in the 'failed_generation' field.
    We can extract it, fix the math expressions, and return valid JSON.

    Args:
        error: The exception from the Groq API call.

    Returns:
        The failed_generation string if found, else empty string.
    """
    try:
        error_body = error.response.json() if hasattr(error, 'response') else {}
        failed = error_body.get("error", {}).get("failed_generation", "")
        if failed:
            return failed
    except Exception:
        pass

    # Fallback: try to parse from the error string
    error_str = str(error)
    if "failed_generation" in error_str:
        # Try to find the JSON-like content between the markers
        # The Groq error format: 'failed_generation': '...'
        try:
            # Use regex to extract the value
            match = re.search(r"'failed_generation':\s*'(.*?)'", error_str, re.DOTALL)
            if match:
                return match.group(1)
        except Exception:
            pass

    return ""


def call_and_parse(
    messages: list[dict],
    model: str = DEFAULT_MODEL,
    temperature: float = DEFAULT_TEMPERATURE,
    max_tokens: int = DEFAULT_MAX_TOKENS,
    _retry_count: int = 0,
) -> dict:
    """
    Send the multimodal messages to Llama 4 Scout via Groq.
    Parse the JSON response and return it as a Python dict.

    Handles three failure scenarios:
    1. Model returns valid JSON -> parse and return it
    2. Model returns almost-valid JSON (math expressions) -> fix and return it
    3. Groq API rejects the JSON (400 error) -> extract failed_generation,
       fix it, and if that fails, retry with corrected prompt

    Args:
        messages: List of message dicts from build_messages().
        model: Model identifier (default: Llama 4 Scout).
        temperature: Sampling temperature (0.0-1.0). Lower = more precise.
        max_tokens: Maximum tokens in the response.
        _retry_count: Internal retry counter (don't set manually).

    Returns:
        A Python dict. Either the parsed JSON from the model,
        or an error dict with keys: "error", "detail", "raw_output".
    """
    # Check if the client is properly initialized
    if not is_client_ready():
        return {
            "error": "Groq API client not configured",
            "detail": get_setup_message(),
            "raw_output": None,
        }

    try:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            response_format={"type": "json_object"},
            temperature=temperature,
            max_tokens=max_tokens,
        )

        raw = response.choices[0].message.content

        # Try direct JSON parse
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            # Try fixing common issues (math expressions, trailing commas)
            fixed = _try_fix_and_parse(raw)
            if fixed is not None:
                return fixed

            return {
                "error": "Model returned invalid JSON",
                "detail": "Could not parse the model's response as JSON",
                "raw_output": raw,
            }

    except Exception as api_error:
        error_str = str(api_error)

        # Check if this is a JSON validation error from Groq (400 error)
        is_json_error = (
            "json_validate_failed" in error_str
            or "Failed to generate JSON" in error_str
        )

        if is_json_error:
            # Step 1: Try to extract failed_generation and fix it
            failed_output = _extract_failed_generation(api_error)

            if failed_output:
                fixed = _try_fix_and_parse(failed_output)
                if fixed is not None:
                    return fixed

            # Step 2: Retry with corrected prompt (if retries remaining)
            if _retry_count < MAX_RETRIES:
                # Extract original image data from the messages
                instruction = ""
                context = ""
                base64_image = ""
                media_type = ""

                for msg in messages:
                    if msg.get("role") == "user":
                        content = msg.get("content", [])
                        if isinstance(content, list):
                            for item in content:
                                if item.get("type") == "text":
                                    instruction = item.get("text", "")
                                elif item.get("type") == "image_url":
                                    url = item.get("image_url", {}).get("url", "")
                                    if url.startswith("data:"):
                                        parts = url.split(";base64,", 1)
                                        media_type = parts[0].replace("data:", "")
                                        if len(parts) > 1:
                                            base64_image = parts[1]

                if base64_image and instruction:
                    retry_messages = build_retry_messages(
                        base64_image=base64_image,
                        media_type=media_type,
                        instruction=instruction,
                        context=context,
                    )
                    return call_and_parse(
                        messages=retry_messages,
                        model=model,
                        temperature=temperature,
                        max_tokens=max_tokens,
                        _retry_count=_retry_count + 1,
                    )

        # Generic API error (auth, rate limit, network, etc.)
        return {
            "error": "API request failed",
            "detail": error_str[:500],  # Truncate very long error messages
            "raw_output": None,
        }
