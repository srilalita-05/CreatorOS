import asyncio
from dataclasses import dataclass
import json
import logging
from pathlib import Path
import re
import time
from typing import Any, Dict, Generic, List, Optional, Tuple, Type, TypeVar

from google import genai
from google.genai import errors as genai_errors
from google.genai import types as genai_types
from pydantic import BaseModel, ValidationError

from app.core.config import settings

logger = logging.getLogger("creatoros.gemini")

T = TypeVar("T", bound=BaseModel)


class GeminiServiceError(Exception):
    def __init__(self, message: str, code: str = "GEMINI_ERROR", status_code: int = 502):
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code


class GeminiUnavailableError(GeminiServiceError):
    def __init__(
        self,
        message: str = "GEMINI_API_KEY is not configured. Add GEMINI_API_KEY in .env to run live Gemini generation.",
    ):
        super().__init__(message, code="GEMINI_UNCONFIGURED", status_code=503)


class GeminiAuthError(GeminiServiceError):
    def __init__(
        self,
        message: str = "Gemini API authentication failed. Verify GEMINI_API_KEY in .env.",
    ):
        super().__init__(message, code="GEMINI_AUTH_ERROR", status_code=401)


class GeminiModelNotFoundError(GeminiServiceError):
    def __init__(self, model_name: str, detail: str = ""):
        msg = f"Configured Gemini model '{model_name}' was not found or is unsupported."
        if detail:
            msg = f"{msg} ({detail})"
        super().__init__(msg, code="GEMINI_MODEL_NOT_FOUND", status_code=404)


class GeminiRateLimitError(GeminiServiceError):
    def __init__(
        self,
        message: str = "Gemini API rate limit or quota reached after retries. Try again shortly.",
    ):
        super().__init__(message, code="GEMINI_RATE_LIMIT", status_code=429)


class GeminiTimeoutError(GeminiServiceError):
    def __init__(self, message: str = "Gemini API request timed out."):
        super().__init__(message, code="GEMINI_TIMEOUT", status_code=504)


class GeminiMalformedOutputError(GeminiServiceError):
    def __init__(
        self,
        message: str = "Gemini returned an empty, blocked, or invalid structured JSON response.",
    ):
        super().__init__(message, code="GEMINI_MALFORMED_OUTPUT", status_code=502)


@dataclass
class GeminiCompletionResult(Generic[T]):
    data: T
    model_used: str
    latency_ms: int
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


def _strip_json_fences(raw: str) -> str:
    cleaned = raw.strip()
    fence_match = re.match(r"^```(?:json)?\s*([\s\S]*?)\s*```$", cleaned)
    if fence_match:
        return fence_match.group(1).strip()
    return cleaned


def _normalize_model_name(name: str) -> str:
    return name.removeprefix("models/").strip()


def _extract_api_error_details(exc: genai_errors.APIError) -> Tuple[int, str]:
    code = int(getattr(exc, "code", 0) or 0)
    message = str(getattr(exc, "message", "") or str(exc) or "").strip()
    return code, message[:260]


