from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


class GenerateIdeasRequest(BaseModel):
    topic_focus: str = Field(default="Weekly high-retention creator ideas", min_length=3, max_length=400)
    platforms: List[str] = Field(default_factory=lambda: ["Instagram", "YouTube", "LinkedIn"])
    allow_preview_fallback: bool = False


class UpdateIdeaRequest(BaseModel):
    status: Literal["suggested", "accepted", "rejected", "converted"]
    rejection_reason: Optional[str] = Field(default=None, max_length=400)


class ContentIdeaResponse(BaseModel):
    id: int
    title: str
    angle: str
    platform: str
    suggested_format: str
    relevance_explanation: str
    source_label: str
    memory_used_summary: str
    status: str
    is_demo: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class GenerateContentRequest(BaseModel):
    topic: str = Field(..., min_length=3, max_length=500)
    platforms: List[str] = Field(default_factory=lambda: ["Instagram", "YouTube", "LinkedIn", "X"])
    content_format: str = Field(default="Reel Script", max_length=80)
    language: Optional[str] = Field(default=None, max_length=80)
    tone: Optional[str] = Field(default=None, max_length=120)
    include_platform_adaptation: bool = True
    idea_id: Optional[int] = None
    allow_preview_fallback: bool = False


class RegenerateSectionRequest(BaseModel):
    section: Literal["hook", "body", "cta", "hashtags"]
    instruction: str = Field(default="Make it sharper and better aligned with my audience", max_length=400)
    allow_preview_fallback: bool = False


class CreateContentRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=255)
    topic: str = Field(default="", max_length=255)
    platform: str = Field(default="Instagram", max_length=40)
    content_type: str = Field(default="reel_script", max_length=64)
    language: str = Field(default="English", max_length=80)
    tone: str = Field(default="Practical", max_length=120)
    hook: str = Field(default="")
    body: str = Field(..., min_length=3)
    cta: str = Field(default="")
    hashtags: List[str] = Field(default_factory=list)


class UpdateContentRequest(BaseModel):
    title: Optional[str] = Field(default=None, min_length=2, max_length=255)
    hook: Optional[str] = None
    body: Optional[str] = None
    cta: Optional[str] = None
    hashtags: Optional[List[str]] = None
    status: Optional[Literal["draft", "approved", "archived"]] = None
    change_summary: str = Field(default="Edited in Content Studio", max_length=255)


class ContentVersionResponse(BaseModel):
    id: int
    version_number: int
    title: str
    hook: str
    body: str
    cta: str
    change_summary: str
    created_by_agent: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ContentFeedbackRequest(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    verdict: Literal["accepted", "edited", "rejected"] = "accepted"
    what_worked: str = Field(default="", max_length=1000)
    what_to_improve: str = Field(default="", max_length=1000)
    directive_text: str = Field(default="", max_length=1000)


class ContentFeedbackResponse(BaseModel):
    id: int
    content_item_id: Optional[int]
    rating: int
    verdict: str
    what_worked: str
    what_to_improve: str
    directive_text: str
    learned_lesson: str
    retained_in_memory: bool
    memory_status_note: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ContentItemResponse(BaseModel):
    id: int
    idea_id: Optional[int]
    agent_run_id: Optional[int]
    title: str
    topic: str
    platform: str
    content_type: str
    language: str
    tone: str
    hook: str
    body: str
    cta: str
    hashtags: List[str]
    status: str
    contributing_agents: List[str]
    memory_used_summary: str
    generation_source: str
    is_demo: bool
    created_at: datetime
    updated_at: datetime
    duplicate_warning: Optional[str] = None
    reuse_suggestion: Optional[str] = None


class ContentDetailResponse(ContentItemResponse):
    versions: List[ContentVersionResponse] = Field(default_factory=list)
    feedback_entries: List[ContentFeedbackResponse] = Field(default_factory=list)
