import asyncio
import logging
from pathlib import Path
import re
from typing import Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload, sessionmaker

from app.api.routes.audio import _serialize_audio
from app.core.config import settings
from app.core.database import get_db
from app.core.rate_limit import rate_limit_dependency
from app.core.security import get_current_user
from app.models.analytics import UsageRecord
from app.models.content import ContentItem
from app.models.media_production import GeneratedAudio, VideoProject
from app.models.user import User
from app.schemas.media_production import (
    CreateVideoProjectRequest,
    StockVideoClipItem,
    UpdateVideoProjectRequest,
    VideoProjectResponse,
)
from app.services.dashboard_service import is_ffmpeg_available
from app.services.stock_video_service import (
    COVERR_ATTRIBUTION_CREDIT,
    COVERR_ATTRIBUTION_URL,
    StockVideoError,
    stock_video_service,
    validate_external_video_url,
)
from app.services.video_assembly_service import (
    VideoAssemblyError,
    assemble_narrated_video,
    delete_assembled_video_file,
)

logger = logging.getLogger("creatoros.video_studio")

router = APIRouter(prefix="/video-studio", tags=["AI Video Production"])

_media_limit = rate_limit_dependency("media_render", lambda: settings.RATE_LIMIT_AI_PER_MINUTE)

_project_locks: Dict[int, asyncio.Lock] = {}
_active_tasks: Dict[int, asyncio.Task] = {}


def _get_project_lock(project_id: int) -> asyncio.Lock:
    lock = _project_locks.get(project_id)
    if lock is None:
        lock = asyncio.Lock()
        _project_locks[project_id] = lock
    return lock


def _serialize_project(project: VideoProject) -> VideoProjectResponse:
    ready = (
        project.status == "completed"
        and bool(project.output_file_path)
        and Path(project.output_file_path).exists()
    )
    clips = [StockVideoClipItem(**c) for c in (project.selected_clips_json or [])]
    return VideoProjectResponse(
        id=project.id,
        content_item_id=project.content_item_id,
        audio_id=project.audio_id,
        title=project.title,
        script_text=project.script_text,
        aspect_ratio=project.aspect_ratio,
        transition_style=project.transition_style,
        selected_clips=clips,
        status=project.status,
        progress_percent=project.progress_percent,
        progress_message=project.progress_message,
        output_ready=ready,
        output_duration_seconds=project.output_duration_seconds,
        output_size_bytes=project.output_size_bytes,
        attribution_summary=project.attribution_summary,
        error_message=project.error_message,
        audio=_serialize_audio(project.audio) if project.audio else None,
        created_at=project.created_at,
        updated_at=project.updated_at,
    )


def _validate_selected_clips(clips: List[StockVideoClipItem]) -> List[dict]:
    cleaned: List[dict] = []
    for clip in clips:
        try:
            provider = stock_video_service.get_provider(clip.provider)
            validate_external_video_url(
                clip.download_url,
                allow_cdn_redirect=False,
                allowed_hosts=provider.allowed_media_hosts(allow_cdn_redirect=False),
            )
        except StockVideoError as exc:
            raise HTTPException(status_code=400, detail=exc.message) from exc
        item_dict = clip.model_dump()
        if not item_dict.get("attribution_text"):
            author = item_dict.get("author_name") or "Contributor"
            item_dict["attribution_text"] = f"Video by {author} on {provider.provider_name.capitalize()}"
        cleaned.append(item_dict)
    return cleaned


def _build_attribution_summary(clips: List[dict]) -> str:
    seen: List[str] = []
    for c in clips:
        text = str(c.get("attribution_text") or "").strip()
        src = str(c.get("source_url") or "").strip()
        entry = f"{text} ({src})" if src and text else (text or src)
        if entry and entry not in seen:
            seen.append(entry)
    return " | ".join(seen)


def _safe_video_filename(title: str, project_id: int) -> str:
    slug = re.sub(r"[^A-Za-z0-9_-]+", "_", (title or "").strip()).strip("_")[:50]
    return f"{slug or f'creatoros_video_{project_id}'}.mp4"


