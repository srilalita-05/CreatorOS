"""add_event_reel_models

Revision ID: c8f1d2e3a4b5
Revises: b4d2e8a1c7f0
Create Date: 2026-12-19 17:20:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "c8f1d2e3a4b5"
down_revision: Union[str, Sequence[str], None] = "b4d2e8a1c7f0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "event_projects",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("event_name", sa.String(length=255), nullable=False),
        sa.Column("event_description", sa.Text(), nullable=False),
        sa.Column("event_date", sa.String(length=120), nullable=False),
        sa.Column("event_location", sa.String(length=255), nullable=False),
        sa.Column("organizer", sa.String(length=255), nullable=False),
        sa.Column("highlights", sa.JSON(), nullable=False),
        sa.Column("target_duration_seconds", sa.Integer(), nullable=False),
        sa.Column("aspect_ratio", sa.String(length=20), nullable=False),
        sa.Column("style_preset", sa.String(length=64), nullable=False),
        sa.Column("custom_instructions", sa.Text(), nullable=False),
        sa.Column("audio_mode", sa.String(length=40), nullable=False),
        sa.Column("narration_source", sa.String(length=40), nullable=False),
        sa.Column("voiceover_asset_id", sa.Integer(), nullable=True),
        sa.Column("music_asset_id", sa.Integer(), nullable=True),
        sa.Column("logo_asset_id", sa.Integer(), nullable=True),
        sa.Column("tts_audio_id", sa.Integer(), nullable=True),
        sa.Column("music_track_key", sa.String(length=80), nullable=False),
        sa.Column("tts_voice", sa.String(length=120), nullable=False),
        sa.Column("include_original_audio", sa.Boolean(), nullable=False),
        sa.Column("captions_enabled", sa.Boolean(), nullable=False),
        sa.Column("include_title_cards", sa.Boolean(), nullable=False),
        sa.Column("use_event_logo", sa.Boolean(), nullable=False),
        sa.Column("brand_color", sa.String(length=32), nullable=False),
        sa.Column("storyboard_edl_json", sa.JSON(), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("progress_percent", sa.Integer(), nullable=False),
        sa.Column("progress_stage", sa.String(length=120), nullable=False),
        sa.Column("progress_message", sa.String(length=500), nullable=False),
        sa.Column("output_file_path", sa.String(length=512), nullable=False),
        sa.Column("output_safe_filename", sa.String(length=255), nullable=False),
        sa.Column("subtitle_file_path", sa.String(length=512), nullable=False),
        sa.Column("output_duration_seconds", sa.Float(), nullable=False),
        sa.Column("output_size_bytes", sa.Integer(), nullable=False),
        sa.Column("output_metadata_json", sa.JSON(), nullable=False),
        sa.Column("error_message", sa.Text(), nullable=False),
        sa.Column("agent_run_id", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["agent_run_id"], ["agent_runs.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["tts_audio_id"], ["generated_audio.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("event_projects", schema=None) as batch_op:
        batch_op.create_index(batch_op.f("ix_event_projects_id"), ["id"], unique=False)
        batch_op.create_index(batch_op.f("ix_event_projects_user_id"), ["user_id"], unique=False)

    op.create_table(
        "project_media_assets",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("event_project_id", sa.Integer(), nullable=False),
        sa.Column("asset_kind", sa.String(length=32), nullable=False),
        sa.Column("original_filename", sa.String(length=255), nullable=False),
        sa.Column("safe_filename", sa.String(length=255), nullable=False),
        sa.Column("file_path", sa.String(length=512), nullable=False),
        sa.Column("file_hash", sa.String(length=64), nullable=False),
        sa.Column("mime_type", sa.String(length=120), nullable=False),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.Column("duration_seconds", sa.Float(), nullable=False),
        sa.Column("width", sa.Integer(), nullable=False),
        sa.Column("height", sa.Integer(), nullable=False),
        sa.Column("fps", sa.Float(), nullable=False),
        sa.Column("video_codec", sa.String(length=64), nullable=False),
        sa.Column("audio_codec", sa.String(length=64), nullable=False),
        sa.Column("has_video_stream", sa.Boolean(), nullable=False),
        sa.Column("has_audio_stream", sa.Boolean(), nullable=False),
        sa.Column("thumbnail_path", sa.String(length=512), nullable=False),
        sa.Column("validation_status", sa.String(length=40), nullable=False),
        sa.Column("analysis_status", sa.String(length=40), nullable=False),
        sa.Column("transcript_text", sa.Text(), nullable=False),
        sa.Column("transcript_segments_json", sa.JSON(), nullable=False),
        sa.Column("analysis_json", sa.JSON(), nullable=False),
        sa.Column("error_message", sa.Text(), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["event_project_id"], ["event_projects.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("project_media_assets", schema=None) as batch_op:
        batch_op.create_index(batch_op.f("ix_project_media_assets_event_project_id"), ["event_project_id"], unique=False)
        batch_op.create_index(batch_op.f("ix_project_media_assets_id"), ["id"], unique=False)
        batch_op.create_index(batch_op.f("ix_project_media_assets_user_id"), ["user_id"], unique=False)

    op.create_table(
        "project_detected_scenes",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("event_project_id", sa.Integer(), nullable=False),
        sa.Column("media_asset_id", sa.Integer(), nullable=False),
        sa.Column("scene_index", sa.Integer(), nullable=False),
        sa.Column("start_seconds", sa.Float(), nullable=False),
        sa.Column("end_seconds", sa.Float(), nullable=False),
        sa.Column("activity_type", sa.String(length=80), nullable=False),
        sa.Column("visual_description", sa.Text(), nullable=False),
        sa.Column("transcript_excerpt", sa.Text(), nullable=False),
        sa.Column("relevance_score", sa.Float(), nullable=False),
        sa.Column("has_audible_speech", sa.Boolean(), nullable=False),
        sa.Column("recommended_crop_mode", sa.String(length=20), nullable=False),
        sa.Column("keyframe_paths", sa.JSON(), nullable=False),
        sa.Column("suggested_caption", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["event_project_id"], ["event_projects.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["media_asset_id"], ["project_media_assets.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("project_detected_scenes", schema=None) as batch_op:
        batch_op.create_index(batch_op.f("ix_project_detected_scenes_event_project_id"), ["event_project_id"], unique=False)
        batch_op.create_index(batch_op.f("ix_project_detected_scenes_id"), ["id"], unique=False)
        batch_op.create_index(batch_op.f("ix_project_detected_scenes_media_asset_id"), ["media_asset_id"], unique=False)
        batch_op.create_index(batch_op.f("ix_project_detected_scenes_user_id"), ["user_id"], unique=False)

    op.create_table(
        "event_jobs",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("event_project_id", sa.Integer(), nullable=False),
        sa.Column("job_type", sa.String(length=40), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("progress_percent", sa.Integer(), nullable=False),
        sa.Column("stage", sa.String(length=80), nullable=False),
        sa.Column("message", sa.String(length=500), nullable=False),
        sa.Column("attempts", sa.Integer(), nullable=False),
        sa.Column("max_attempts", sa.Integer(), nullable=False),
        sa.Column("payload_json", sa.JSON(), nullable=False),
        sa.Column("error_message", sa.Text(), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["event_project_id"], ["event_projects.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("event_jobs", schema=None) as batch_op:
        batch_op.create_index(batch_op.f("ix_event_jobs_event_project_id"), ["event_project_id"], unique=False)
        batch_op.create_index(batch_op.f("ix_event_jobs_id"), ["id"], unique=False)
        batch_op.create_index(batch_op.f("ix_event_jobs_user_id"), ["user_id"], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    for idx, tbl in [
        ("ix_event_jobs_user_id", "event_jobs"),
        ("ix_event_jobs_id", "event_jobs"),
        ("ix_event_jobs_event_project_id", "event_jobs"),
    ]:
        with op.batch_alter_table(tbl, schema=None) as batch_op:
            batch_op.drop_index(batch_op.f(idx))
    op.drop_table("event_jobs")

    for idx in [
        "ix_project_detected_scenes_user_id",
        "ix_project_detected_scenes_media_asset_id",
        "ix_project_detected_scenes_id",
        "ix_project_detected_scenes_event_project_id",
    ]:
        with op.batch_alter_table("project_detected_scenes", schema=None) as batch_op:
            batch_op.drop_index(batch_op.f(idx))
    op.drop_table("project_detected_scenes")

    for idx in [
        "ix_project_media_assets_user_id",
        "ix_project_media_assets_id",
        "ix_project_media_assets_event_project_id",
    ]:
        with op.batch_alter_table("project_media_assets", schema=None) as batch_op:
            batch_op.drop_index(batch_op.f(idx))
    op.drop_table("project_media_assets")

    for idx in ["ix_event_projects_user_id", "ix_event_projects_id"]:
        with op.batch_alter_table("event_projects", schema=None) as batch_op:
            batch_op.drop_index(batch_op.f(idx))
    op.drop_table("event_projects")
