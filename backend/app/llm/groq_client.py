import asyncio
import json
import logging
import re
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Generic, List, Optional, Tuple, Type, TypeVar

from groq import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AsyncGroq,
    AuthenticationError,
    RateLimitError,
)
from pydantic import BaseModel, ValidationError

from app.core.config import settings

logger = logging.getLogger("creatoros.groq")

T = TypeVar("T", bound=BaseModel)


class GroqServiceError(Exception):
    def __init__(self, message: str, code: str = "GROQ_ERROR", status_code: int = 502):
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code


class GroqUnavailableError(GroqServiceError):
    def __init__(self, message: str = "GROQ_API_KEY is not configured."):
        super().__init__(message, code="GROQ_UNCONFIGURED", status_code=503)


class GroqAuthError(GroqServiceError):
    def __init__(self, message: str = "Groq authentication failed. Verify GROQ_API_KEY."):
        super().__init__(message, code="GROQ_AUTH_ERROR", status_code=401)


class GroqRateLimitError(GroqServiceError):
    def __init__(self, message: str = "Groq API rate limit reached after retries."):
        super().__init__(message, code="GROQ_RATE_LIMIT", status_code=429)


class GroqTimeoutError(GroqServiceError):
    def __init__(self, message: str = "Groq API request timed out."):
        super().__init__(message, code="GROQ_TIMEOUT", status_code=504)


class GroqMalformedOutputError(GroqServiceError):
    def __init__(self, message: str = "Groq returned malformed or invalid structured output."):
        super().__init__(message, code="GROQ_MALFORMED_OUTPUT", status_code=502)


@dataclass
class GroqCompletionResult(Generic[T]):
    data: T
    model_used: str
    latency_ms: int
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


@dataclass
class GroqTranscriptionSegment:
    start: float
    end: float
    text: str


@dataclass
class GroqTranscriptionResult:
    text: str
    language: str
    segments: List[GroqTranscriptionSegment]
    model_used: str
    latency_ms: int


def _strip_json_fences(raw: str) -> str:
    cleaned = raw.strip()
    fence_match = re.match(r"^```(?:json)?\s*([\s\S]*?)\s*```$", cleaned)
    if fence_match:
        return fence_match.group(1).strip()
    return cleaned