def _verify_refs(
    db: Session,
    user_id: int,
    content_item_id: Optional[int],
    audio_id: Optional[int],
) -> None:
    if content_item_id is not None:
        item = db.scalar(
            select(ContentItem).where(
                ContentItem.id == content_item_id,
                ContentItem.user_id == user_id,
            )
        )
        if not item:
            raise HTTPException(status_code=404, detail="Referenced content item not found.")
    if audio_id is not None:
        audio = db.scalar(
            select(GeneratedAudio).where(
                GeneratedAudio.id == audio_id,
                GeneratedAudio.user_id == user_id,
            )
        )
        if not audio:
            raise HTTPException(status_code=404, detail="Referenced generated audio not found.")


async def _run_background_assembly(
    project_id: int,
    user_id: int,
    session_factory: sessionmaker,
) -> None:
    lock = _get_project_lock(project_id)
    async with lock:
        def _load_job():
            with session_factory() as s:
                proj = s.scalar(
                    select(VideoProject)
                    .options(selectinload(VideoProject.audio))
                    .where(VideoProject.id == project_id, VideoProject.user_id == user_id)
                )
                if not proj or not proj.audio:
                    return None
                return {
                    "audio_path": Path(proj.audio.file_path),
                    "audio_duration": proj.audio.duration_seconds,
                    "clips": list(proj.selected_clips_json or []),
                    "aspect_ratio": proj.aspect_ratio,
                    "transition_style": proj.transition_style,
                    "old_output": proj.output_file_path,
                    "plan_id": s.scalar(select(User.plan_id).where(User.id == user_id)),
                }

        job = await asyncio.to_thread(_load_job)
        if not job:
            return

        async def _update_progress(status_val: str, pct: int, msg: str) -> None:
            def _write():
                with session_factory() as s:
                    proj = s.get(VideoProject, project_id)
                    if proj:
                        proj.status = status_val
                        proj.progress_percent = pct
                        proj.progress_message = msg[:255]
                        s.commit()

            await asyncio.to_thread(_write)

        try:
            out_path, safe_name, out_dur, out_size = await assemble_narrated_video(
                audio_path=job["audio_path"],
                audio_duration_hint=job["audio_duration"],
                selected_clips=job["clips"],
                aspect_ratio=job["aspect_ratio"],
                transition_style=job["transition_style"],
                progress_cb=_update_progress,
            )

            def _mark_complete():
                with session_factory() as s:
                    proj = s.get(VideoProject, project_id)
                    if proj:
                        proj.status = "completed"
                        proj.progress_percent = 100
                        proj.progress_message = "Final video assembled and ready for preview & download."
                        proj.output_file_path = str(out_path)
                        proj.output_safe_filename = safe_name
                        proj.output_duration_seconds = out_dur
                        proj.output_size_bytes = out_size
                        proj.error_message = ""
                        s.add(
                            UsageRecord(
                                user_id=user_id,
                                plan_id=job["plan_id"],
                                action_type="video_assembly",
                                units=1,
                                metadata_json={
                                    "project_id": project_id,
                                    "clips_count": len(job["clips"]),
                                    "duration_seconds": out_dur,
                                },
                            )
                        )
                        s.commit()

            await asyncio.to_thread(_mark_complete)
            if job["old_output"] and job["old_output"] != str(out_path):
                delete_assembled_video_file(job["old_output"])

        except VideoAssemblyError as exc:
            logger.warning("Video project %s assembly failed: %s", project_id, exc.message)

            def _mark_failed():
                with session_factory() as s:
                    proj = s.get(VideoProject, project_id)
                    if proj:
                        proj.status = "failed"
                        proj.progress_percent = 0
                        proj.progress_message = (
                            "Assembly failed. Your audio and clip selections are preserved."
                        )
                        proj.error_message = exc.message
                        s.commit()

            await asyncio.to_thread(_mark_failed)
        except Exception as exc:
            logger.exception("Unexpected error assembling video project %s: %s", project_id, type(exc).__name__)

            def _mark_unexpected_fail():
                with session_factory() as s:
                    proj = s.get(VideoProject, project_id)
                    if proj:
                        proj.status = "failed"
                        proj.progress_percent = 0
                        proj.progress_message = (
                            "Unexpected rendering error. Your selections are preserved."
                        )
                        proj.error_message = f"Video assembly failed ({type(exc).__name__})."
                        s.commit()

            await asyncio.to_thread(_mark_unexpected_fail)


