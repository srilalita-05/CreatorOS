from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class GeneratedAudio(Base):
    __tablename__ = "generated_audio"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    content_item_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("content_items.id", ondelete="SET NULL"), index=True, nullable=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    source_text: Mapped[str] = mapped_column(Text, nullable=False)
    voice: Mapped[str] = mapped_column(String(120), nullable=False)
    language: Mapped[str] = mapped_column(String(80), default="en-US", nullable=False)
    rate: Mapped[str] = mapped_column(String(24), default="+0%", nullable=False)
    pitch: Mapped[str] = mapped_column(String(24), default="+0Hz", nullable=False)
    file_path: Mapped[str] = mapped_column(String(512), default="", nullable=False)
    safe_filename: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    mime_type: Mapped[str] = mapped_column(String(80), default="audio/mpeg", nullable=False)
    size_bytes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    duration_seconds: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    status: Mapped[str] = mapped_column(
        String(40), default="ready", nullable=False
    )  # ready | failed
    error_message: Mapped[str] = mapped_column(Text, default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    video_projects: Mapped[list["VideoProject"]] = relationship(back_populates="audio")


class VideoProject(Base):
    __tablename__ = "video_projects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    content_item_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("content_items.id", ondelete="SET NULL"), index=True, nullable=True
    )
    audio_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("generated_audio.id", ondelete="SET NULL"), index=True, nullable=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    script_text: Mapped[str] = mapped_column(Text, default="", nullable=False)
    aspect_ratio: Mapped[str] = mapped_column(String(20), default="9:16", nullable=False)
    transition_style: Mapped[str] = mapped_column(String(32), default="crossfade", nullable=False)
    selected_clips_json: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    status: Mapped[str] = mapped_column(
        String(40), default="draft", nullable=False
    )  # draft | queued | downloading_clips | rendering | completed | failed
    progress_percent: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    progress_message: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    output_file_path: Mapped[str] = mapped_column(String(512), default="", nullable=False)
    output_safe_filename: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    output_duration_seconds: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    output_size_bytes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    attribution_summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    error_message: Mapped[str] = mapped_column(Text, default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    audio: Mapped[Optional["GeneratedAudio"]] = relationship(back_populates="video_projects")
