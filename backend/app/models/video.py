from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class UploadedVideo(Base):
    __tablename__ = "uploaded_videos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    safe_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(512), default="", nullable=False)
    mime_type: Mapped[str] = mapped_column(String(120), default="video/mp4", nullable=False)
    size_bytes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    duration_seconds: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    processing_status: Mapped[str] = mapped_column(
        String(64), default="uploaded", nullable=False
    )  # uploaded | transcript_ready | analyzed | unavailable_ffmpeg | failed
    pipeline_notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    transcript: Mapped[Optional["VideoTranscript"]] = relationship(
        back_populates="video", uselist=False, cascade="all, delete-orphan"
    )
    clips: Mapped[list["VideoClip"]] = relationship(
        back_populates="video", cascade="all, delete-orphan"
    )


class VideoTranscript(Base):
    __tablename__ = "video_transcripts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    video_id: Mapped[int] = mapped_column(
        ForeignKey("uploaded_videos.id", ondelete="CASCADE"), unique=True, index=True, nullable=False
    )
    language: Mapped[str] = mapped_column(String(40), default="en", nullable=False)
    full_text: Mapped[str] = mapped_column(Text, nullable=False)
    segments_json: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    transcription_source: Mapped[str] = mapped_column(
        String(80), default="user_provided_transcript", nullable=False
    )  # groq_whisper | user_provided_transcript
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    video: Mapped["UploadedVideo"] = relationship(back_populates="transcript")


class VideoClip(Base):
    __tablename__ = "video_clips"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    video_id: Mapped[int] = mapped_column(
        ForeignKey("uploaded_videos.id", ondelete="CASCADE"), index=True, nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    start_seconds: Mapped[float] = mapped_column(Float, nullable=False)
    end_seconds: Mapped[float] = mapped_column(Float, nullable=False)
    transcript_excerpt: Mapped[str] = mapped_column(Text, default="", nullable=False)
    reason_selected: Mapped[str] = mapped_column(Text, default="", nullable=False)
    hook: Mapped[str] = mapped_column(Text, default="", nullable=False)
    caption: Mapped[str] = mapped_column(Text, default="", nullable=False)
    platform: Mapped[str] = mapped_column(String(40), default="Instagram Reels", nullable=False)
    clip_file_path: Mapped[str] = mapped_column(String(512), default="", nullable=False)
    export_status: Mapped[str] = mapped_column(
        String(64), default="suggested", nullable=False
    )  # suggested | ready_for_download | ffmpeg_unavailable | failed
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    video: Mapped["UploadedVideo"] = relationship(back_populates="clips")
