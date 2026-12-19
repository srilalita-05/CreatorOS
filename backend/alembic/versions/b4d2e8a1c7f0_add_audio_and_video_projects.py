"""add_audio_and_video_projects

Revision ID: b4d2e8a1c7f0
Revises: 9c1f2a7b3d4e
Create Date: 2026-12-19 12:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b4d2e8a1c7f0'
down_revision: Union[str, Sequence[str], None] = '9c1f2a7b3d4e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        'generated_audio',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('content_item_id', sa.Integer(), nullable=True),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('source_text', sa.Text(), nullable=False),
        sa.Column('voice', sa.String(length=120), nullable=False),
        sa.Column('language', sa.String(length=80), nullable=False),
        sa.Column('rate', sa.String(length=24), nullable=False),
        sa.Column('pitch', sa.String(length=24), nullable=False),
        sa.Column('file_path', sa.String(length=512), nullable=False),
        sa.Column('safe_filename', sa.String(length=255), nullable=False),
        sa.Column('mime_type', sa.String(length=80), nullable=False),
        sa.Column('size_bytes', sa.Integer(), nullable=False),
        sa.Column('duration_seconds', sa.Float(), nullable=False),
        sa.Column('status', sa.String(length=40), nullable=False),
        sa.Column('error_message', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['content_item_id'], ['content_items.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    with op.batch_alter_table('generated_audio', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_generated_audio_content_item_id'), ['content_item_id'], unique=False)
        batch_op.create_index(batch_op.f('ix_generated_audio_id'), ['id'], unique=False)
        batch_op.create_index(batch_op.f('ix_generated_audio_user_id'), ['user_id'], unique=False)

    op.create_table(
        'video_projects',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('content_item_id', sa.Integer(), nullable=True),
        sa.Column('audio_id', sa.Integer(), nullable=True),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('script_text', sa.Text(), nullable=False),
        sa.Column('aspect_ratio', sa.String(length=20), nullable=False),
        sa.Column('transition_style', sa.String(length=32), nullable=False),
        sa.Column('selected_clips_json', sa.JSON(), nullable=False),
        sa.Column('status', sa.String(length=40), nullable=False),
        sa.Column('progress_percent', sa.Integer(), nullable=False),
        sa.Column('progress_message', sa.String(length=255), nullable=False),
        sa.Column('output_file_path', sa.String(length=512), nullable=False),
        sa.Column('output_safe_filename', sa.String(length=255), nullable=False),
        sa.Column('output_duration_seconds', sa.Float(), nullable=False),
        sa.Column('output_size_bytes', sa.Integer(), nullable=False),
        sa.Column('attribution_summary', sa.Text(), nullable=False),
        sa.Column('error_message', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['audio_id'], ['generated_audio.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['content_item_id'], ['content_items.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    with op.batch_alter_table('video_projects', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_video_projects_audio_id'), ['audio_id'], unique=False)
        batch_op.create_index(batch_op.f('ix_video_projects_content_item_id'), ['content_item_id'], unique=False)
        batch_op.create_index(batch_op.f('ix_video_projects_id'), ['id'], unique=False)
        batch_op.create_index(batch_op.f('ix_video_projects_user_id'), ['user_id'], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table('video_projects', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_video_projects_user_id'))
        batch_op.drop_index(batch_op.f('ix_video_projects_id'))
        batch_op.drop_index(batch_op.f('ix_video_projects_content_item_id'))
        batch_op.drop_index(batch_op.f('ix_video_projects_audio_id'))

    op.drop_table('video_projects')
    with op.batch_alter_table('generated_audio', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_generated_audio_user_id'))
        batch_op.drop_index(batch_op.f('ix_generated_audio_id'))
        batch_op.drop_index(batch_op.f('ix_generated_audio_content_item_id'))

    op.drop_table('generated_audio')
