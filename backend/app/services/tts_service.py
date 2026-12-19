import asyncio
from dataclasses import dataclass, field
import logging
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional
from uuid import uuid4

import edge_tts
from edge_tts import exceptions as edge_exceptions

from app.core.config import settings
from app.schemas.media_production import TTSVoiceInfo

logger = logging.getLogger("creatoros.tts")

_VOICE_NAME_PATTERN = re.compile(r"^[A-Za-z]{2,4}(?:-[A-Za-z0-9]{2,16})+Neural$")
_RATE_PATTERN = re.compile(r"^([+-]\d{1,3})%$")
_PITCH_PATTERN = re.compile(r"^([+-]\d{1,3})Hz$")


class TTSServiceError(Exception):
    def __init__(self, message: str, code: str = "TTS_ERROR", status_code: int = 502):
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code


class TTSValidationError(TTSServiceError):
    def __init__(self, message: str):
        super().__init__(message, code="TTS_VALIDATION_ERROR", status_code=400)


class TTSTimeoutError(TTSServiceError):
    def __init__(self, message: str = "Edge TTS speech generation timed out."):
        super().__init__(message, code="TTS_TIMEOUT", status_code=504)


@dataclass
class TTSSynthesisResult:
    file_path: Path
    safe_filename: str
    size_bytes: int
    duration_seconds: float
    voice: str
    language: str
    boundaries: List[Dict[str, Any]] = field(default_factory=list)


def _parse_language_label(voice_dict: dict, short_name: str, locale: str) -> str:
    friendly = str(voice_dict.get("FriendlyName") or "")
    if " - " in friendly:
        return friendly.split(" - ", 1)[1].strip()
    return str(voice_dict.get("LocaleName") or locale or short_name)