class GeminiService:
    """Centralized async Google Gemini client with model validation, retries, and structured JSON output."""

    def __init__(self) -> None:
        self._validated_models_cache: Optional[Tuple[float, List[str]]] = None
        self._cache_ttl_seconds = 300.0

    @property
    def is_configured(self) -> bool:
        return bool(settings.GEMINI_API_KEY and settings.GEMINI_API_KEY.strip())

    def _build_client(self) -> genai.Client:
        if not self.is_configured:
            raise GeminiUnavailableError()
        timeout_ms = max(1000, int(settings.GEMINI_TIMEOUT_SECONDS * 1000))
        return genai.Client(
            api_key=settings.GEMINI_API_KEY.strip(),
            http_options=genai_types.HttpOptions(timeout=timeout_ms),
        )

    async def _close_client(self, client: genai.Client) -> None:
        try:
            await client.aio.aclose()
        except Exception:
            pass
        try:
            client.close()
        except Exception:
            pass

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
            pager = await client.aio.models.list()
            model_ids: List[str] = []
            async for m in pager:
                raw_name = getattr(m, "name", None)
                if not raw_name:
                    continue
                actions = getattr(m, "supported_actions", None) or []
                if not actions or "generateContent" in actions:
                    model_ids.append(_normalize_model_name(raw_name))
            unique_sorted = sorted(set(model_ids))
            self._validated_models_cache = (now, unique_sorted)
            return unique_sorted
        except genai_errors.APIError as exc:
            code, msg = _extract_api_error_details(exc)
            if code in (401, 403) or (code == 400 and "api key" in msg.lower()):
                raise GeminiAuthError() from exc
            if code == 429:
                raise GeminiRateLimitError() from exc
            raise GeminiServiceError(
                f"Gemini model listing failed (HTTP {code or 502}): {msg}",
                code="GEMINI_API_ERROR",
                status_code=code if code in (400, 401, 403, 404, 429, 503, 504) else 502,
            ) from exc
        except (TimeoutError, asyncio.TimeoutError) as exc:
            raise GeminiTimeoutError() from exc
        except OSError as exc:
            raise GeminiServiceError(
                "Could not reach Google Gemini API. Check network connectivity.",
                code="GEMINI_CONNECTION_ERROR",
                status_code=503,
            ) from exc
        finally:
            await self._close_client(client)

    async def validate_configured_model(self) -> Dict[str, Any]:
        configured = _normalize_model_name(settings.GEMINI_MODEL)
        if not self.is_configured:
            return {
                "configured": False,
                "configured_model": configured,
                "model_available": False,
                "available_models": [],
                "message": "GEMINI_API_KEY not configured.",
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
                    f"Model '{configured}' verified on Gemini API."
                    if is_valid
                    else f"Configured GEMINI_MODEL '{configured}' was not listed in available models."
                ),
            }
        except GeminiServiceError as exc:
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
    ) -> GeminiCompletionResult[T]:
        return await self._execute_generate_content(
            system_prompt=system_prompt,
            contents=user_prompt,
            response_model=response_model,
            temperature=temperature,
            max_tokens=max_tokens,
            model_override=model_override,
        )

    async def generate_structured_multimodal(
        self,
        system_prompt: str,
        content_parts: List[Any],
        response_model: Type[T],
        temperature: float = 0.3,
        max_tokens: int = 3072,
        model_override: Optional[str] = None,
    ) -> GeminiCompletionResult[T]:
        """
        Execute structured JSON generation over mixed text prompts, keyframe image Paths,
        or google.genai.types.Part objects using Gemini native multimodal understanding.
        """
        prepared: List[Any] = []
        for item in content_parts:
            if isinstance(item, Path):
                if item.exists() and item.is_file():
                    suffix = item.suffix.lower()
                    mime = "image/png" if suffix == ".png" else "image/jpeg"
                    prepared.append(
                        genai_types.Part.from_bytes(
                            data=item.read_bytes(),
                            mime_type=mime,
                        )
                    )
            else:
                prepared.append(item)

        if not prepared:
            raise GeminiMalformedOutputError("No valid text or media parts supplied for multimodal call.")

        return await self._execute_generate_content(
            system_prompt=system_prompt,
            contents=prepared,
            response_model=response_model,
            temperature=temperature,
            max_tokens=max_tokens,
            model_override=model_override,
        )

    async def _execute_generate_content(
        self,
        *,
        system_prompt: str,
        contents: Any,
        response_model: Type[T],
        temperature: float = 0.4,
        max_tokens: int = 2048,
        model_override: Optional[str] = None,
    ) -> GeminiCompletionResult[T]:
        client = self._build_client()
        model_name = _normalize_model_name(model_override or settings.GEMINI_MODEL)
        schema_json = json.dumps(response_model.model_json_schema(), indent=2)
        strict_system = (
            f"{system_prompt}\n\n"
            "CRITICAL OUTPUT CONTRACT:\n"
            "Respond ONLY with valid JSON matching the requested schema (no markdown fences, no extra prose):\n"
            f"{schema_json}"
        )

        config = genai_types.GenerateContentConfig(
            system_instruction=strict_system,
            temperature=temperature,
            max_output_tokens=max_tokens,
            response_mime_type="application/json",
            response_schema=response_model,
        )

        last_exc: Optional[Exception] = None
        max_attempts = max(1, settings.GEMINI_MAX_RETRIES + 1)

        try:
            for attempt in range(1, max_attempts + 1):
                start_ts = time.perf_counter()
                try:
                    response = await asyncio.wait_for(
                        client.aio.models.generate_content(
                            model=model_name,
                            contents=contents,
                            config=config,
                        ),
                        timeout=settings.GEMINI_TIMEOUT_SECONDS,
                    )
                    latency_ms = int((time.perf_counter() - start_ts) * 1000)

                    parsed_obj = getattr(response, "parsed", None)
                    if isinstance(parsed_obj, response_model):
                        validated = parsed_obj
                    else:
                        raw_text = getattr(response, "text", None) or ""
                        if not raw_text.strip():
                            raise GeminiMalformedOutputError(
                                "Gemini returned an empty response (content may have been filtered)."
                            )
                        parsed_dict = json.loads(_strip_json_fences(raw_text))
                        validated = response_model.model_validate(parsed_dict)

                    usage = getattr(response, "usage_metadata", None)
                    prompt_tokens = int(getattr(usage, "prompt_token_count", 0) or 0)
                    completion_tokens = int(getattr(usage, "candidates_token_count", 0) or 0)
                    total_tokens = int(
                        getattr(usage, "total_token_count", 0)
                        or (prompt_tokens + completion_tokens)
                    )
                    used_model = _normalize_model_name(
                        getattr(response, "model_version", None) or model_name
                    )

                    logger.info(
                        "Gemini structured completion model=%s latency_ms=%d tokens=%d",
                        used_model,
                        latency_ms,
                        total_tokens,
                    )
                    return GeminiCompletionResult(
                        data=validated,
                        model_used=used_model,
                        latency_ms=latency_ms,
                        prompt_tokens=prompt_tokens,
                        completion_tokens=completion_tokens,
                        total_tokens=total_tokens,
                    )
                except (json.JSONDecodeError, ValidationError, GeminiMalformedOutputError) as exc:
                    last_exc = exc
                    logger.warning(
                        "Gemini malformed structured output attempt=%d/%d model=%s: %s",
                        attempt,
                        max_attempts,
                        model_name,
                        str(exc)[:200],
                    )
                    if attempt == max_attempts:
                        raise GeminiMalformedOutputError(
                            f"Gemini output failed schema validation after {max_attempts} attempts."
                        ) from exc
                except genai_errors.APIError as exc:
                    code, msg = _extract_api_error_details(exc)
                    if code in (401, 403) or (code == 400 and "api key" in msg.lower()):
                        raise GeminiAuthError() from exc
                    if code == 404:
                        raise GeminiModelNotFoundError(model_name, msg) from exc
                    if code == 429:
                        last_exc = exc
                        logger.warning("Gemini rate limit attempt=%d/%d", attempt, max_attempts)
                        if attempt == max_attempts:
                            raise GeminiRateLimitError() from exc
                        await asyncio.sleep(min(2.0 * attempt, 5.0))
                        continue
                    if code in (500, 502, 503, 504):
                        last_exc = exc
                        logger.warning(
                            "Gemini transient server error HTTP %s attempt=%d/%d",
                            code,
                            attempt,
                            max_attempts,
                        )
                        if attempt == max_attempts:
                            raise GeminiServiceError(
                                f"Gemini service error (HTTP {code}): {msg}",
                                code="GEMINI_SERVER_ERROR",
                                status_code=code if code in (503, 504) else 502,
                            ) from exc
                        await asyncio.sleep(1.0 * attempt)
                        continue
                    raise GeminiServiceError(
                        f"Gemini API error (HTTP {code or 400}): {msg}",
                        code="GEMINI_API_ERROR",
                        status_code=code if code in (400, 422) else 502,
                    ) from exc
                except (TimeoutError, asyncio.TimeoutError) as exc:
                    last_exc = exc
                    logger.warning("Gemini timeout attempt=%d/%d", attempt, max_attempts)
                    if attempt == max_attempts:
                        raise GeminiTimeoutError() from exc
                    await asyncio.sleep(1.0 * attempt)
                except OSError as exc:
                    last_exc = exc
                    if attempt == max_attempts:
                        raise GeminiServiceError(
                            "Failed to connect to Google Gemini API.",
                            code="GEMINI_CONNECTION_ERROR",
                            status_code=503,
                        ) from exc
                    await asyncio.sleep(1.0 * attempt)

            raise GeminiServiceError(f"Gemini request failed: {last_exc}")
        finally:
            await self._close_client(client)


gemini_service = GeminiService()
