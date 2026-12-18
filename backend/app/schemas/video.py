from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class TranscriptSegmentSchema(BaseModel):
    start: float = Field(..., ge=0.0)
    end: float = Field(..., gt=0.0)
    text: str = Field(..., min_length=1)


class TranscriptImportRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=255)
    language: str = Field(default="en", max_length=40)
    segments: List[TranscriptSegmentSchema] = Field(..., min_length=1)


class UpdateClipRequest(BaseModel):
    title: Optional[str] = Field(default=None, min_length=2, max_length=255)
    start_seconds: Optional[float] = Field(default=None, ge=0.0)
    end_seconds: Optional[float] = Field(default=None, gt=0.0)
    hook: Optional[str] = None
    caption: Optional[str] = None
    platform: Optional[str] = None


class AnalyzeVideoRequest(BaseModel):
    allow_preview_fallback: bool = False


class VideoClipResponse(BaseModel):
    id: int
    video_id: int
    title: str
    start_seconds: float
    end_seconds: float
    transcript_excerpt: str
    reason_selected: str
    hook: str
    caption: str
    platform: str
    export_status: str
    download_ready: bool = False
    created_at: datetime


class VideoTranscriptResponse(BaseModel):
    id: int
    language: str
    full_text: str
    segments_json: List[TranscriptSegmentSchema]
    transcription_source: str
    created_at: datetime


class UploadedVideoResponse(BaseModel):
    id: int
    title: str
    original_filename: str
    mime_type: str
    size_bytes: int
    duration_seconds: float
    processing_status: str
    pipeline_notes: str
    created_at: datetime
    transcript: Optional[VideoTranscriptResponse] = None
    clips: List[VideoClipResponse] = Field(default_factory=list)
