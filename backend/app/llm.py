import asyncio
import json
import os
import re

from fastapi import HTTPException, status
from google import genai
from google.genai import types

from app.config import settings

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")
_client = genai.Client(api_key=settings.gemini_api_key)
_FENCE_RE = re.compile(r"^\x60\x60\x60(?:json)?\s*|\s*\x60\x60\x60$", re.MULTILINE)


def _strip_code_fences(text: str) -> str:
    return _FENCE_RE.sub("", text.strip()).strip()


async def call_llm_json(
    prompt: str,
    temperature: float,
    max_tokens: int = 2000,
    thinking_level: types.ThinkingLevel = types.ThinkingLevel.LOW,
) -> dict:
    """Try the primary model, then available alternatives on transient failures."""
    last_error: Exception | None = None
    models = list(dict.fromkeys([
        MODEL,
        *[m.strip() for m in os.getenv(
            "GEMINI_FALLBACK_MODELS", "gemini-3.5-flash-lite,gemini-2.5-flash"
        ).split(",") if m.strip()],
    ]))
    for attempt, model in enumerate(models):
        if attempt:
            await asyncio.sleep(min(2 ** attempt, 4))
        try:
            thinking = (
                types.ThinkingConfig(thinking_budget=0)
                if model.startswith("gemini-2.5-flash")
                else types.ThinkingConfig(thinking_level=thinking_level)
            )
            print(f"call_llm_json using model={model}", flush=True)
            response = await _client.aio.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=temperature,
                    max_output_tokens=max_tokens,
                    response_mime_type="application/json",
                    thinking_config=thinking,
                    http_options=types.HttpOptions(timeout=15000),
                ),
            )
            if not response.text:
                raise ValueError("Empty response from model")
            result = json.loads(_strip_code_fences(response.text))
            if not isinstance(result, dict):
                raise ValueError("Expected JSON object")
            return result
        except Exception as exc:
            last_error = exc
            code = getattr(exc, "code", None)
            print(f"call_llm_json model={model} failed: {exc!r}", flush=True)
            if code in (401, 403):
                break

    raise HTTPException(
        status_code=status.HTTP_502_BAD_GATEWAY,
        detail="The AI service is temporarily unavailable. Please try again.",
    ) from last_error
