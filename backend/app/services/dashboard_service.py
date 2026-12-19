import os
from pathlib import Path
import shutil
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.agent_memory import AgentRun, MemoryEvent
from app.models.analytics import ContentSchedule, UsageRecord
from app.models.content import ContentIdea, ContentItem
from app.models.creator import CreatorPreference, CreatorProfile
from app.models.user import User
from app.models.video import UploadedVideo
from app.schemas.dashboard import (
    DashboardAgentRunItem,
    DashboardContentSummary,
    DashboardIdeaItem,
    DashboardOverviewResponse,
    DashboardProfileSummary,
    DashboardScheduleItem,
    IntegrationStatusSummary,
    MemoryStatusSummary,
    UsageSummary,
)


def resolve_ffmpeg_binary() -> Optional[str]:
    configured = (settings.FFMPEG_PATH or "ffmpeg").strip()
    found = shutil.which(configured)
    if found:
        return found
    if os.name == "nt" and configured.lower() in ("ffmpeg", "ffmpeg.exe"):
        local_app = os.environ.get("LOCALAPPDATA", "")
        if local_app:
            winget_root = Path(local_app) / "Microsoft" / "WinGet" / "Packages"
            if winget_root.exists():
                for candidate in winget_root.glob("Gyan.FFmpeg*/*/bin/ffmpeg.exe"):
                    if candidate.is_file():
                        return str(candidate)
    return None


def resolve_ffprobe_binary() -> Optional[str]:
    configured = (getattr(settings, "FFPROBE_PATH", "") or "ffprobe").strip()
    found = shutil.which(configured)
    if found:
        return found
    ffmpeg_bin = resolve_ffmpeg_binary()
    if ffmpeg_bin:
        sibling = Path(ffmpeg_bin).with_name(
            "ffprobe.exe" if ffmpeg_bin.lower().endswith(".exe") else "ffprobe"
        )
        if sibling.is_file():
            return str(sibling)
    return None


def is_ffmpeg_available() -> bool:
    return resolve_ffmpeg_binary() is not None


