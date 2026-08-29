"""Isolated Groq SDK communication."""
from __future__ import annotations

import os
from dotenv import load_dotenv

load_dotenv()


class GroqServiceError(RuntimeError):
    """A safe, user-displayable Groq failure."""


def request_json(messages: list[dict[str, str]]) -> str:
    key = os.getenv("GROQ_API_KEY")
    model = os.getenv("GROQ_MODEL")
    if not key:
        raise GroqServiceError("Groq API key is missing. Add GROQ_API_KEY to .env or switch to mock mode.")
    if not model:
        raise GroqServiceError("Groq model is missing. Set GROQ_MODEL in .env.")
    try:
        from groq import Groq
        client = Groq(api_key=key)
        response = client.chat.completions.create(
            model=model, messages=messages, temperature=0.1,
            response_format={"type": "json_object"}, timeout=30,
        )
        return response.choices[0].message.content or ""
    except Exception as exc:
        raise GroqServiceError("Groq diagnosis is temporarily unavailable. Please retry or use mock mode.") from exc
