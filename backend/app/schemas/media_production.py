from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class TTSVoiceInfo(BaseModel):
    short_name: str
    friendly_name: str
    locale: str
    language: str
    gender: str
    personalities: List[str] = Field(default_factory=list)


class GenerateAudioRequest(BaseModel):
    title: Optional[str] = Field(default=None, max_length=255)
    content_item_id: Optional[int] = None
    text: Optional[str] = Field(default=None, max_length=15000)
    voice: str = Field(default="en-US-AriaNeural", min_length=3, max_length=120)
    rate: str = Field(default="+0%", pattern=r"^[+-]\d{1,3}%$")
    pitch: str = Field(default="+0Hz", pattern=r"^[+-]\d{1,3}Hz$")


class RegenerateAudioRequest(BaseModel):
    title: Optional[str] = Field(default=None, max_length=255)
    text: Optional[str] = Field(default=None, max_length=15000)
    voice: Optional[str] = Field(default=None, min_length=3, max_length=120)
    rate: Optional[str] = Field(default=None, pattern=r"^[+-]\d{1,3}%$")
    pitch: Optional[str] = Field(default=None, pattern=r"^[+-]\d{1,3}Hz$")


class GeneratedAudioResponse(BaseModel):
    id: int
    content_item_id: Optional[int]
    title: str
    source_text: str
    voice: str
    language: str
    rate: str
    pitch: str
    mime_type: str
    size_bytes: int
    duration_seconds: float
    status: str
    error_message: str
    audio_ready: bool
    created_at: datetime
    updated_at: datetime


class StockVideoClipItem(BaseModel):
    provider: str = Field(default="coverr", min_length=1, max_length=32)
    external_id: str = Field(..., min_length=1, max_length=64)
    title: str = Field(default="Stock Clip", max_length=255)
    thumbnail_url: str = Field(default="", max_length=1000)
    preview_url: str = Field(default="", max_length=1000)
    download_url: str = Field(..., min_length=8, max_length=1500)
    duration: float = Field(default=5.0, gt=0.0, le=600.0)
    width: int = Field(default=1920, ge=0)
    height: int = Field(default=1080, ge=0)
    aspect_ratio: str = Field(default="16:9", max_length=32)
    available_resolutions: List[str] = Field(default_factory=list)
    author_name: str = Field(default="", max_length=150)
    author_url: str = Field(default="", max_length=1000)
    source_url: str = Field(default="", max_length=1000)
    attribution_text: str = Field(default="", max_length=500)
    scene_label: str = Field(default="", max_length=255)


class StockVideoSearchResponse(BaseModel):
    provider: str = "coverr"
    query: str
    page: int
    per_page: int
    total_results: int
    rate_limit_remaining: Optional[int] = None
    rate_limit_reset: Optional[int] = None
    attribution_credit: str = "Videos by Coverr"
    attribution_url: str = "https://coverr.co/?utm_source=creatoros_ai&utm_medium=referral&utm_campaign=api"
    results: List[StockVideoClipItem]


class ExtractScenesRequest(BaseModel):
    content_item_id: Optional[int] = None
    script_text: Optional[str] = Field(default=None, max_length=15000)
    max_scenes: int = Field(default=5, ge=1, le=8)
    use_ai: bool = True


class SceneSuggestion(BaseModel):
    scene_number: int
    scene_text: str
    search_query: str
    mood_or_visual: str = ""


class ExtractScenesResponse(BaseModel):
    scenes: List[SceneSuggestion]
    extraction_source: str


class CreateVideoProjectRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=255)
    content_item_id: Optional[int] = None
    audio_id: Optional[int] = None
    script_text: str = Field(default="", max_length=15000)
    aspect_ratio: Literal["9:16", "16:9", "1:1"] = "9:16"
    transition_style: Literal["crossfade", "none"] = "crossfade"
    selected_clips: List[StockVideoClipItem] = Field(default_factory=list, max_length=15)


class UpdateVideoProjectRequest(BaseModel):
    title: Optional[str] = Field(default=None, min_length=2, max_length=255)
    content_item_id: Optional[int] = None
    audio_id: Optional[int] = None
    clear_audio: bool = False
    script_text: Optional[str] = Field(default=None, max_length=15000)
    aspect_ratio: Optional[Literal["9:16", "16:9", "1:1"]] = None
    transition_style: Optional[Literal["crossfade", "none"]] = None
    selected_clips: Optional[List[StockVideoClipItem]] = Field(default=None, max_length=15)


class VideoProjectResponse(BaseModel):
    id: int
    content_item_id: Optional[int]
    audio_id: Optional[int]
    title: str
    script_text: str
    aspect_ratio: str
    transition_style: str
    selected_clips: List[StockVideoClipItem]
    status: str
    progress_percent: int
    progress_message: str
    output_ready: bool
    output_duration_seconds: float
    output_size_bytes: int
    attribution_summary: str
    error_message: str
    audio: Optional[GeneratedAudioResponse] = None
    created_at: datetime
    updated_at: datetime
