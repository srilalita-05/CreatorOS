from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field

ScheduleStatus = Literal[
    "planned",
    "scheduled_internal",
    "submitted_external",
    "published_verified",
]


class CreateScheduleRequest(BaseModel):
    content_item_id: Optional[int] = None
    title: str = Field(..., min_length=2, max_length=255)
    platform: str = Field(..., min_length=1, max_length=40)
    scheduled_for: datetime
    lifecycle_status: ScheduleStatus = "scheduled_internal"
    notes: str = Field(default="", max_length=1000)


class UpdateScheduleRequest(BaseModel):
    title: Optional[str] = Field(default=None, min_length=2, max_length=255)
    platform: Optional[str] = Field(default=None, min_length=1, max_length=40)
    scheduled_for: Optional[datetime] = None
    lifecycle_status: Optional[ScheduleStatus] = None
    notes: Optional[str] = Field(default=None, max_length=1000)


class ScheduleResponse(BaseModel):
    id: int
    content_item_id: Optional[int]
    title: str
    platform: str
    scheduled_for: datetime
    lifecycle_status: str
    notes: str
    external_post_id: str
    is_demo: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class CreateAnalyticsRecordRequest(BaseModel):
    content_item_id: Optional[int] = None
    platform: str = Field(..., min_length=1, max_length=40)
    content_format: str = Field(default="Reel", max_length=64)
    views: int = Field(default=0, ge=0)
    likes: int = Field(default=0, ge=0)
    comments: int = Field(default=0, ge=0)
    shares: int = Field(default=0, ge=0)
    saves: int = Field(default=0, ge=0)
    watch_time_seconds: float = Field(default=0.0, ge=0.0)
    ctr_percent: float = Field(default=0.0, ge=0.0, le=100.0)
    notes: str = Field(default="", max_length=500)


class AnalyticsRecordResponse(BaseModel):
    id: int
    content_item_id: Optional[int]
    platform: str
    content_format: str
    views: int
    likes: int
    comments: int
    shares: int
    saves: int
    watch_time_seconds: float
    ctr_percent: float
    recorded_date: datetime
    is_sample_demo: bool
    notes: str

    model_config = {"from_attributes": True}


class LearningTriggerRequest(BaseModel):
    question: str = Field(
        default="What content patterns work best and what should my strategy emphasize next week?",
        min_length=5,
        max_length=500,
    )
    allow_preview_fallback: bool = False