class GroqService:
    """Centralized async Groq client with model validation, retries, and structured JSON output."""

    def __init__(self) -> None:
        self._validated_models_cache: Optional[Tuple[float, List[str]]] = None
        self._cache_ttl_seconds = 300.0

    @property
    def is_configured(self) -> bool:
        return bool(settings.GROQ_API_KEY and settings.GROQ_API_KEY.strip())

    def _build_client(self) -> AsyncGroq:
        if not self.is_configured:
            raise GroqUnavailableError(
                "GROQ_API_KEY is not set in environment variables. Configure GROQ_API_KEY in .env to run live Groq inference."
            )
        return AsyncGroq(
            api_key=settings.GROQ_API_KEY.strip(),
            timeout=settings.GROQ_TIMEOUT_SECONDS,
            max_retries=0,
        )

    async def list_available_models(self, force_refresh: bool = False) -> List[str]:
        now = time.monotonic()
        if (
            not force_refresh
            and self._validated_models_cache is not None
            and (now - self._validated_models_cache[0]) < self._cache_ttl_seconds
        ):
            return self._validated_models_cache[1]

        client = self._build_client()
        try:
            resp = await client.models.list()
            model_ids = sorted([m.id for m in resp.data if getattr(m, "id", None)])
            self._validated_models_cache = (now, model_ids)
            return model_ids
        except AuthenticationError as exc:
            raise GroqAuthError() from exc
        except APITimeoutError as exc:
            raise GroqTimeoutError() from exc
        except RateLimitError as exc:
            raise GroqRateLimitError() from exc
        except APIConnectionError as exc:
            raise GroqServiceError(
                "Could not reach Groq API. Check network connectivity.",
                code="GROQ_CONNECTION_ERROR",
                status_code=503,
            ) from exc
        finally:
            await client.close()

    async def validate_configured_model(self) -> Dict[str, Any]:
        configured = settings.GROQ_MODEL
        if not self.is_configured:
            return {
                "configured": False,
                "configured_model": configured,
                "model_available": False,
                "available_models": [],
                "message": "GROQ_API_KEY not configured.",
            }
        try:
            models = await self.list_available_models()
            is_valid = configured in models if models else True
            return {
                "configured": True,
                "configured_model": configured,
                "model_available": is_valid,
                "available_models": models[:25],
                "message": (
                    f"Model '{configured}' verified on Groq account."
                    if is_valid
                    else f"Configured GROQ_MODEL '{configured}' was not listed in account models."
                ),
            }
        except GroqServiceError as exc:
            return {
                "configured": True,
                "configured_model": configured,
                "model_available": False,
                "available_models": [],
                "message": exc.message,
            }

    async def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_model: Type[T],
        temperature: float = 0.4,
        max_tokens: int = 2048,
        model_override: Optional[str] = None,
    ) -> GroqCompletionResult[T]:
        client = self._build_client()
        model_name = model_override or settings.GROQ_MODEL
        schema_json = json.dumps(response_model.model_json_schema(), indent=2)
        strict_system = (
            f"{system_prompt}\n\n"
            "CRITICAL OUTPUT CONTRACT:\n"
            "Respond ONLY with a single valid JSON object matching this JSON Schema (no markdown, no commentary):\n"
            f"{schema_json}"
        )

        last_exc: Optional[Exception] = None
        max_attempts = max(1, settings.GROQ_MAX_RETRIES + 1)

        try:
            for attempt in range(1, max_attempts + 1):
                start_ts = time.perf_counter()
                try:
                    completion = await client.chat.completions.create(
                        model=model_name,
                        messages=[
                            {"role": "system", "content": strict_system},
                            {"role": "user", "content": user_prompt},
                        ],
                        temperature=temperature,
                        max_tokens=max_tokens,
                        response_format={"type": "json_object"},
                    )
                    latency_ms = int((time.perf_counter() - start_ts) * 1000)
                    raw_content = completion.choices[0].message.content or ""
                    parsed = json.loads(_strip_json_fences(raw_content))
                    validated = response_model.model_validate(parsed)

                    usage = getattr(completion, "usage", None)
                    prompt_tokens = int(getattr(usage, "prompt_tokens", 0) or 0)
                    completion_tokens = int(getattr(usage, "completion_tokens", 0) or 0)
                    total_tokens = int(getattr(usage, "total_tokens", 0) or (prompt_tokens + completion_tokens))
                    used_model = getattr(completion, "model", None) or model_name

                    logger.info(
                        "Groq structured completion model=%s latency_ms=%d tokens=%d",
                        used_model,
                        latency_ms,
                        total_tokens,
                    )
                    return GroqCompletionResult(
                        data=validated,
                        model_used=used_model,
                        latency_ms=latency_ms,
                        prompt_tokens=prompt_tokens,
                        completion_tokens=completion_tokens,
                        total_tokens=total_tokens,
                    )
                except AuthenticationError as exc:
                    raise GroqAuthError() from exc
                except (json.JSONDecodeError, ValidationError) as exc:
                    last_exc = exc
                    logger.warning(
                        "Groq malformed structured output attempt=%d/%d model=%s: %s",
                        attempt,
                        max_attempts,
                        model_name,
                        str(exc)[:200],
                    )
                    if attempt == max_attempts:
                        raise GroqMalformedOutputError(
                            f"Model output failed schema validation after {max_attempts} attempts."
                        ) from exc
                except RateLimitError as exc:
                    last_exc = exc
                    logger.warning("Groq rate limit attempt=%d/%d", attempt, max_attempts)
                    if attempt == max_attempts:
                        raise GroqRateLimitError() from exc
                    await asyncio.sleep(min(2.0 * attempt, 5.0))
                except APITimeoutError as exc:
                    last_exc = exc
                    logger.warning("Groq timeout attempt=%d/%d", attempt, max_attempts)
                    if attempt == max_attempts:
                        raise GroqTimeoutError() from exc
                    await asyncio.sleep(1.0 * attempt)
                except APIConnectionError as exc:
                    last_exc = exc
                    if attempt == max_attempts:
                        raise GroqServiceError(
                            "Failed to connect to Groq API.",
                            code="GROQ_CONNECTION_ERROR",
                            status_code=503,
                        ) from exc
                    await asyncio.sleep(1.0 * attempt)
                except APIStatusError as exc:
                    status_code = getattr(exc, "status_code", 502)
                    raise GroqServiceError(
                        f"Groq API error (HTTP {status_code}).",
                        code="GROQ_API_ERROR",
                        status_code=status_code if status_code in (400, 404, 422, 429) else 502,
                    ) from exc

            raise GroqServiceError(f"Groq request failed: {last_exc}")
        finally:
            await client.close()

    async def transcribe_audio(
        self, file_path: Path, language: Optional[str] = None
    ) -> GroqTranscriptionResult:
        client = self._build_client()
        start_ts = time.perf_counter()
        try:
            with open(file_path, "rb") as audio_file:
                kwargs: Dict[str, Any] = {
                    "model": settings.GROQ_WHISPER_MODEL,
                    "file": (file_path.name, audio_file),
                    "response_format": "verbose_json",
                    "timestamp_granularities": ["segment"],
                }
                if language:
                    kwargs["language"] = language
                transcription = await client.audio.transcriptions.create(**kwargs)

            latency_ms = int((time.perf_counter() - start_ts) * 1000)
            raw_segments = getattr(transcription, "segments", None) or []
            segments: List[GroqTranscriptionSegment] = []
            for seg in raw_segments:
                if isinstance(seg, dict):
                    start = float(seg.get("start", 0.0))
                    end = float(seg.get("end", start))
                    text = str(seg.get("text", "")).strip()
                else:
                    start = float(getattr(seg, "start", 0.0))
                    end = float(getattr(seg, "end", start))
                    text = str(getattr(seg, "text", "")).strip()
                if text:
                    segments.append(GroqTranscriptionSegment(start=start, end=end, text=text))

            full_text = str(getattr(transcription, "text", "") or "").strip()
            detected_lang = str(getattr(transcription, "language", None) or language or "en")
            logger.info(
                "Groq transcription model=%s latency_ms=%d segments=%d",
                settings.GROQ_WHISPER_MODEL,
                latency_ms,
                len(segments),
            )
            return GroqTranscriptionResult(
                text=full_text,
                language=detected_lang,
                segments=segments,
                model_used=settings.GROQ_WHISPER_MODEL,
                latency_ms=latency_ms,
            )
        except AuthenticationError as exc:
            raise GroqAuthError() from exc
        except APITimeoutError as exc:
            raise GroqTimeoutError("Groq audio transcription timed out.") from exc
        except RateLimitError as exc:
            raise GroqRateLimitError("Groq transcription rate limit reached.") from exc
        except APIStatusError as exc:
            raise GroqServiceError(
                f"Groq transcription failed (HTTP {getattr(exc, 'status_code', 502)}).",
                code="GROQ_TRANSCRIPTION_ERROR",
            ) from exc
        finally:
            await client.close()


groq_service = GroqService()
