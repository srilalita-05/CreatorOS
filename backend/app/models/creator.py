from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class CreatorProfile(Base):
    __tablename__ = "creator_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True, nullable=False
    )
    creator_name: Mapped[str] = mapped_column(String(150), nullable=False)
    niche: Mapped[str] = mapped_column(String(150), nullable=False)
    sub_niches: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    target_audience: Mapped[str] = mapped_column(Text, nullable=False)
    audience_age_range: Mapped[str] = mapped_column(String(64), default="18-30", nullable=False)
    experience_level: Mapped[str] = mapped_column(String(64), default="intermediate", nullable=False)
    bio_summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="creator_profile")


class CreatorPreference(Base):
    __tablename__ = "creator_preferences"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True, nullable=False
    )
    preferred_language: Mapped[str] = mapped_column(String(80), default="English", nullable=False)
    secondary_languages: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    content_tone: Mapped[str] = mapped_column(String(120), default="Practical & engaging", nullable=False)
    preferred_formats: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    main_platforms: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    posting_frequency: Mapped[str] = mapped_column(String(80), default="3x per week", nullable=False)
    growth_goals: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    topics_to_avoid: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    inspiration_accounts: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    preferred_video_length: Mapped[str] = mapped_column(String(80), default="45-90 seconds", nullable=False)
    extra_directives: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="creator_preferences")


class SocialAccount(Base):
    __tablename__ = "social_accounts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    platform: Mapped[str] = mapped_column(String(40), nullable=False)
    handle: Mapped[str] = mapped_column(String(150), default="", nullable=False)
    connection_status: Mapped[str] = mapped_column(
        String(40), default="planned_only", nullable=False
    )  # planned_only | oauth_pending | connected
    is_primary: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    metadata_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    user: Mapped["User"] = relationship(back_populates="social_accounts")
