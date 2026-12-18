# CreatorOS AI — Groq Integration Architecture

## 1. Centralized LLM & Audio Service

All agents and transcription features route through a single backend module (`backend/app/llm/groq_client.py`) built on the official **`groq` Python SDK (`AsyncGroq` / `Groq`)**. API keys are read strictly from environment variables (`GROQ_API_KEY`) and are never exposed to the frontend or written to logs.

## 2. Configuration & Runtime Model Validation

- `GROQ_API_KEY`: Read from `.env` / process environment.
- `GROQ_MODEL`: Configured primary text reasoning model (default in `.env.example`: `llama-3.3-70b-versatile`).
- `GROQ_WHISPER_MODEL`: Configured audio transcription model (default: `whisper-large-v3-turbo`).
- **Dynamic Validation:** On status check or first invocation, `GroqService.validate_model()` queries `client.models.list()` to verify whether `GROQ_MODEL` is active on the configured Groq account. If unavailable, it logs a clear warning and surfaces available model IDs rather than failing silently.

## 3. Structured Outputs, Retries & Telemetry

- **Structured JSON Mode:** Agent prompts enforce JSON schemas and pass `response_format={"type": "json_object"}` to `client.chat.completions.create(...)`, followed by strict Pydantic v2 schema validation (`model_validate`).
- **Retry & Error Handling:** Handles `groq.RateLimitError`, `groq.APITimeoutError`, `groq.APIConnectionError`, `groq.AuthenticationError`, and malformed JSON responses with bounded retries (`GROQ_MAX_RETRIES`, exponential backoff) and explicit user-facing error states.
- **Observability:** Every call records `model`, `latency_ms`, `prompt_tokens`, `completion_tokens`, `total_tokens`, and `status` in `AgentMessage` and `UsageRecord`. Secrets are redacted by a logging filter.

## 4. Audio Transcription (Video Intelligence)

- When a video is uploaded and `ffmpeg` extracts audio (`.mp3` / `.wav`), `GroqService.transcribe_audio(...)` calls:
  ```python
  client.audio.transcriptions.create(
      model=settings.GROQ_WHISPER_MODEL,
      file=audio_file,
      response_format="verbose_json",
      timestamp_granularities=["segment"],
  )
  ```
- Real segment timestamps (`start`, `end`, `text`) from Groq Whisper are stored in `VideoTranscript.segments_json`.

## 5. Honest Unavailable Mode

If `GROQ_API_KEY` is empty or authentication fails:
- Standard generation endpoints return a clear `503` / structured error explaining how to configure `GROQ_API_KEY` unless the user explicitly enables `allow_preview_fallback=True` for offline UI inspection.
- When deterministic structural preview fallback is requested, responses set `is_llm_generated=False` and `generation_source="offline_structural_preview"` so the UI displays an unmistakable notice rather than claiming the output came from Groq.