class EdgeTTSService:
    """Async Microsoft Edge TTS voice discovery and MP3 synthesis service."""

    def __init__(self) -> None:
        self._voices_cache: Optional[List[TTSVoiceInfo]] = None
        self._voices_by_name: Dict[str, TTSVoiceInfo] = {}
        self._cache_expires_at: float = 0.0
        self._cache_lock = asyncio.Lock()

    async def list_voices(
        self,
        locale: Optional[str] = None,
        query: Optional[str] = None,
        force_refresh: bool = False,
    ) -> List[TTSVoiceInfo]:
        now = time.monotonic()
        if force_refresh or self._voices_cache is None or now >= self._cache_expires_at:
            async with self._cache_lock:
                now = time.monotonic()
                if force_refresh or self._voices_cache is None or now >= self._cache_expires_at:
                    try:
                        raw_voices = await asyncio.wait_for(
                            edge_tts.list_voices(),
                            timeout=settings.EDGE_TTS_TIMEOUT_SECONDS,
                        )
                    except (TimeoutError, asyncio.TimeoutError) as exc:
                        if self._voices_cache is not None:
                            raw_voices = None
                        else:
                            raise TTSTimeoutError("Timed out fetching Microsoft Edge TTS voices.") from exc
                    except Exception as exc:
                        if self._voices_cache is not None:
                            raw_voices = None
                        else:
                            raise TTSServiceError(
                                "Failed to fetch available voices from Microsoft Edge TTS service.",
                                code="TTS_VOICES_UNAVAILABLE",
                                status_code=503,
                            ) from exc

                    if raw_voices is not None:
                        parsed: List[TTSVoiceInfo] = []
                        by_name: Dict[str, TTSVoiceInfo] = {}
                        for v in raw_voices:
                            short = str(v.get("ShortName") or "").strip()
                            if not short:
                                continue
                            loc = str(v.get("Locale") or "").strip()
                            voice_tag = v.get("VoiceTag") or {}
                            personalities = [
                                str(p) for p in (voice_tag.get("VoicePersonalities") or [])
                            ]
                            info = TTSVoiceInfo(
                                short_name=short,
                                friendly_name=str(v.get("FriendlyName") or short),
                                locale=loc,
                                language=_parse_language_label(v, short, loc),
                                gender=str(v.get("Gender") or "Unknown"),
                                personalities=personalities,
                            )
                            parsed.append(info)
                            by_name[short] = info
                        parsed.sort(key=lambda x: (x.locale, x.short_name))
                        self._voices_cache = parsed
                        self._voices_by_name = by_name
                        self._cache_expires_at = time.monotonic() + 3600.0

        voices = self._voices_cache or []
        if locale:
            loc_q = locale.strip().lower()
            voices = [
                v
                for v in voices
                if v.locale.lower().startswith(loc_q) or v.language.lower().startswith(loc_q)
            ]
        if query:
            q = query.strip().lower()
            voices = [
                v
                for v in voices
                if q in v.short_name.lower()
                or q in v.friendly_name.lower()
                or q in v.locale.lower()
                or q in v.language.lower()
                or q in v.gender.lower()
            ]
        return voices

    def _validate_parameters(self, text: str, voice: str, rate: str, pitch: str) -> str:
        clean_text = (text or "").strip()
        if not clean_text:
            raise TTSValidationError("Text for audio generation cannot be empty.")
        if len(clean_text) > settings.EDGE_TTS_MAX_CHARS:
            raise TTSValidationError(
                f"Text exceeds maximum length of {settings.EDGE_TTS_MAX_CHARS} characters."
            )

        clean_voice = (voice or "").strip()
        if not _VOICE_NAME_PATTERN.match(clean_voice):
            raise TTSValidationError(
                f"Invalid Edge TTS voice '{clean_voice}'. Select a valid voice such as 'en-US-AriaNeural'."
            )

        rate_match = _RATE_PATTERN.match((rate or "+0%").strip())
        if not rate_match:
            raise TTSValidationError("Speech rate must be formatted like '+0%', '+15%', or '-10%'.")
        rate_val = int(rate_match.group(1))
        if rate_val < -50 or rate_val > 100:
            raise TTSValidationError("Speech rate must be between -50% and +100%.")

        pitch_match = _PITCH_PATTERN.match((pitch or "+0Hz").strip())
        if not pitch_match:
            raise TTSValidationError("Pitch must be formatted like '+0Hz', '+10Hz', or '-10Hz'.")
        pitch_val = int(pitch_match.group(1))
        if pitch_val < -50 or pitch_val > 50:
            raise TTSValidationError("Pitch must be between -50Hz and +50Hz.")

        return clean_text

    async def synthesize_to_mp3(
        self,
        text: str,
        voice: str,
        rate: str = "+0%",
        pitch: str = "+0Hz",
        target_dir: Optional[Path] = None,
    ) -> TTSSynthesisResult:
        clean_text = self._validate_parameters(text, voice, rate, pitch)
        clean_voice = voice.strip()
        clean_rate = rate.strip()
        clean_pitch = pitch.strip()

        # Verify voice against catalog when available
        voice_meta: Optional[TTSVoiceInfo] = self._voices_by_name.get(clean_voice)
        if voice_meta is None:
            try:
                await self.list_voices()
                voice_meta = self._voices_by_name.get(clean_voice)
                if self._voices_by_name and voice_meta is None:
                    raise TTSValidationError(
                        f"Voice '{clean_voice}' is not in the supported Microsoft Edge TTS voice list."
                    )
            except TTSServiceError as exc:
                if isinstance(exc, TTSValidationError):
                    raise
                # If voice catalog fetch failed transiently, continue and let Communicate try or fail honestly.

        export_dir = Path(target_dir or settings.AUDIO_EXPORT_DIR).resolve()
        export_dir.mkdir(parents=True, exist_ok=True)
        safe_name = f"{uuid4().hex}.mp3"
        temp_path = (export_dir / f".tmp_{safe_name}").resolve()
        final_path = (export_dir / safe_name).resolve()
        if export_dir not in final_path.parents:
            raise TTSValidationError("Invalid audio storage path.")

        max_end_ticks = 0
        boundaries: List[Dict[str, Any]] = []

        async def _stream_audio() -> None:
            nonlocal max_end_ticks
            communicate = edge_tts.Communicate(
                clean_text,
                clean_voice,
                rate=clean_rate,
                pitch=clean_pitch,
            )
            with open(temp_path, "wb") as out_fp:
                async for chunk in communicate.stream():
                    ctype = chunk.get("type")
                    if ctype == "audio":
                        data = chunk.get("data")
                        if data:
                            out_fp.write(data)
                    elif ctype in ("WordBoundary", "SentenceBoundary"):
                        offset = int(chunk.get("offset") or 0)
                        dur = int(chunk.get("duration") or 0)
                        text_piece = str(chunk.get("text") or "").strip()
                        if offset + dur > max_end_ticks:
                            max_end_ticks = offset + dur
                        if text_piece:
                            boundaries.append(
                                {
                                    "type": str(ctype),
                                    "start": round(offset / 10_000_000.0, 3),
                                    "end": round((offset + dur) / 10_000_000.0, 3),
                                    "text": text_piece,
                                }
                            )

        try:
            await asyncio.wait_for(_stream_audio(), timeout=settings.EDGE_TTS_TIMEOUT_SECONDS)
            if not temp_path.exists() or temp_path.stat().st_size == 0:
                raise TTSServiceError(
                    "Edge TTS produced empty audio output. Check your text or selected voice.",
                    code="TTS_EMPTY_AUDIO",
                    status_code=502,
                )
            temp_path.replace(final_path)
            size_bytes = final_path.stat().st_size
            boundary_duration = round(max_end_ticks / 10_000_000.0, 2) if max_end_ticks > 0 else 0.0
            locale_part = "-".join(clean_voice.split("-")[:2]) if "-" in clean_voice else "en-US"
            language_label = voice_meta.language if voice_meta else locale_part
            logger.info(
                "Edge TTS generated audio voice=%s bytes=%d boundary_duration=%.2fs",
                clean_voice,
                size_bytes,
                boundary_duration,
            )
            return TTSSynthesisResult(
                file_path=final_path,
                safe_filename=safe_name,
                size_bytes=size_bytes,
                duration_seconds=boundary_duration,
                voice=clean_voice,
                language=language_label,
                boundaries=boundaries,
            )
        except TTSServiceError:
            raise
        except edge_exceptions.NoAudioReceived as exc:
            raise TTSServiceError(
                "Microsoft Edge TTS did not return audio for this text and voice combination.",
                code="TTS_NO_AUDIO",
                status_code=422,
            ) from exc
        except (TimeoutError, asyncio.TimeoutError) as exc:
            raise TTSTimeoutError() from exc
        except edge_exceptions.EdgeTTSException as exc:
            raise TTSServiceError(
                f"Microsoft Edge TTS synthesis failed: {str(exc)[:200]}",
                code="TTS_UPSTREAM_ERROR",
                status_code=502,
            ) from exc
        except Exception as exc:
            raise TTSServiceError(
                f"Audio generation failed: {type(exc).__name__}",
                code="TTS_FAILED",
                status_code=502,
            ) from exc
        finally:
            if temp_path.exists():
                try:
                    temp_path.unlink()
                except OSError:
                    pass

    def delete_audio_file(self, file_path: str) -> None:
        if not file_path:
            return
        try:
            target = Path(file_path).resolve()
            audio_root = Path(settings.AUDIO_EXPORT_DIR).resolve()
            if target.exists() and (audio_root in target.parents or target.parent == audio_root):
                target.unlink()
        except OSError:
            pass


tts_service = EdgeTTSService()
