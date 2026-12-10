import json
import re

from fastapi import HTTPException, status
from google import genai
from google.genai import types

from app.config import settings

MODEL = "gemini-3.5-flash-lite"

_client = genai.Client(api_key=settings.gemini_api_key)

_FENCE_RE = re.compile(r"^```(?:json)?\s*|\s*```$", re.MULTILINE)


def _strip_code_fences(text: str) -> str:
    return _FENCE_RE.sub("", text.strip()).strip()


async def call_llm_json(
    prompt: str,
    temperature: float,
    max_tokens: int = 2000,
    thinking_level: types.ThinkingLevel = types.ThinkingLevel.LOW,
) -> dict:
    """Calls the LLM expecting a JSON-only response. Retries the call once on any
    failure — a bad/non-JSON response, or the API call itself raising (network
    error, timeout, rate limit, auth) — then raises a 502 with a user-readable
    message instead of letting the raw exception surface as a 500.

    thinking_level is the main latency knob. gemini-3.6-flash defaults to MEDIUM
    thinking, which adds seconds of hidden reasoning before the first output token.
    These tasks (write one short question, fill in a rubric) don't need it, so
    callers pass MINIMAL/LOW. Don't also set thinking_budget — Gemini 3 errors if
    both are given.

    max_tokens must still leave headroom beyond the JSON answer itself, because
    thinking tokens count against max_output_tokens. With thinking turned down,
    2000 is plenty; a tight budget plus heavy thinking can return an empty
    response (finish_reason=MAX_TOKENS) with no error raised.
    """
    last_error: Exception | None = None
    for attempt in range(2):
        try:
            response = await _client.aio.models.generate_content(
                model=MODEL,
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
                finish_reason = response.candidates[0].finish_reason if response.candidates else None
                raise ValueError(f"Empty response from model (finish_reason={finish_reason})")
            cleaned = _strip_code_fences(response.text)
            return json.loads(cleaned)
        except Exception as exc:  # noqa: BLE001 - any failure here is retried once, then surfaced as 502
            print(f"call_llm_json attempt {attempt + 1} failed: {exc!r}", flush=True)
            last_error = exc
            continue

    raise HTTPException(
        status_code=status.HTTP_502_BAD_GATEWAY,
        detail="The AI service returned an unexpected response. Please try again.",
    ) from last_error