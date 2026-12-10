import asyncio
import json
import os
import re
import time

from fastapi import HTTPException, status
from google import genai
from google.genai import types

from app.config import settings

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")
_client = genai.Client(api_key=settings.gemini_api_key)
_FENCE_RE = re.compile(r"^\x60\x60\x60(?:json)?\s*|\s*\x60\x60\x60$", re.MULTILINE)


def _strip_code_fences(text: str) -> str:
    return _FENCE_RE.sub("", text.strip()).strip()


_model_cache = []
_model_cache_until = 0.0


async def _available_models():
    global _model_cache, _model_cache_until
    if time.monotonic() < _model_cache_until:
        return _model_cache
    try:
        pager = await _client.aio.models.list(config=types.ListModelsConfig(page_size=100, http_options=types.HttpOptions(timeout=3000)))
        names = []
        async for item in pager:
            name = (item.name or "").removeprefix("models/")
            actions = item.supported_actions or []
            if (name.startswith("gemini-") and "generateContent" in actions
                and "flash" in name and not any(x in name for x in
                    ("image", "audio", "tts", "live", "embedding", "robotics", "2.5"))):
                names.append(name)
        names = sorted(set(names), key=lambda n: ("lite" not in n, "preview" in n, n))
        _model_cache = names
        _model_cache_until = time.monotonic() + 300
        print(f"Available Gemini text models: {names}", flush=True)
        return names
    except Exception as exc:
        print(f"Gemini model discovery failed: {exc!r}", flush=True)
        return []


async def call_llm_json(
    prompt: str,
    temperature: float,
    max_tokens: int = 2000,
    thinking_level: types.ThinkingLevel = types.ThinkingLevel.LOW,
) -> dict:
    """Try the primary model, then available alternatives on transient failures."""
    last_error: Exception | None = None
    model = MODEL
    for attempt in range(2):
        if attempt:
            available = await _available_models()
            model = next((m for m in available if m != MODEL and m.startswith("gemini-3")), MODEL)
            if model == MODEL:
                await asyncio.sleep(1)
        try:
            print(f"call_llm_json using model={model}", flush=True)
            response = await _client.aio.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=temperature,
                    max_output_tokens=max_tokens,
                    response_mime_type="application/json",
                    thinking_config=types.ThinkingConfig(thinking_level=thinking_level),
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