@router.get("/capabilities")
def video_studio_capabilities(_current_user: User = Depends(get_current_user)):
    return {
        "ffmpeg_available": is_ffmpeg_available(),
        "edge_tts_available": True,
        "stock_video_provider": stock_video_service.default_provider_name,
        "coverr_configured": stock_video_service.is_configured,
        "attribution_credit": COVERR_ATTRIBUTION_CREDIT,
        "attribution_url": COVERR_ATTRIBUTION_URL,
        "max_stock_clip_mb": settings.MAX_STOCK_CLIP_MB,
        "aspect_ratios": ["9:16", "16:9", "1:1"],
        "transitions": ["crossfade", "none"],
    }


@router.get("/projects", response_model=List[VideoProjectResponse])
def list_video_projects(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = db.scalars(
        select(VideoProject)
        .options(selectinload(VideoProject.audio))
        .where(VideoProject.user_id == current_user.id)
        .order_by(VideoProject.updated_at.desc())
        .limit(40)
    ).all()
    return [_serialize_project(p) for p in rows]


@router.post("/projects", response_model=VideoProjectResponse, status_code=201)
def create_video_project(
    payload: CreateVideoProjectRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _verify_refs(db, current_user.id, payload.content_item_id, payload.audio_id)
    cleaned_clips = _validate_selected_clips(payload.selected_clips)

    project = VideoProject(
        user_id=current_user.id,
        content_item_id=payload.content_item_id,
        audio_id=payload.audio_id,
        title=payload.title.strip(),
        script_text=payload.script_text,
        aspect_ratio=payload.aspect_ratio,
        transition_style=payload.transition_style,
        selected_clips_json=cleaned_clips,
        attribution_summary=_build_attribution_summary(cleaned_clips),
        status="draft",
        progress_percent=0,
        progress_message="Project draft ready.",
    )
    db.add(project)
    db.commit()

    loaded = db.scalar(
        select(VideoProject)
        .options(selectinload(VideoProject.audio))
        .where(VideoProject.id == project.id)
    )
    assert loaded is not None
    return _serialize_project(loaded)


@router.get("/projects/{project_id}", response_model=VideoProjectResponse)
def get_video_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = db.scalar(
        select(VideoProject)
        .options(selectinload(VideoProject.audio))
        .where(VideoProject.id == project_id, VideoProject.user_id == current_user.id)
    )
    if not project:
        raise HTTPException(status_code=404, detail="Video project not found.")
    return _serialize_project(project)


@router.patch("/projects/{project_id}", response_model=VideoProjectResponse)
def update_video_project(
    project_id: int,
    payload: UpdateVideoProjectRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = db.scalar(
        select(VideoProject)
        .options(selectinload(VideoProject.audio))
        .where(VideoProject.id == project_id, VideoProject.user_id == current_user.id)
    )
    if not project:
        raise HTTPException(status_code=404, detail="Video project not found.")
    if project.status in ("queued", "downloading_clips", "rendering"):
        raise HTTPException(
            status_code=409,
            detail="Cannot edit project while video rendering is in progress.",
        )

    _verify_refs(db, current_user.id, payload.content_item_id, payload.audio_id)

    if payload.title is not None:
        project.title = payload.title.strip()
    if payload.content_item_id is not None:
        project.content_item_id = payload.content_item_id
    if payload.clear_audio:
        project.audio_id = None
    elif payload.audio_id is not None:
        project.audio_id = payload.audio_id
    if payload.script_text is not None:
        project.script_text = payload.script_text
    if payload.aspect_ratio is not None:
        project.aspect_ratio = payload.aspect_ratio
    if payload.transition_style is not None:
        project.transition_style = payload.transition_style
    if payload.selected_clips is not None:
        cleaned_clips = _validate_selected_clips(payload.selected_clips)
        project.selected_clips_json = cleaned_clips
        project.attribution_summary = _build_attribution_summary(cleaned_clips)

    db.commit()
    loaded = db.scalar(
        select(VideoProject)
        .options(selectinload(VideoProject.audio))
        .where(VideoProject.id == project.id)
    )
    assert loaded is not None
    return _serialize_project(loaded)


@router.post(
    "/projects/{project_id}/render",
    response_model=VideoProjectResponse,
    status_code=status.HTTP_202_ACCEPTED,
    dependencies=[Depends(_media_limit)],
)
async def render_video_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = db.scalar(
        select(VideoProject)
        .options(selectinload(VideoProject.audio))
        .where(VideoProject.id == project_id, VideoProject.user_id == current_user.id)
    )
    if not project:
        raise HTTPException(status_code=404, detail="Video project not found.")
    if project.status in ("queued", "downloading_clips", "rendering"):
        raise HTTPException(
            status_code=409,
            detail="Video assembly is already running for this project.",
        )
    if not is_ffmpeg_available():
        raise HTTPException(
            status_code=422,
            detail="FFmpeg is not installed on this host. Cannot assemble final MP4 video.",
        )
    if not project.audio_id or not project.audio or project.audio.user_id != current_user.id:
        raise HTTPException(
            status_code=400,
            detail="Generate and attach an Edge TTS narration audio track before rendering.",
        )
    if project.audio.status != "ready" or not project.audio.file_path or not Path(project.audio.file_path).exists():
        raise HTTPException(
            status_code=400,
            detail="Attached narration audio file is missing or not ready.",
        )
    if not project.selected_clips_json or len(project.selected_clips_json) == 0:
        raise HTTPException(
            status_code=400,
            detail="Select at least one stock video clip before assembling the final video.",
        )

    project.status = "queued"
    project.progress_percent = 5
    project.progress_message = "Queued for video assembly…"
    project.error_message = ""
    project.attribution_summary = _build_attribution_summary(project.selected_clips_json)
    db.commit()
    db.refresh(project)

    session_factory = sessionmaker(
        bind=db.get_bind(),
        autocommit=False,
        autoflush=False,
        future=True,
    )
    task = asyncio.create_task(
        _run_background_assembly(project.id, current_user.id, session_factory)
    )
    _active_tasks[project.id] = task
    task.add_done_callback(lambda _t: _active_tasks.pop(project.id, None))

    return _serialize_project(project)


@router.get("/projects/{project_id}/file")
def stream_or_download_final_video(
    project_id: int,
    download: bool = Query(default=False),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = db.scalar(
        select(VideoProject).where(
            VideoProject.id == project_id,
            VideoProject.user_id == current_user.id,
        )
    )
    if not project:
        raise HTTPException(status_code=404, detail="Video project not found.")
    if project.status != "completed" or not project.output_file_path:
        raise HTTPException(
            status_code=409,
            detail="Final video has not finished assembling yet.",
        )
    file_path = Path(project.output_file_path)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Assembled video file is missing on disk.")

    disposition = "attachment" if download else "inline"
    return FileResponse(
        path=file_path,
        media_type="video/mp4",
        filename=_safe_video_filename(project.title, project.id),
        content_disposition_type=disposition,
    )


@router.delete("/projects/{project_id}")
def delete_video_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = db.scalar(
        select(VideoProject).where(
            VideoProject.id == project_id,
            VideoProject.user_id == current_user.id,
        )
    )
    if not project:
        raise HTTPException(status_code=404, detail="Video project not found.")
    if project.status in ("queued", "downloading_clips", "rendering"):
        raise HTTPException(
            status_code=409,
            detail="Cannot delete a project while rendering is active.",
        )
    old_output = project.output_file_path
    db.delete(project)
    db.commit()
    delete_assembled_video_file(old_output)
    return {"deleted": True, "id": project_id}
