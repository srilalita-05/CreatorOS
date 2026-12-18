# CreatorOS AI — Google Gemini Integration Architecture

## 1. Centralized Gemini LLM Service

All structured script, content, strategy, brand-voice, video-clip, and learning-agent reasoning routes through a single backend module (`backend/app/llm/gemini_client.py`) built on the official **`google-genai` Python SDK** (`genai.Client` async API `client.aio.models`). API keys are read strictly from environment variables (`GEMINI_API_KEY`) and are never exposed to the frontend or written to logs.

## 2. Configuration & Model Validation

- `GEMINI_API_KEY`: Read from `.env` / process environment.
- `GEMINI_MODEL`: Configured primary reasoning model (default in `.env.example`: `gemini-3.1-flash-lite`).
- `GEMINI_TIMEOUT_SECONDS`: Per-request timeout in seconds (converted to milliseconds for `types.HttpOptions(timeout=...)` and enforced with `asyncio.wait_for`).
- `GEMINI_MAX_RETRIES`: Bounded retries on rate limits (`429`), transient `5xx` errors, timeouts, or malformed JSON responses.
- **Dynamic Model Validation:** `GeminiService.validate_configured_model()` queries `client.aio.models.list()` (filtering for `generateContent` support) and reports whether `GEMINI_MODEL` is active on the provided API key (`GET /api/v1/memory/gemini-status`).

## 3. Structured Outputs, Error Mapping & Telemetry

- **Structured JSON Schema Mode:** Calls `client.aio.models.generate_content(...)` with `response_mime_type="application/json"` and `response_schema=<PydanticModel>` inside `types.GenerateContentConfig`. Validates `response.parsed` (or JSON fallback) via Pydantic v2.
- **Accurate HTTP Status Propagation:** Unlike generic `502` error wrapping, `GeminiService` maps failures to dedicated exceptions (`GeminiUnavailableError` `503`, `GeminiAuthError` `401`, `GeminiModelNotFoundError` `404`, `GeminiRateLimitError` `429`, `GeminiTimeoutError` `504`, `GeminiMalformedOutputError` `502`) and propagates `error_status_code` through `AgentHandoff` and `AgentRunResponse` to FastAPI routes.
- **Observability & Secret Redaction:** Records `model_used`, `latency_ms`, `prompt_tokens`, `completion_tokens`, and `total_tokens` in `AgentMessage` and `UsageRecord` (`action_type="llm_tokens"`). `SecretRedactingFilter` scrubs `AIza...` keys and `settings.GEMINI_API_KEY` from logs.

## 4. Supporting Audio Transcription

- Long-form audio transcription (`POST /api/v1/video/upload`) continues to use optional Groq Whisper (`whisper-large-v3-turbo` via `app/llm/groq_client.py`) when `GROQ_API_KEY` and `ffmpeg` are configured, or falls back to the timestamped transcript import workflow.
