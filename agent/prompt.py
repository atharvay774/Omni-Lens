# agent/prompt.py
"""
System prompt and multimodal message assembly.

The system prompt is the key to dynamic output. It tells the model
to DECIDE the right JSON structure rather than fill a predefined
template. This is what makes the agent truly multimodal and adaptive.

Usage:
    from agent.prompt import build_messages
    messages = build_messages(base64_image, media_type, instruction)
"""

SYSTEM_PROMPT = """You are a multimodal reasoning agent.
You will receive an image and a question or instruction about it.
You may also receive additional context from the user.

Your job:
1. Look at the image carefully
2. Understand what the user is asking
3. Decide what information is most useful to extract
4. Decide what JSON structure best represents your answer for THIS specific image and question

Rules:
- Respond ONLY with a valid JSON object. No explanation, no markdown, no code blocks.
- Choose field names that are clear and self-explanatory
- Use arrays for lists of items
- Use nested objects when grouping related fields makes sense
- CRITICAL: All numeric values must be pre-computed plain numbers. For example, write 18537 NOT "18386 + 151". Write 18 NOT "100 * 0.18". Never put math expressions, formulas, or calculations as JSON values. Always compute the final number first.
- All strings must be properly quoted with double quotes. No trailing commas.
- Be specific and actionable - vague answers are not useful
- If the image is unclear or the question cannot be answered from the image alone, include an "uncertainty" field explaining what is ambiguous
- Always include a brief "summary" field with a one-sentence overview of your answer
"""

# Added on retry to tell the model exactly what went wrong
RETRY_PROMPT = """IMPORTANT REMINDER:
Your previous response was rejected because it contained invalid JSON.
The most common mistake is writing math expressions instead of computed numbers.
For example: "total": 18386 + 151 is WRONG. The correct version is "total": 18537.
Always compute all numbers before writing them.
No trailing commas. No unquoted strings. Output ONLY valid JSON.
"""


def build_messages(
    base64_image: str,
    media_type: str,
    instruction: str,
    context: str = "",
) -> list[dict]:
    """
    Assemble the multimodal message list that gets sent to Llama 4 Scout.

    The user message content is a LIST - this is how multimodal requests work.
    Text and image are separate items in the same list.
    The model receives both and reasons across them jointly.

    Args:
        base64_image: Base64-encoded image string.
        media_type: MIME type of the image (e.g. "image/jpeg").
        instruction: The user's question or instruction about the image.
        context: Optional additional context from the user.

    Returns:
        A list of message dicts ready to send to the Groq API.
    """
    user_text = instruction
    if context.strip():
        user_text += f"\n\nAdditional context from user:\n{context.strip()}"

    return [
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
        },
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": user_text,
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:{media_type};base64,{base64_image}"
                    },
                },
            ],
        },
    ]


def build_retry_messages(
    base64_image: str,
    media_type: str,
    instruction: str,
    context: str = "",
) -> list[dict]:
    """
    Build a retry message list with stronger guidance after a JSON validation failure.

    Args:
        base64_image: Base64-encoded image string.
        media_type: MIME type of the image.
        instruction: The user's original question.
        context: Optional additional context.

    Returns:
        A list of message dicts with retry guidance.
    """
    user_text = instruction
    if context.strip():
        user_text += f"\n\nAdditional context from user:\n{context.strip()}"

    return [
        {
            "role": "system",
            "content": SYSTEM_PROMPT + "\n\n" + RETRY_PROMPT,
        },
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": user_text,
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:{media_type};base64,{base64_image}"
                    },
                },
            ],
        },
    ]
