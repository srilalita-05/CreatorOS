from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class MemoryRetainRequest(BaseModel):
    content: str = Field(..., min_length=3, max_length=2000)
    context: str = Field(default="creator_preference", max_length=120)
    tags: List[str] = Field(default_factory=list)
    memory_kind: str = Field(default="stored_fact", max_length=40)


class MemoryRecallRequest(BaseModel):
    query: str = Field(..., min_length=2, max_length=500)
    budget: str = Field(default="mid")
    tags: Optional[List[str]] = None


class MemoryReflectRequest(BaseModel):
    query: str = Field(..., min_length=3, max_length=500)
    budget: str = Field(default="mid")
    context: Optional[str] = None


class MemoryCurateRequest(BaseModel):
    new_text: Optional[str] = Field(default=None, max_length=2000)
    invalidate: bool = False
    reason: str = Field(default="Creator correction", max_length=255)


class BeforeAfterDemoRequest(BaseModel):
    topic_prompt: str = Field(
        default="Create an Instagram Reel idea about using AI tools effectively",
        min_length=5,
        max_length=400,
    )
    feedback_text: str = Field(
        default="I prefer Telugu-English explanations. Avoid overly technical introductions. Give practical examples for college students.",
        min_length=5,
        max_length=600,
    )
    allow_preview_fallback: bool = False


class BeforeAfterSessionOutput(BaseModel):
    title: str
    hook: str
    outline: List[str]
    language_style: str
    target_fit_reason: str
    generation_source: str


class BeforeAfterDemoResponse(BaseModel):
    session_1_baseline: BeforeAfterSessionOutput
    feedback_stored: str
    hindsight_retain_synced: bool
    hindsight_recall_synced: bool
    recalled_memories: List[str]
    memory_used_summary: str
    session_2_adapted: BeforeAfterSessionOutput
    what_changed_and_why: str
    hindsight_status_note: str
