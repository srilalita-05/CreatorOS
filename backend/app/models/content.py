from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class ContentIdea(Base):
    __tablename__ = "content_ideas"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    angle: Mapped[str] = mapped_column(Text, default="", nullable=False)
    platform: Mapped[str] = mapped_column(String(40), default="Instagram", nullable=False)
    suggested_format: Mapped[str] = mapped_column(String(80), default="Short Video / Reel", nullable=False)
    relevance_explanation: Mapped[str] = mapped_column(Text, default="", nullable=False)
    source_label: Mapped[str] = mapped_column(
        String(64), default="ai_generated_suggestions", nullable=False
    )
    memory_used_summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    status: Mapped[str] = mapped_column(
        String(40), default="suggested", nullable=False
    )  # suggested | accepted | rejected | converted
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class ContentItem(Base):
    __tablename__ = "content_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    idea_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("content_ideas.id", ondelete="SET NULL"), nullable=True
    )
    agent_run_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("agent_runs.id", ondelete="SET NULL"), nullable=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    topic: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    platform: Mapped[str] = mapped_column(String(40), default="Instagram", nullable=False)
    content_type: Mapped[str] = mapped_column(String(64), default="reel_script", nullable=False)
    language: Mapped[str] = mapped_column(String(80), default="English", nullable=False)
    tone: Mapped[str] = mapped_column(String(120), default="Practical", nullable=False)
    hook: Mapped[str] = mapped_column(Text, default="", nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    cta: Mapped[str] = mapped_column(Text, default="", nullable=False)
    hashtags: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    status: Mapped[str] = mapped_column(
        String(40), default="draft", nullable=False
    )  # draft | approved | archived | published_verified
    contributing_agents: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    memory_used_summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    generation_source: Mapped[str] = mapped_column(
        String(64), default="groq_llm", nullable=False
    )  # groq_llm | offline_structural_preview | manual
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    versions: Mapped[list["ContentVersion"]] = relationship(
        back_populates="content_item", cascade="all, delete-orphan"
    )
    feedback_entries: Mapped[list["ContentFeedback"]] = relationship(
        back_populates="content_item", cascade="all, delete-orphan"
    )


class ContentVersion(Base):
    __tablename__ = "content_versions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    content_item_id: Mapped[int] = mapped_column(
        ForeignKey("content_items.id", ondelete="CASCADE"), index=True, nullable=False
    )
    version_number: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    hook: Mapped[str] = mapped_column(Text, default="", nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    cta: Mapped[str] = mapped_column(Text, default="", nullable=False)
    change_summary: Mapped[str] = mapped_column(String(255), default="Saved edit", nullable=False)
    created_by_agent: Mapped[str] = mapped_column(String(80), default="user", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    content_item: Mapped["ContentItem"] = relationship(back_populates="versions")


class ContentFeedback(Base):
    __tablename__ = "content_feedback"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    content_item_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("content_items.id", ondelete="CASCADE"), index=True, nullable=True
    )
    rating: Mapped[int] = mapped_column(Integer, nullable=False)  # 1-5
    verdict: Mapped[str] = mapped_column(
        String(40), default="edited", nullable=False
    )  # accepted | edited | rejected
    what_worked: Mapped[str] = mapped_column(Text, default="", nullable=False)
    what_to_improve: Mapped[str] = mapped_column(Text, default="", nullable=False)
    directive_text: Mapped[str] = mapped_column(Text, default="", nullable=False)
    learned_lesson: Mapped[str] = mapped_column(Text, default="", nullable=False)
    retained_in_memory: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    memory_status_note: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    content_item: Mapped[Optional["ContentItem"]] = relationship(back_populates="feedback_entries")
