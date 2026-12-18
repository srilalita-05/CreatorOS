from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field

AgentStatus = Literal["pending", "running", "completed", "failed", "needs_review"]


class AgentHandoff(BaseModel):
    agent_name: str
    task_id: str
    status: AgentStatus
    structured_output: Dict[str, Any] = Field(default_factory=dict)
    evidence_or_memory_refs: List[str] = Field(default_factory=list)
    validation_warnings: List[str] = Field(default_factory=list)
    next_recommended_action: str = ""
    model_used: str = ""
    tokens_used: int = 0
    duration_ms: int = 0
    error_message: str = ""
    error_status_code: int = 0


# --- Specialized Agent Output Contracts ---


class CreatorIntelligenceOutput(BaseModel):
    creator_profile_summary: str
    audience_description: str
    content_style: str
    strategy_constraints: List[str] = Field(default_factory=list)
    confidence: float = Field(default=0.8, ge=0.0, le=1.0)
    supporting_evidence: List[str] = Field(default_factory=list)


class TopicOpportunity(BaseModel):
    title: str
    angle: str
    suggested_format: str
    target_platform: str
    relevance_explanation: str
    source_type: str = "ai_generated_suggestions"


class ResearchTrendOutput(BaseModel):
    topic_opportunities: List[TopicOpportunity] = Field(..., min_length=1)
    content_gaps: List[str] = Field(default_factory=list)
    source_disclaimer: str = (
        "Generated via Groq reasoning using creator profile and Hindsight memory (no live external trend scraper connected)."
    )


class ContentStrategyOutput(BaseModel):
    content_pillars: List[str] = Field(default_factory=list)
    weekly_themes: List[str] = Field(default_factory=list)
    platform_priorities: List[str] = Field(default_factory=list)
    recommended_formats: List[str] = Field(default_factory=list)
    posting_frequency: str = ""
    calendar_suggestions: List[str] = Field(default_factory=list)
    anti_repetition_notes: List[str] = Field(default_factory=list)


class ScriptWriterOutput(BaseModel):
    title: str
    opening_hook: str
    storytelling_sequence: List[str] = Field(default_factory=list)
    main_script: str
    practical_examples: List[str] = Field(default_factory=list)
    call_to_action: str
    estimated_duration: str = "45-60s"
    language_used: str = "English"


class PlatformPackage(BaseModel):
    platform: str
    format: str
    hook: str
    caption_or_post: str
    length_guidance: str
    cta: str
    hashtags: List[str] = Field(default_factory=list)


class PlatformAdaptationOutput(BaseModel):
    core_topic: str
    packages: List[PlatformPackage] = Field(..., min_length=1)


class BrandVoiceOutput(BaseModel):
    brand_score: int = Field(..., ge=0, le=100)
    tone_match: str
    vocabulary_fit: str
    language_accuracy: str
    audience_suitability: str
    repetitiveness_check: str
    issues_found: List[str] = Field(default_factory=list)
    suggested_corrections: List[str] = Field(default_factory=list)
    approved: bool = True


class SuggestedClipSchema(BaseModel):
    title: str
    start_seconds: float = Field(..., ge=0.0)
    end_seconds: float = Field(..., gt=0.0)
    reason_selected: str
    hook: str
    caption: str
    platform: str = "Instagram Reels"


class VideoIntelligenceOutput(BaseModel):
    summary: str
    clips: List[SuggestedClipSchema] = Field(default_factory=list)


class PerformanceLearningOutput(BaseModel):
    what_works: List[str] = Field(default_factory=list)
    needs_improvement: List[str] = Field(default_factory=list)
    possible_explanations: List[str] = Field(default_factory=list)
    suggested_experiments: List[str] = Field(default_factory=list)
    future_strategy_changes: List[str] = Field(default_factory=list)
    durable_memory_lesson: str
    data_caveat: str


# --- API Request / Response Schemas ---


class OrchestratorRunRequest(BaseModel):
    workflow_type: Literal[
        "idea_discovery",
        "script_generation",
        "cross_platform_campaign",
        "full_autonomous_pipeline",
        "performance_learning",
    ] = "full_autonomous_pipeline"
    request_text: str = Field(..., min_length=3, max_length=2000)
    target_platforms: List[str] = Field(default_factory=lambda: ["Instagram", "YouTube", "LinkedIn", "X"])
    content_format: str = "Reel Script"
    language_override: Optional[str] = None
    tone_override: Optional[str] = None
    allow_preview_fallback: bool = False


class AgentMessageResponse(BaseModel):
    id: int
    step_order: int
    agent_name: str
    task_id: str
    status: str
    input_summary: str
    output_summary: str
    structured_output: Dict[str, Any]
    evidence_refs: List[str]
    validation_warnings: List[str]
    next_recommended_action: str
    model_used: str
    tokens_used: int
    duration_ms: int
    error_message: str
    created_at: datetime


class AgentRunResponse(BaseModel):
    id: int
    workflow_type: str
    request_text: str
    status: str
    selected_agents: List[str]
    input_summary: str
    output_summary: str
    memory_operations: List[Dict[str, Any]]
    memory_used_summary: str
    total_duration_ms: int
    error_message: str
    error_status_code: int = 0
    final_output_json: Dict[str, Any]
    created_at: datetime
    completed_at: Optional[datetime] = None
    messages: List[AgentMessageResponse] = Field(default_factory=list)
