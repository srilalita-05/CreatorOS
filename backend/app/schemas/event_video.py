from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field

AspectRatioType = Literal["9:16", "16:9", "1:1"]
AudioModeType = Literal["narration_only", "music_only", "narration_and_music", "silent"]
NarrationSourceType = Literal["auto", "uploaded_voiceover", "edge_tts", "none"]
StylePresetType = Literal[
    "professional",
    "cinematic",
    "energetic",
    "documentary",
    "social_highlight",
]
AssetKindType = Literal["video", "voiceover", "music", "logo"]


class EventProjectCreateRequest(BaseModel):
    event_name: str = Field(..., min_length=2, max_length=255)
    event_description: str = Field(default="", max_length=5000)
    event_date: str = Field(default="", max_length=120)
    event_location: str = Field(default="", max_length=255)
    organizer: str = Field(default="", max_length=255)
    highlights: List[str] = Field(default_factory=list, max_length=20)
    target_duration_seconds: int = Field(default=60, ge=10, le=300)
    aspect_ratio: AspectRatioType = "9:16"
    style_preset: StylePresetType = "professional"
    custom_instructions: str = Field(default="", max_length=4000)
    audio_mode: AudioModeType = "narration_and_music"
    narration_source: NarrationSourceType = "auto"
    music_track_key: str = Field(default="", max_length=80)
    tts_voice: str = Field(default="en-US-AriaNeural", min_length=3, max_length=120)
    include_original_audio: bool = False
    captions_enabled: bool = True
    include_title_cards: bool = True
    use_event_logo: bool = True
    brand_color: str = Field(default="#4F46E5", pattern=r"^#[0-9A-Fa-f]{6}$")


class EventProjectUpdateRequest(BaseModel):
    event_name: Optional[str] = Field(default=None, min_length=2, max_length=255)
    event_description: Optional[str] = Field(default=None, max_length=5000)
    event_date: Optional[str] = Field(default=None, max_length=120)
    event_location: Optional[str] = Field(default=None, max_length=255)
    organizer: Optional[str] = Field(default=None, max_length=255)
    highlights: Optional[List[str]] = Field(default=None, max_length=20)
    target_duration_seconds: Optional[int] = Field(default=None, ge=10, le=300)
    aspect_ratio: Optional[AspectRatioType] = None
    style_preset: Optional[StylePresetType] = None
    custom_instructions: Optional[str] = Field(default=None, max_length=4000)
    audio_mode: Optional[AudioModeType] = None
    narration_source: Optional[NarrationSourceType] = None
    voiceover_asset_id: Optional[int] = None
    music_asset_id: Optional[int] = None
    logo_asset_id: Optional[int] = None
    clear_voiceover: bool = False
    clear_music: bool = False
    clear_logo: bool = False
    music_track_key: Optional[str] = Field(default=None, max_length=80)
    tts_voice: Optional[str] = Field(default=None, min_length=3, max_length=120)
    include_original_audio: Optional[bool] = None
    captions_enabled: Optional[bool] = None
    include_title_cards: Optional[bool] = None
    use_event_logo: Optional[bool] = None
    brand_color: Optional[str] = Field(default=None, pattern=r"^#[0-9A-Fa-f]{6}$")


class StoryboardSlotSchema(BaseModel):
    slot_index: int = Field(..., ge=0)
    asset_id: int
    scene_id: Optional[int] = None
    start_seconds: float = Field(..., ge=0.0)
    end_seconds: float = Field(..., gt=0.0)
    narrative_role: str = "highlight"
    visual_note: str = ""
    transition: Literal["crossfade", "none"] = "crossfade"
    crop_mode: Literal["crop", "fit_blur"] = "crop"
    caption: str = Field(default="", max_length=280)
    use_clip_audio: bool = False


class EventStoryboardUpdateRequest(BaseModel):
    title_card_text: Optional[str] = Field(default=None, max_length=180)
    title_card_subtitle: Optional[str] = Field(default=None, max_length=240)
    outro_card_text: Optional[str] = Field(default=None, max_length=180)
    narration_script: Optional[str] = Field(default=None, max_length=15000)
    timeline_clips: List[StoryboardSlotSchema] = Field(..., min_length=1, max_length=40)


class ProjectDetectedSceneResponse(BaseModel):
    id: int
    media_asset_id: int
    scene_index: int
    start_seconds: float
    end_seconds: float
    activity_type: str
    visual_description: str
    transcript_excerpt: str
    relevance_score: float
    has_audible_speech: bool
    recommended_crop_mode: str
    suggested_caption: str
    keyframes_count: int
    created_at: datetime


class ProjectMediaAssetResponse(BaseModel):
    id: int
    event_project_id: int
    asset_kind: str
    original_filename: str
    mime_type: str
    size_bytes: int
    duration_seconds: float
    width: int
    height: int
    fps: float
    video_codec: str
    audio_codec: str
    has_video_stream: bool
    has_audio_stream: bool
    thumbnail_ready: bool
    validation_status: str
    analysis_status: str
    transcript_text: str
    analysis_summary: str = ""
    error_message: str
    sort_order: int
    scenes: List[ProjectDetectedSceneResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class EventAnalyzeRequest(BaseModel):
    force_reanalyze: bool = False
    allow_preview_fallback: bool = False


class EventStoryboardGenerateRequest(BaseModel):
    allow_preview_fallback: bool = False


class EventRenderRequest(BaseModel):
    allow_preview_fallback: bool = False
    auto_generate_pipeline: bool = True


class EventJobResponse(BaseModel):
    id: int
    event_project_id: int
    job_type: str
    status: str
    progress_percent: int
    stage: str
    message: str
    attempts: int
    max_attempts: int
    error_message: str
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


class EventProjectResponse(BaseModel):
    id: int
    event_name: str
    event_description: str
    event_date: str
    event_location: str
    organizer: str
    highlights: List[str]
    target_duration_seconds: int
    aspect_ratio: str
    style_preset: str
    custom_instructions: str
    audio_mode: str
    narration_source: str
    voiceover_asset_id: Optional[int]
    music_asset_id: Optional[int]
    logo_asset_id: Optional[int]
    tts_audio_id: Optional[int]
    music_track_key: str
    tts_voice: str
    include_original_audio: bool
    captions_enabled: bool
    include_title_cards: bool
    use_event_logo: bool
    brand_color: str
    storyboard_edl: Dict[str, Any]
    status: str
    progress_percent: int
    progress_stage: str
    progress_message: str
    output_ready: bool
    subtitle_ready: bool
    output_duration_seconds: float
    output_size_bytes: int
    output_metadata: Dict[str, Any]
    error_message: str
    agent_run_id: Optional[int]
    assets: List[ProjectMediaAssetResponse] = Field(default_factory=list)
    latest_job: Optional[EventJobResponse] = None
    created_at: datetime
    updated_at: datetime
