from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class SocialAccountInput(BaseModel):
    platform: str = Field(..., min_length=1, max_length=40)
    handle: str = Field(default="", max_length=150)


class OnboardingUpsertRequest(BaseModel):
    creator_name: str = Field(..., min_length=1, max_length=150)
    niche: str = Field(..., min_length=2, max_length=150)
    sub_niches: List[str] = Field(default_factory=list)
    target_audience: str = Field(..., min_length=2, max_length=1000)
    audience_age_range: str = Field(default="18-30", max_length=64)
    preferred_language: str = Field(default="English", max_length=80)
    secondary_languages: List[str] = Field(default_factory=list)
    content_tone: str = Field(default="Practical & engaging", max_length=120)
    preferred_formats: List[str] = Field(default_factory=list)
    main_platforms: List[str] = Field(..., min_length=1)
    posting_frequency: str = Field(default="3x per week", max_length=80)
    growth_goals: List[str] = Field(default_factory=list)
    experience_level: str = Field(default="intermediate", max_length=64)
    topics_to_avoid: List[str] = Field(default_factory=list)
    inspiration_accounts: List[str] = Field(default_factory=list)
    preferred_video_length: str = Field(default="45-90 seconds", max_length=80)
    bio_summary: str = Field(default="", max_length=2000)
    social_handles: List[SocialAccountInput] = Field(default_factory=list)


class SocialAccountResponse(BaseModel):
    id: int
    platform: str
    handle: str
    connection_status: str
    is_primary: bool

    model_config = {"from_attributes": True}


class OnboardingResponse(BaseModel):
    onboarding_completed: bool
    creator_name: str
    niche: str
    sub_niches: List[str]
    target_audience: str
    audience_age_range: str
    preferred_language: str
    secondary_languages: List[str]
    content_tone: str
    preferred_formats: List[str]
    main_platforms: List[str]
    posting_frequency: str
    growth_goals: List[str]
    experience_level: str
    topics_to_avoid: List[str]
    inspiration_accounts: List[str]
    preferred_video_length: str
    bio_summary: str
    social_accounts: List[SocialAccountResponse] = Field(default_factory=list)
    memory_sync_status: Optional[str] = None
    updated_at: Optional[datetime] = None
