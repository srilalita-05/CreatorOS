from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class DashboardProfileSummary(BaseModel):
    creator_name: str
    niche: str
    preferred_language: str
    content_tone: str
    main_platforms: List[str]
    growth_goals: List[str]
    posting_frequency: str
    onboarding_completed: bool


class DashboardIdeaItem(BaseModel):
    id: int
    title: str
    platform: str
    suggested_format: str
    relevance_explanation: str
    source_label: str
    memory_used_summary: str
    status: str
    created_at: datetime


class DashboardScheduleItem(BaseModel):
    id: int
    title: str
    platform: str
    scheduled_for: datetime
    lifecycle_status: str
    is_demo: bool


class DashboardAgentRunItem(BaseModel):
    id: int
    workflow_type: str
    status: str
    selected_agents: List[str]
    memory_used_summary: str
    total_duration_ms: int
    created_at: datetime


class DashboardContentSummary(BaseModel):
    id: int
    title: str
    platform: str
    content_type: str
    status: str
    generation_source: str
    is_demo: bool
    updated_at: datetime


class MemoryStatusSummary(BaseModel):
    bank_id: str
    hindsight_configured: bool
    hindsight_connected: bool
    status_label: str
    total_events_logged: int
    synced_hindsight_events: int
    last_memory_summary: str
    configuration_hint: str


class UsageSummary(BaseModel):
    plan_name: str
    monthly_ai_runs_used: int
    monthly_ai_runs_limit: int
    tokens_used: int
    videos_processed: int


class IntegrationStatusSummary(BaseModel):
    gemini_configured: bool
    gemini_model: str
    groq_configured: bool
    groq_model: str
    hindsight_configured: bool
    hindsight_connected: bool
    ffmpeg_available: bool
    edge_tts_available: bool = True
    pixabay_configured: bool = False


class DashboardOverviewResponse(BaseModel):
    user_full_name: str
    is_demo: bool
    profile_summary: Optional[DashboardProfileSummary] = None
    recommended_ideas: List[DashboardIdeaItem]
    upcoming_schedule: List[DashboardScheduleItem]
    recent_agent_activity: List[DashboardAgentRunItem]
    recent_content: List[DashboardContentSummary]
    memory_status: MemoryStatusSummary
    usage_summary: UsageSummary
    integrations: IntegrationStatusSummary