def get_dashboard_overview(
    db: Session,
    user: User,
    hindsight_connected: bool = False,
    hindsight_hint: str = "Configure HINDSIGHT_API_URL to enable Hindsight memory server.",
) -> DashboardOverviewResponse:
    profile = db.scalar(select(CreatorProfile).where(CreatorProfile.user_id == user.id))
    prefs = db.scalar(select(CreatorPreference).where(CreatorPreference.user_id == user.id))

    profile_summary = None
    if profile and prefs:
        profile_summary = DashboardProfileSummary(
            creator_name=profile.creator_name,
            niche=profile.niche,
            preferred_language=prefs.preferred_language,
            content_tone=prefs.content_tone,
            main_platforms=prefs.main_platforms or [],
            growth_goals=prefs.growth_goals or [],
            posting_frequency=prefs.posting_frequency,
            onboarding_completed=user.onboarding_completed,
        )

    ideas = db.scalars(
        select(ContentIdea)
        .where(ContentIdea.user_id == user.id)
        .order_by(ContentIdea.created_at.desc())
        .limit(6)
    ).all()

    now = datetime.now(timezone.utc)
    schedules = db.scalars(
        select(ContentSchedule)
        .where(ContentSchedule.user_id == user.id)
        .where(ContentSchedule.scheduled_for >= now)
        .order_by(ContentSchedule.scheduled_for.asc())
        .limit(6)
    ).all()
    if not schedules:
        schedules = db.scalars(
            select(ContentSchedule)
            .where(ContentSchedule.user_id == user.id)
            .order_by(ContentSchedule.scheduled_for.desc())
            .limit(5)
        ).all()

    runs = db.scalars(
        select(AgentRun)
        .where(AgentRun.user_id == user.id)
        .order_by(AgentRun.created_at.desc())
        .limit(6)
    ).all()

    contents = db.scalars(
        select(ContentItem)
        .where(ContentItem.user_id == user.id)
        .order_by(ContentItem.updated_at.desc())
        .limit(6)
    ).all()

    bank_id = f"{settings.HINDSIGHT_BANK_ID_PREFIX}_user_{user.id}"
    total_events = db.scalar(
        select(func.count(MemoryEvent.id)).where(MemoryEvent.user_id == user.id)
    ) or 0
    synced_events = db.scalar(
        select(func.count(MemoryEvent.id)).where(
            MemoryEvent.user_id == user.id, MemoryEvent.hindsight_synced.is_(True)
        )
    ) or 0
    last_event = db.scalar(
        select(MemoryEvent)
        .where(MemoryEvent.user_id == user.id)
        .order_by(MemoryEvent.created_at.desc())
        .limit(1)
    )

    hindsight_configured = bool(settings.HINDSIGHT_API_URL.strip())
    if hindsight_connected:
        status_label = "Hindsight Connected"
    elif hindsight_configured:
        status_label = "Hindsight Server Offline (Local DB Active)"
    else:
        status_label = "Hindsight Unconfigured"

    memory_status = MemoryStatusSummary(
        bank_id=bank_id,
        hindsight_configured=hindsight_configured,
        hindsight_connected=hindsight_connected,
        status_label=status_label,
        total_events_logged=total_events,
        synced_hindsight_events=synced_events,
        last_memory_summary=last_event.summary if last_event else "No memory events recorded yet.",
        configuration_hint=hindsight_hint,
    )

    ai_runs_used = db.scalar(
        select(func.count(AgentRun.id)).where(AgentRun.user_id == user.id)
    ) or 0
    tokens_used = db.scalar(
        select(func.coalesce(func.sum(UsageRecord.units), 0)).where(
            UsageRecord.user_id == user.id,
            UsageRecord.action_type.in_(["llm_tokens", "groq_tokens"]),
        )
    ) or 0
    videos_processed = db.scalar(
        select(func.count(UploadedVideo.id)).where(UploadedVideo.user_id == user.id)
    ) or 0

    usage_summary = UsageSummary(
        plan_name=user.plan.name if user.plan else "Creator Free",
        monthly_ai_runs_used=ai_runs_used,
        monthly_ai_runs_limit=user.plan.monthly_ai_runs_limit if user.plan else 150,
        tokens_used=int(tokens_used),
        videos_processed=videos_processed,
    )

    integrations = IntegrationStatusSummary(
        gemini_configured=bool(settings.GEMINI_API_KEY.strip()),
        gemini_model=settings.GEMINI_MODEL,
        groq_configured=bool(settings.GROQ_API_KEY.strip()),
        groq_model=settings.GROQ_WHISPER_MODEL,
        hindsight_configured=hindsight_configured,
        hindsight_connected=hindsight_connected,
        ffmpeg_available=is_ffmpeg_available(),
        edge_tts_available=True,
        pixabay_configured=bool(settings.PIXABAY_API_KEY.strip()),
    )

    return DashboardOverviewResponse(
        user_full_name=user.full_name,
        is_demo=user.is_demo,
        profile_summary=profile_summary,
        recommended_ideas=[
            DashboardIdeaItem(
                id=i.id,
                title=i.title,
                platform=i.platform,
                suggested_format=i.suggested_format,
                relevance_explanation=i.relevance_explanation,
                source_label=i.source_label,
                memory_used_summary=i.memory_used_summary,
                status=i.status,
                created_at=i.created_at,
            )
            for i in ideas
        ],
        upcoming_schedule=[
            DashboardScheduleItem(
                id=s.id,
                title=s.title,
                platform=s.platform,
                scheduled_for=s.scheduled_for,
                lifecycle_status=s.lifecycle_status,
                is_demo=s.is_demo,
            )
            for s in schedules
        ],
        recent_agent_activity=[
            DashboardAgentRunItem(
                id=r.id,
                workflow_type=r.workflow_type,
                status=r.status,
                selected_agents=r.selected_agents or [],
                memory_used_summary=r.memory_used_summary,
                total_duration_ms=r.total_duration_ms,
                created_at=r.created_at,
            )
            for r in runs
        ],
        recent_content=[
            DashboardContentSummary(
                id=c.id,
                title=c.title,
                platform=c.platform,
                content_type=c.content_type,
                status=c.status,
                generation_source=c.generation_source,
                is_demo=c.is_demo,
                updated_at=c.updated_at,
            )
            for c in contents
        ],
        memory_status=memory_status,
        usage_summary=usage_summary,
        integrations=integrations,
    )
