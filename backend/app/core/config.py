from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


BACKEND_DIR = Path(__file__).resolve().parents[2]
ROOT_DIR = BACKEND_DIR.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(str(BACKEND_DIR / ".env"), str(ROOT_DIR / ".env")),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "CreatorOS AI"
    ENVIRONMENT: str = "development"
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    JWT_SECRET_KEY: str = "dev-only-change-before-production-creatoros-secret-key"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    DATABASE_URL: str = f"sqlite:///{(BACKEND_DIR / 'creatoros_local.db').as_posix()}"

    # Primary AI Inference (Google Gemini) for script & multi-agent generation
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-3.1-flash-lite"
    GEMINI_TIMEOUT_SECONDS: float = 45.0
    GEMINI_MAX_RETRIES: int = 2

    # Optional Groq configuration retained for Whisper audio transcription in Video Intelligence
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "openai/gpt-oss-120b"
    GROQ_WHISPER_MODEL: str = "whisper-large-v3-turbo"
    GROQ_TIMEOUT_SECONDS: float = 45.0
    GROQ_MAX_RETRIES: int = 2

    HINDSIGHT_API_URL: str = "http://localhost:8888"
    HINDSIGHT_API_KEY: str = ""
    HINDSIGHT_BANK_ID_PREFIX: str = "creatoros"
    HINDSIGHT_TIMEOUT_SECONDS: float = 20.0

    MAX_UPLOAD_MB: int = 100
    UPLOAD_DIR: str = str(BACKEND_DIR / "uploads")
    CLIP_EXPORT_DIR: str = str(BACKEND_DIR / "processed_clips")
    AUDIO_EXPORT_DIR: str = str(BACKEND_DIR / "processed_clips" / "audio")
    VIDEO_EXPORT_DIR: str = str(BACKEND_DIR / "processed_clips" / "assembled")
    EVENT_MEDIA_DIR: str = str(BACKEND_DIR / "uploads" / "event_projects")
    KEYFRAME_DIR: str = str(BACKEND_DIR / "processed_clips" / "keyframes")
    EVENT_VIDEO_EXPORT_DIR: str = str(BACKEND_DIR / "processed_clips" / "event_reels")
    MUSIC_ASSETS_DIR: str = str(BACKEND_DIR / "assets" / "music")
    FONTS_DIR: str = str(BACKEND_DIR / "assets" / "fonts")
    FFMPEG_PATH: str = "ffmpeg"
    FFPROBE_PATH: str = "ffprobe"

    # --- Event / Hackathon Video Agent ---
    MAX_PROJECT_VIDEOS: int = 12
    MAX_VIDEO_FILE_MB: int = 250
    MAX_AUDIO_UPLOAD_MB: int = 50
    MAX_LOGO_UPLOAD_MB: int = 10
    MAX_KEYFRAMES_PER_VIDEO: int = 12
    SCENE_MIN_DURATION_SECONDS: float = 2.0
    EVENT_ANALYSIS_CONCURRENCY: int = 2
    RENDER_CONCURRENCY: int = 2
    FFMPEG_RENDER_TIMEOUT_SECONDS: int = 600
    MEDIA_RETENTION_HOURS: int = 168
    REDIS_URL: str = ""

    # --- Microsoft Edge TTS Narration ---
    EDGE_TTS_DEFAULT_VOICE: str = "en-US-AriaNeural"
    EDGE_TTS_MAX_CHARS: int = 15000
    EDGE_TTS_TIMEOUT_SECONDS: float = 45.0

    # --- Stock Video Search (Coverr API) ---
    COVERR_API_KEY: str = ""
    COVERR_API_BASE_URL: str = "https://api.coverr.co"
    COVERR_TIMEOUT_SECONDS: float = 20.0
    COVERR_CACHE_TTL_SECONDS: int = 3600
    MAX_STOCK_CLIP_MB: int = 80

    RATE_LIMIT_AUTH_PER_MINUTE: int = 30
    RATE_LIMIT_AI_PER_MINUTE: int = 30
    RATE_LIMIT_MEDIA_PER_MINUTE: int = 60

    @model_validator(mode="after")
    def _validate_production_secret(self):
        if self.ENVIRONMENT.strip().lower() == "production":
            secret = (self.JWT_SECRET_KEY or "").strip()
            weak_defaults = {
                "dev-only-change-before-production-creatoros-secret-key",
                "change-this-to-a-long-random-secret-key-in-production",
                "replace-with-a-strong-random-secret-at-least-32-chars",
            }
            if len(secret) < 32 or secret in weak_defaults or secret.startswith("replace-with"):
                raise ValueError(
                    "JWT_SECRET_KEY must be set to a strong random value (at least 32 characters) in production."
                )
        return self

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def max_upload_bytes(self) -> int:
        return self.MAX_UPLOAD_MB * 1024 * 1024

    @property
    def max_video_file_bytes(self) -> int:
        return self.MAX_VIDEO_FILE_MB * 1024 * 1024

    @property
    def max_audio_upload_bytes(self) -> int:
        return self.MAX_AUDIO_UPLOAD_MB * 1024 * 1024

    @property
    def max_logo_upload_bytes(self) -> int:
        return self.MAX_LOGO_UPLOAD_MB * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
