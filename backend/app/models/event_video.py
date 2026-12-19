from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class EventProject(Base):
    __tablename__ = "event_projects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    event_name: Mapped[str] = mapped_column(String(255), nullable=False)
    event_description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    event_date: Mapped[str] = mapped_column(String(120), default="", nullable=False)
    event_location: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    organizer: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    highlights: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    target_duration_seconds: Mapped[int] = mapped_column(Integer, default=60, nullable=False)
    aspect_ratio: Mapped[str] = mapped_column(String(20), default="9:16", nullable=False)
    style_preset: Mapped[str] = mapped_column(String(64), default="professional", nullable=False)
    custom_instructions: Mapped[str] = mapped_column(Text, default="", nullable=False)
    audio_mode: Mapped[str] = mapped_column(
        String(40), default="narration_and_music", nullable=False
    )  # narration_only | music_only | narration_and_music | silent
    narration_source: Mapped[str] = mapped_column(
        String(40), default="auto", nullable=False
    )  # auto | uploaded_voiceover | edge_tts | none
    voiceover_asset_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    music_asset_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    logo_asset_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    tts_audio_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("generated_audio.id", ondelete="SET NULL"), nullable=True
    )
    music_track_key: Mapped[str] = mapped_column(String(80), default="", nullable=False)
    tts_voice: Mapped[str] = mapped_column(String(120), default="en-US-AriaNeural", nullable=False)
    include_original_audio: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    captions_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    include_title_cards: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    use_event_logo: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    brand_color: Mapped[str] = mapped_column(String(32), default="#4F46E5", nullable=False)
    storyboard_edl_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    status: Mapped[str] = mapped_column(
        String(40), default="draft", nullable=False
    )  # draft | queued | extracting_scenes | analyzing_footage | planning_storyboard | storyboard_ready | preparing_audio | rendering | finalizing | completed | failed
    progress_percent: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    progress_stage: Mapped[str] = mapped_column(String(120), default="draft", nullable=False)
    progress_message: Mapped[str] = mapped_column(String(500), default="Project draft ready.", nullable=False)
    output_file_path: Mapped[str] = mapped_column(String(512), default="", nullable=False)
    output_safe_filename: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    subtitle_file_path: Mapped[str] = mapped_column(String(512), default="", nullable=False)
    output_duration_seconds: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    output_size_bytes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    output_metadata_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    error_message: Mapped[str] = mapped_column(Text, default="", nullable=False)
    agent_run_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("agent_runs.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    assets: Mapped[list["ProjectMediaAsset"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
        order_by="ProjectMediaAsset.sort_order, ProjectMediaAsset.id",
    )
    scenes: Mapped[list["ProjectDetectedScene"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
        order_by="ProjectDetectedScene.media_asset_id, ProjectDetectedScene.start_seconds",
    )
    jobs: Mapped[list["EventJob"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
        order_by="EventJob.created_at.desc()",
    )


class ProjectMediaAsset(Base):
    __tablename__ = "project_media_assets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    event_project_id: Mapped[int] = mapped_column(
        ForeignKey("event_projects.id", ondelete="CASCADE"), index=True, nullable=False
    )
    asset_kind: Mapped[str] = mapped_column(
        String(32), nullable=False
    )  # video | voiceover | music | logo
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    safe_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(512), nullable=False)
    file_hash: Mapped[str] = mapped_column(String(64), default="", nullable=False)
    mime_type: Mapped[str] = mapped_column(String(120), default="", nullable=False)
    size_bytes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    duration_seconds: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    width: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    height: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    fps: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    video_codec: Mapped[str] = mapped_column(String(64), default="", nullable=False)
    audio_codec: Mapped[str] = mapped_column(String(64), default="", nullable=False)
    has_video_stream: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    has_audio_stream: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    thumbnail_path: Mapped[str] = mapped_column(String(512), default="", nullable=False)
    validation_status: Mapped[str] = mapped_column(
        String(40), default="valid", nullable=False
    )  # valid | corrupted | unsupported
    analysis_status: Mapped[str] = mapped_column(
        String(40), default="pending", nullable=False
    )  # pending | extracting | transcribing | analyzing | analyzed | failed
    transcript_text: Mapped[str] = mapped_column(Text, default="", nullable=False)
    transcript_segments_json: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    analysis_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    error_message: Mapped[str] = mapped_column(Text, default="", nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    project: Mapped["EventProject"] = relationship(back_populates="assets")
    scenes: Mapped[list["ProjectDetectedScene"]] = relationship(
        back_populates="media_asset",
        cascade="all, delete-orphan",
        order_by="ProjectDetectedScene.scene_index",
    )


class ProjectDetectedScene(Base):
    __tablename__ = "project_detected_scenes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    event_project_id: Mapped[int] = mapped_column(
        ForeignKey("event_projects.id", ondelete="CASCADE"), index=True, nullable=False
    )
    media_asset_id: Mapped[int] = mapped_column(
        ForeignKey("project_media_assets.id", ondelete="CASCADE"), index=True, nullable=False
    )
    scene_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    start_seconds: Mapped[float] = mapped_column(Float, nullable=False)
    end_seconds: Mapped[float] = mapped_column(Float, nullable=False)
    activity_type: Mapped[str] = mapped_column(String(80), default="general_event", nullable=False)
    visual_description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    transcript_excerpt: Mapped[str] = mapped_column(Text, default="", nullable=False)
    relevance_score: Mapped[float] = mapped_column(Float, default=0.5, nullable=False)
    has_audible_speech: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    recommended_crop_mode: Mapped[str] = mapped_column(String(20), default="crop", nullable=False)
    keyframe_paths: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    suggested_caption: Mapped[str] = mapped_column(Text, default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    project: Mapped["EventProject"] = relationship(back_populates="scenes")
    media_asset: Mapped["ProjectMediaAsset"] = relationship(back_populates="scenes")


class EventJob(Base):
    __tablename__ = "event_jobs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    event_project_id: Mapped[int] = mapped_column(
        ForeignKey("event_projects.id", ondelete="CASCADE"), index=True, nullable=False
    )
    job_type: Mapped[str] = mapped_column(
        String(40), nullable=False
    )  # analyze | storyboard | render | full_pipeline
    status: Mapped[str] = mapped_column(
        String(40), default="queued", nullable=False
    )  # queued | running | completed | failed | interrupted
    progress_percent: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    stage: Mapped[str] = mapped_column(String(80), default="queued", nullable=False)
    message: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    max_attempts: Mapped[int] = mapped_column(Integer, default=2, nullable=False)
    payload_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    error_message: Mapped[str] = mapped_column(Text, default="", nullable=False)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )

    project: Mapped["EventProject"] = relationship(back_populates="jobs")
