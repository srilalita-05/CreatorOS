import logging
from pathlib import Path
import re
from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload, sessionmaker

from app.core.config import settings
from app.core.database import get_db
from app.core.rate_limit import rate_limit_dependency
from app.core.security import get_current_user
from app.llm.gemini_client import gemini_service
from app.llm.groq_client import groq_service
from app.models.event_video import (
    EventJob,
    EventProject,
    ProjectDetectedScene,
    ProjectMediaAsset,
)
from app.models.user import User
from app.schemas.event_video import (
    AssetKindType,
    EventAnalyzeRequest,
    EventJobResponse,
    EventProjectCreateRequest,
    EventProjectResponse,
    EventProjectUpdateRequest,
    EventRenderRequest,
    EventStoryboardGenerateRequest,
    EventStoryboardUpdateRequest,
    ProjectDetectedSceneResponse,
    ProjectMediaAssetResponse,
)
from app.services.audio_mix_service import ensure_bundled_music_tracks
from app.services.dashboard_service import is_ffmpeg_available
from app.services.event_pipeline_service import (
    run_event_analysis_worker,
    run_event_render_worker,
    run_event_storyboard_worker,
)
from app.services.job_runner import ACTIVE_EVENT_STATUSES, job_runner
from app.services.media_ingest_service import (
    cleanup_asset_files,
    cleanup_project_storage,
    ingest_event_media_asset,
)

logger = logging.getLogger("creatoros.event_projects")

router = APIRouter(prefix="/event-projects", tags=["Event Reel Agent"])

_media_limit = rate_limit_dependency("media_event", lambda: settings.RATE_LIMIT_MEDIA_PER_MINUTE)


def _serialize_scene(scene: ProjectDetectedScene) -> ProjectDetectedSceneResponse:
    return ProjectDetectedSceneResponse(
        id=scene.id,
        media_asset_id=scene.media_asset_id,
        scene_index=scene.scene_index,
        start_seconds=scene.start_seconds,
        end_seconds=scene.end_seconds,
        activity_type=scene.activity_type,
        visual_description=scene.visual_description,
        transcript_excerpt=scene.transcript_excerpt,
        relevance_score=scene.relevance_score,
        has_audible_speech=scene.has_audible_speech,
        recommended_crop_mode=scene.recommended_crop_mode,
        suggested_caption=scene.suggested_caption,
        keyframes_count=len(scene.keyframe_paths or []),
        created_at=scene.created_at,
    )


def _serialize_asset(asset: ProjectMediaAsset) -> ProjectMediaAssetResponse:
    thumb_ready = bool(asset.thumbnail_path) and Path(asset.thumbnail_path).exists()
    analysis_summary = str((asset.analysis_json or {}).get("overall_summary") or "")
    return ProjectMediaAssetResponse(
        id=asset.id,
        event_project_id=asset.event_project_id,
        asset_kind=asset.asset_kind,
        original_filename=asset.original_filename,
        mime_type=asset.mime_type,
        size_bytes=asset.size_bytes,
        duration_seconds=asset.duration_seconds,
        width=asset.width,
        height=asset.height,
        fps=asset.fps,
        video_codec=asset.video_codec,
        audio_codec=asset.audio_codec,
        has_video_stream=asset.has_video_stream,
        has_audio_stream=asset.has_audio_stream,
        thumbnail_ready=thumb_ready,
        validation_status=asset.validation_status,
        analysis_status=asset.analysis_status,
        transcript_text=asset.transcript_text,
        analysis_summary=analysis_summary,
        error_message=asset.error_message,
        sort_order=asset.sort_order,
        scenes=[_serialize_scene(s) for s in (asset.scenes or [])],
        created_at=asset.created_at,
        updated_at=asset.updated_at,
    )


def _serialize_job(job: EventJob) -> EventJobResponse:
    return EventJobResponse(
        id=job.id,
        event_project_id=job.event_project_id,
        job_type=job.job_type,
        status=job.status,
        progress_percent=job.progress_percent,
        stage=job.stage,
        message=job.message,
        attempts=job.attempts,
        max_attempts=job.max_attempts,
        error_message=job.error_message,
        started_at=job.started_at,
        completed_at=job.completed_at,
        created_at=job.created_at,
        updated_at=job.updated_at,
    )


def _serialize_project(project: EventProject) -> EventProjectResponse:
    out_ready = (
        project.status == "completed"
        and bool(project.output_file_path)
        and Path(project.output_file_path).exists()
    )
    sub_ready = bool(project.subtitle_file_path) and Path(project.subtitle_file_path).exists()
    latest_job = project.jobs[0] if project.jobs else None
    return EventProjectResponse(
        id=project.id,
        event_name=project.event_name,
        event_description=project.event_description,
        event_date=project.event_date,
        event_location=project.event_location,
        organizer=project.organizer,
        highlights=list(project.highlights or []),
        target_duration_seconds=project.target_duration_seconds,
        aspect_ratio=project.aspect_ratio,
        style_preset=project.style_preset,
        custom_instructions=project.custom_instructions,
        audio_mode=project.audio_mode,
        narration_source=project.narration_source,
        voiceover_asset_id=project.voiceover_asset_id,
        music_asset_id=project.music_asset_id,
        logo_asset_id=project.logo_asset_id,
        tts_audio_id=project.tts_audio_id,
        music_track_key=project.music_track_key,
        tts_voice=project.tts_voice,
        include_original_audio=project.include_original_audio,
        captions_enabled=project.captions_enabled,
        include_title_cards=project.include_title_cards,
        use_event_logo=project.use_event_logo,
        brand_color=project.brand_color,
        storyboard_edl=dict(project.storyboard_edl_json or {}),
        status=project.status,
        progress_percent=project.progress_percent,
        progress_stage=project.progress_stage,
        progress_message=project.progress_message,
        output_ready=out_ready,
        subtitle_ready=sub_ready,
        output_duration_seconds=project.output_duration_seconds,
        output_size_bytes=project.output_size_bytes,
        output_metadata=dict(project.output_metadata_json or {}),
        error_message=project.error_message,
        agent_run_id=project.agent_run_id,
        assets=[_serialize_asset(a) for a in (project.assets or [])],
        latest_job=_serialize_job(latest_job) if latest_job else None,
        created_at=project.created_at,
        updated_at=project.updated_at,
    )


def _load_owned_project(db: Session, project_id: int, user_id: int) -> EventProject:
    project = db.scalar(
        select(EventProject)
        .options(
            selectinload(EventProject.assets).selectinload(ProjectMediaAsset.scenes),
            selectinload(EventProject.jobs),
        )
        .where(EventProject.id == project_id, EventProject.user_id == user_id)
    )
    if not project:
        raise HTTPException(status_code=404, detail="Event video project not found.")
    return project


def _safe_filename(name: str, fallback: str, ext: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9_-]+", "_", (name or "").strip()).strip("_")[:50]
    return f"{slug or fallback}{ext}"


@router.get("/capabilities")
def event_reel_capabilities(_current_user: User = Depends(get_current_user)):
    tracks = ensure_bundled_music_tracks()
    return {
        "ffmpeg_available": is_ffmpeg_available(),
        "gemini_configured": gemini_service.is_configured,
        "gemini_model": settings.GEMINI_MODEL,
        "groq_whisper_configured": groq_service.is_configured,
        "edge_tts_available": True,
        "max_project_videos": settings.MAX_PROJECT_VIDEOS,
        "max_video_file_mb": settings.MAX_VIDEO_FILE_MB,
        "max_audio_upload_mb": settings.MAX_AUDIO_UPLOAD_MB,
        "max_logo_upload_mb": settings.MAX_LOGO_UPLOAD_MB,
        "max_keyframes_per_video": settings.MAX_KEYFRAMES_PER_VIDEO,
        "queue_status": job_runner.active_counts(),
        "aspect_ratios": ["9:16", "16:9", "1:1"],
        "styles": ["professional", "cinematic", "energetic", "documentary", "social_highlight"],
        "audio_modes": ["narration_only", "music_only", "narration_and_music", "silent"],
        "bundled_music_tracks": [
            {"key": t["key"], "title": t["title"], "mood": t["mood"]}
            for t in tracks
        ],
    }


@router.get("/music-tracks")
def list_bundled_music_tracks(_current_user: User = Depends(get_current_user)):
    tracks = ensure_bundled_music_tracks()
    return [
        {"key": t["key"], "title": t["title"], "mood": t["mood"], "available": t["available"]}
        for t in tracks
    ]


@router.get("", response_model=List[EventProjectResponse])
def list_event_projects(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = db.scalars(
        select(EventProject)
        .options(
            selectinload(EventProject.assets).selectinload(ProjectMediaAsset.scenes),
            selectinload(EventProject.jobs),
        )
        .where(EventProject.user_id == current_user.id)
        .order_by(EventProject.updated_at.desc())
        .limit(40)
    ).all()
    return [_serialize_project(r) for r in rows]


@router.post("", response_model=EventProjectResponse, status_code=201)
def create_event_project(
    payload: EventProjectCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    highlights = [h.strip() for h in payload.highlights if h and h.strip()][:20]
    project = EventProject(
        user_id=current_user.id,
        event_name=payload.event_name.strip(),
        event_description=payload.event_description.strip(),
        event_date=payload.event_date.strip(),
        event_location=payload.event_location.strip(),
        organizer=payload.organizer.strip(),
        highlights=highlights,
        target_duration_seconds=payload.target_duration_seconds,
        aspect_ratio=payload.aspect_ratio,
        style_preset=payload.style_preset,
        custom_instructions=payload.custom_instructions.strip(),
        audio_mode=payload.audio_mode,
        narration_source=payload.narration_source,
        music_track_key=payload.music_track_key.strip(),
        tts_voice=payload.tts_voice.strip(),
        include_original_audio=payload.include_original_audio,
        captions_enabled=payload.captions_enabled,
        include_title_cards=payload.include_title_cards,
        use_event_logo=payload.use_event_logo,
        brand_color=payload.brand_color,
        status="draft",
        progress_percent=0,
        progress_stage="draft",
        progress_message="Event project created. Upload event videos and optional media assets.",
    )
    db.add(project)
    db.commit()
    loaded = _load_owned_project(db, project.id, current_user.id)
    return _serialize_project(loaded)


@router.get("/{project_id}", response_model=EventProjectResponse)
def get_event_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = _load_owned_project(db, project_id, current_user.id)
    return _serialize_project(project)


@router.patch("/{project_id}", response_model=EventProjectResponse)
def update_event_project(
    project_id: int,
    payload: EventProjectUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = _load_owned_project(db, project_id, current_user.id)
    if project.status in ACTIVE_EVENT_STATUSES and job_runner.is_project_active(project.id):
        raise HTTPException(
            status_code=409,
            detail="Cannot edit project while background processing is actively running.",
        )

    asset_by_id = {a.id: a for a in project.assets}

    if payload.event_name is not None:
        project.event_name = payload.event_name.strip()
    if payload.event_description is not None:
        project.event_description = payload.event_description.strip()
    if payload.event_date is not None:
        project.event_date = payload.event_date.strip()
    if payload.event_location is not None:
        project.event_location = payload.event_location.strip()
    if payload.organizer is not None:
        project.organizer = payload.organizer.strip()
    if payload.highlights is not None:
        project.highlights = [h.strip() for h in payload.highlights if h and h.strip()][:20]
    if payload.target_duration_seconds is not None:
        project.target_duration_seconds = payload.target_duration_seconds
    if payload.aspect_ratio is not None:
        project.aspect_ratio = payload.aspect_ratio
    if payload.style_preset is not None:
        project.style_preset = payload.style_preset
    if payload.custom_instructions is not None:
        project.custom_instructions = payload.custom_instructions.strip()
    if payload.audio_mode is not None:
        project.audio_mode = payload.audio_mode
    if payload.narration_source is not None:
        project.narration_source = payload.narration_source
    if payload.music_track_key is not None:
        project.music_track_key = payload.music_track_key.strip()
    if payload.tts_voice is not None:
        project.tts_voice = payload.tts_voice.strip()
    if payload.include_original_audio is not None:
        project.include_original_audio = payload.include_original_audio
    if payload.captions_enabled is not None:
        project.captions_enabled = payload.captions_enabled
    if payload.include_title_cards is not None:
        project.include_title_cards = payload.include_title_cards
    if payload.use_event_logo is not None:
        project.use_event_logo = payload.use_event_logo
    if payload.brand_color is not None:
        project.brand_color = payload.brand_color

    if payload.clear_voiceover:
        project.voiceover_asset_id = None
    elif payload.voiceover_asset_id is not None:
        target = asset_by_id.get(payload.voiceover_asset_id)
        if not target or target.asset_kind != "voiceover":
            raise HTTPException(status_code=404, detail="Referenced voiceover asset not found in project.")
        project.voiceover_asset_id = target.id

    if payload.clear_music:
        project.music_asset_id = None
    elif payload.music_asset_id is not None:
        target = asset_by_id.get(payload.music_asset_id)
        if not target or target.asset_kind != "music":
            raise HTTPException(status_code=404, detail="Referenced music asset not found in project.")
        project.music_asset_id = target.id

    if payload.clear_logo:
        project.logo_asset_id = None
    elif payload.logo_asset_id is not None:
        target = asset_by_id.get(payload.logo_asset_id)
        if not target or target.asset_kind != "logo":
            raise HTTPException(status_code=404, detail="Referenced logo asset not found in project.")
        project.logo_asset_id = target.id

    db.commit()
    loaded = _load_owned_project(db, project.id, current_user.id)
    return _serialize_project(loaded)


@router.post(
    "/{project_id}/assets",
    response_model=List[ProjectMediaAssetResponse],
    status_code=201,
    dependencies=[Depends(_media_limit)],
)
async def upload_project_assets(
    project_id: int,
    asset_kind: AssetKindType = Form(default="video"),
    files: List[UploadFile] = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = _load_owned_project(db, project_id, current_user.id)
    if project.status in ACTIVE_EVENT_STATUSES and job_runner.is_project_active(project.id):
        raise HTTPException(
            status_code=409,
            detail="Cannot modify media assets while processing is running.",
        )
    if not files:
        raise HTTPException(status_code=400, detail="Select at least one file to upload.")

    existing_videos = [a for a in project.assets if a.asset_kind == "video"]
    if asset_kind == "video":
        if len(existing_videos) + len(files) > settings.MAX_PROJECT_VIDEOS:
            raise HTTPException(
                status_code=400,
                detail=f"Project video limit exceeded. Maximum {settings.MAX_PROJECT_VIDEOS} videos allowed per project.",
            )
    elif len(files) > 1:
        raise HTTPException(
            status_code=400,
            detail=f"Upload one file at a time for asset_kind '{asset_kind}'.",
        )

    created_assets: List[ProjectMediaAsset] = []
    next_order = (max((a.sort_order for a in project.assets), default=-1) + 1)

    for idx, upload_file in enumerate(files):
        ingested = await ingest_event_media_asset(
            file=upload_file,
            project_id=project.id,
            asset_kind=asset_kind,
        )
        asset = ProjectMediaAsset(
            user_id=current_user.id,
            event_project_id=project.id,
            asset_kind=asset_kind,
            original_filename=ingested["original_filename"],
            safe_filename=ingested["safe_filename"],
            file_path=ingested["file_path"],
            file_hash=ingested["file_hash"],
            mime_type=ingested["mime_type"],
            size_bytes=ingested["size_bytes"],
            duration_seconds=ingested["duration_seconds"],
            width=ingested["width"],
            height=ingested["height"],
            fps=ingested["fps"],
            video_codec=ingested["video_codec"],
            audio_codec=ingested["audio_codec"],
            has_video_stream=ingested["has_video_stream"],
            has_audio_stream=ingested["has_audio_stream"],
            thumbnail_path=ingested["thumbnail_path"],
            validation_status=ingested["validation_status"],
            analysis_status="pending" if asset_kind == "video" else "ready",
            sort_order=next_order + idx,
        )
        db.add(asset)
        db.flush()
        created_assets.append(asset)

        if asset_kind == "voiceover":
            project.voiceover_asset_id = asset.id
            if project.narration_source == "auto":
                project.narration_source = "uploaded_voiceover"
        elif asset_kind == "music":
            project.music_asset_id = asset.id
        elif asset_kind == "logo":
            project.logo_asset_id = asset.id

    db.commit()
    for a in created_assets:
        db.refresh(a)
    return [_serialize_asset(a) for a in created_assets]


@router.delete("/{project_id}/assets/{asset_id}")
def delete_project_asset(
    project_id: int,
    asset_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = _load_owned_project(db, project_id, current_user.id)
    if project.status in ACTIVE_EVENT_STATUSES and job_runner.is_project_active(project.id):
        raise HTTPException(
            status_code=409,
            detail="Cannot delete media assets while processing is active.",
        )

    asset = db.scalar(
        select(ProjectMediaAsset)
        .options(selectinload(ProjectMediaAsset.scenes))
        .where(
            ProjectMediaAsset.id == asset_id,
            ProjectMediaAsset.event_project_id == project.id,
            ProjectMediaAsset.user_id == current_user.id,
        )
    )
    if not asset:
        raise HTTPException(status_code=404, detail="Media asset not found.")

    if project.voiceover_asset_id == asset.id:
        project.voiceover_asset_id = None
    if project.music_asset_id == asset.id:
        project.music_asset_id = None
    if project.logo_asset_id == asset.id:
        project.logo_asset_id = None

    kf_paths = []
    for s in asset.scenes:
        kf_paths.extend(s.keyframe_paths or [])
    file_path = asset.file_path
    thumb_path = asset.thumbnail_path

    db.delete(asset)
    db.commit()
    cleanup_asset_files(file_path, thumb_path, kf_paths)
    return {"deleted": True, "asset_id": asset_id}


@router.get("/{project_id}/assets/{asset_id}/thumbnail")
def get_asset_thumbnail(
    project_id: int,
    asset_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    asset = db.scalar(
        select(ProjectMediaAsset).where(
            ProjectMediaAsset.id == asset_id,
            ProjectMediaAsset.event_project_id == project_id,
            ProjectMediaAsset.user_id == current_user.id,
        )
    )
    if not asset:
        raise HTTPException(status_code=404, detail="Media asset not found.")
    if not asset.thumbnail_path or not Path(asset.thumbnail_path).exists():
        raise HTTPException(status_code=404, detail="Thumbnail unavailable for this asset.")
    media_type = asset.mime_type if asset.asset_kind == "logo" and asset.mime_type.startswith("image/") else "image/jpeg"
    return FileResponse(path=Path(asset.thumbnail_path), media_type=media_type)


@router.get("/{project_id}/assets/{asset_id}/file")
def stream_asset_file(
    project_id: int,
    asset_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    asset = db.scalar(
        select(ProjectMediaAsset).where(
            ProjectMediaAsset.id == asset_id,
            ProjectMediaAsset.event_project_id == project_id,
            ProjectMediaAsset.user_id == current_user.id,
        )
    )
    if not asset:
        raise HTTPException(status_code=404, detail="Media asset not found.")
    path = Path(asset.file_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Asset file missing on disk.")
    return FileResponse(
        path=path,
        media_type=asset.mime_type or "application/octet-stream",
        filename=_safe_filename(asset.original_filename, f"asset_{asset.id}", path.suffix),
        content_disposition_type="inline",
    )


@router.post(
    "/{project_id}/analyze",
    response_model=EventProjectResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def analyze_event_project(
    project_id: int,
    payload: EventAnalyzeRequest = EventAnalyzeRequest(),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = _load_owned_project(db, project_id, current_user.id)
    if project.status in ACTIVE_EVENT_STATUSES and job_runner.is_project_active(project.id):
        raise HTTPException(
            status_code=409,
            detail="Background analysis or rendering is already running for this project.",
        )

    videos = [a for a in project.assets if a.asset_kind == "video"]
    if not videos:
        raise HTTPException(
            status_code=400,
            detail="Upload at least one valid video clip before starting analysis.",
        )

    job = EventJob(
        user_id=current_user.id,
        event_project_id=project.id,
        job_type="analyze",
        status="queued",
        progress_percent=5,
        stage="extracting_scenes",
        message=f"Queued multimodal analysis for {len(videos)} video(s)…",
        max_attempts=2,
        payload_json={
            "force_reanalyze": payload.force_reanalyze,
            "allow_preview_fallback": payload.allow_preview_fallback,
        },
    )
    project.status = "queued"
    project.progress_percent = 5
    project.progress_stage = "extracting_scenes"
    project.progress_message = f"Queued multimodal analysis for {len(videos)} video(s)…"
    project.error_message = ""
    db.add(job)
    db.commit()
    db.refresh(job)

    session_factory = sessionmaker(
        bind=db.get_bind(),
        autocommit=False,
        autoflush=False,
        future=True,
    )

    async def _worker(jid: int, pid: int, uid: int, sf: sessionmaker) -> None:
        await run_event_analysis_worker(
            jid,
            pid,
            uid,
            sf,
            force_reanalyze=payload.force_reanalyze,
            allow_preview_fallback=payload.allow_preview_fallback,
        )

    await job_runner.enqueue_event_job(
        job_id=job.id,
        project_id=project.id,
        user_id=current_user.id,
        job_type="analyze",
        session_factory=session_factory,
        worker_fn=_worker,
    )

    loaded = _load_owned_project(db, project.id, current_user.id)
    return _serialize_project(loaded)


@router.post(
    "/{project_id}/storyboard",
    response_model=EventProjectResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def generate_event_storyboard(
    project_id: int,
    payload: EventStoryboardGenerateRequest = EventStoryboardGenerateRequest(),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = _load_owned_project(db, project_id, current_user.id)
    if project.status in ACTIVE_EVENT_STATUSES and job_runner.is_project_active(project.id):
        raise HTTPException(
            status_code=409,
            detail="Background processing is already active for this project.",
        )

    videos = [a for a in project.assets if a.asset_kind == "video"]
    if not videos:
        raise HTTPException(status_code=400, detail="Upload at least one video first.")

    job = EventJob(
        user_id=current_user.id,
        event_project_id=project.id,
        job_type="storyboard",
        status="queued",
        progress_percent=10,
        stage="planning_storyboard",
        message="Queued AI storyboard planning…",
        max_attempts=2,
        payload_json={"allow_preview_fallback": payload.allow_preview_fallback},
    )
    project.status = "queued"
    project.progress_percent = 10
    project.progress_stage = "planning_storyboard"
    project.progress_message = "Queued AI storyboard planning…"
    project.error_message = ""
    db.add(job)
    db.commit()
    db.refresh(job)

    session_factory = sessionmaker(
        bind=db.get_bind(),
        autocommit=False,
        autoflush=False,
        future=True,
    )

    async def _worker(jid: int, pid: int, uid: int, sf: sessionmaker) -> None:
        await run_event_storyboard_worker(
            jid,
            pid,
            uid,
            sf,
            allow_preview_fallback=payload.allow_preview_fallback,
            auto_analyze_if_needed=True,
        )

    await job_runner.enqueue_event_job(
        job_id=job.id,
        project_id=project.id,
        user_id=current_user.id,
        job_type="storyboard",
        session_factory=session_factory,
        worker_fn=_worker,
    )

    loaded = _load_owned_project(db, project.id, current_user.id)
    return _serialize_project(loaded)


@router.patch("/{project_id}/storyboard", response_model=EventProjectResponse)
def update_event_storyboard(
    project_id: int,
    payload: EventStoryboardUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = _load_owned_project(db, project_id, current_user.id)
    if project.status in ACTIVE_EVENT_STATUSES and job_runner.is_project_active(project.id):
        raise HTTPException(
            status_code=409,
            detail="Cannot modify storyboard while processing is running.",
        )

    videos_by_id = {a.id: a for a in project.assets if a.asset_kind == "video"}
    cleaned_slots: List[dict] = []
    for idx, sl in enumerate(payload.timeline_clips):
        asset = videos_by_id.get(sl.asset_id)
        if not asset:
            raise HTTPException(
                status_code=404,
                detail=f"Referenced video asset {sl.asset_id} does not belong to this project.",
            )
        max_d = max(0.5, float(asset.duration_seconds or 5.0))
        if sl.end_seconds <= sl.start_seconds:
            raise HTTPException(
                status_code=400,
                detail=f"Clip #{idx + 1} end_seconds must exceed start_seconds.",
            )
        if sl.end_seconds > max_d + 0.5:
            raise HTTPException(
                status_code=400,
                detail=f"Clip #{idx + 1} end_seconds ({sl.end_seconds}s) exceeds video duration ({max_d:.2f}s).",
            )
        cleaned_slots.append(
            {
                "slot_index": idx,
                "asset_id": asset.id,
                "scene_id": sl.scene_id,
                "start_seconds": round(max(0.0, sl.start_seconds), 2),
                "end_seconds": round(min(max_d, sl.end_seconds), 2),
                "narrative_role": sl.narrative_role,
                "visual_note": sl.visual_note,
                "transition": "none" if idx == 0 else sl.transition,
                "crop_mode": sl.crop_mode,
                "caption": sl.caption,
                "use_clip_audio": bool(sl.use_clip_audio and project.audio_mode != "silent"),
            }
        )

    edl = dict(project.storyboard_edl_json or {})
    if payload.title_card_text is not None:
        edl["title_card_text"] = payload.title_card_text
    if payload.title_card_subtitle is not None:
        edl["title_card_subtitle"] = payload.title_card_subtitle
    if payload.outro_card_text is not None:
        edl["outro_card_text"] = payload.outro_card_text
    if payload.narration_script is not None:
        edl["narration_script"] = (
            ""
            if project.audio_mode in ("music_only", "silent")
            else payload.narration_script
        )
    edl["timeline_clips"] = cleaned_slots
    project.storyboard_edl_json = edl
    if project.status in ("draft", "analyzed", "failed"):
        project.status = "storyboard_ready"
        project.progress_stage = "storyboard_ready"
        project.progress_message = f"Storyboard updated ({len(cleaned_slots)} clips)."
        project.error_message = ""
    db.commit()

    loaded = _load_owned_project(db, project.id, current_user.id)
    return _serialize_project(loaded)


@router.post(
    "/{project_id}/render",
    response_model=EventProjectResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def render_event_project(
    project_id: int,
    payload: EventRenderRequest = EventRenderRequest(),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = _load_owned_project(db, project_id, current_user.id)
    if project.status in ACTIVE_EVENT_STATUSES and job_runner.is_project_active(project.id):
        raise HTTPException(
            status_code=409,
            detail="Event reel rendering or analysis is already active.",
        )
    if not is_ffmpeg_available():
        raise HTTPException(
            status_code=422,
            detail="FFmpeg is not installed on this host. Cannot render event video.",
        )

    videos = [a for a in project.assets if a.asset_kind == "video"]
    if not videos:
        raise HTTPException(
            status_code=400,
            detail="Upload at least one valid video clip before rendering.",
        )
    if not payload.auto_generate_pipeline:
        edl = project.storyboard_edl_json or {}
        if not edl.get("timeline_clips"):
            raise HTTPException(
                status_code=400,
                detail="Generate or edit a storyboard before rendering with auto_generate_pipeline=false.",
            )

    job = EventJob(
        user_id=current_user.id,
        event_project_id=project.id,
        job_type="render",
        status="queued",
        progress_percent=5,
        stage="queued",
        message="Queued for full event reel assembly…",
        max_attempts=2,
        payload_json={
            "allow_preview_fallback": payload.allow_preview_fallback,
            "auto_generate_pipeline": payload.auto_generate_pipeline,
        },
    )
    project.status = "queued"
    project.progress_percent = 5
    project.progress_stage = "queued"
    project.progress_message = "Queued for full event reel assembly…"
    project.error_message = ""
    db.add(job)
    db.commit()
    db.refresh(job)

    session_factory = sessionmaker(
        bind=db.get_bind(),
        autocommit=False,
        autoflush=False,
        future=True,
    )

    async def _worker(jid: int, pid: int, uid: int, sf: sessionmaker) -> None:
        await run_event_render_worker(
            jid,
            pid,
            uid,
            sf,
            allow_preview_fallback=payload.allow_preview_fallback,
            auto_generate_pipeline=payload.auto_generate_pipeline,
        )

    await job_runner.enqueue_event_job(
        job_id=job.id,
        project_id=project.id,
        user_id=current_user.id,
        job_type="render",
        session_factory=session_factory,
        worker_fn=_worker,
    )

    loaded = _load_owned_project(db, project.id, current_user.id)
    return _serialize_project(loaded)


@router.get("/{project_id}/file")
def stream_or_download_event_video(
    project_id: int,
    download: bool = Query(default=False),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = _load_owned_project(db, project_id, current_user.id)
    if project.status != "completed" or not project.output_file_path:
        raise HTTPException(status_code=409, detail="Final event video is not ready yet.")
    file_path = Path(project.output_file_path)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Rendered event video file is missing on disk.")
    disposition = "attachment" if download else "inline"
    return FileResponse(
        path=file_path,
        media_type="video/mp4",
        filename=_safe_filename(project.event_name, f"event_reel_{project.id}", ".mp4"),
        content_disposition_type=disposition,
    )


@router.get("/{project_id}/subtitles.srt")
def download_event_subtitles(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = _load_owned_project(db, project_id, current_user.id)
    if not project.subtitle_file_path:
        raise HTTPException(status_code=404, detail="No subtitle sidecar available for this project.")
    sub_path = Path(project.subtitle_file_path)
    if not sub_path.exists():
        raise HTTPException(status_code=404, detail="Subtitle file missing on disk.")
    return FileResponse(
        path=sub_path,
        media_type="application/x-subrip",
        filename=_safe_filename(project.event_name, f"event_reel_{project.id}", ".srt"),
        content_disposition_type="attachment",
    )


@router.get("/{project_id}/jobs", response_model=List[EventJobResponse])
def list_project_jobs(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _ = _load_owned_project(db, project_id, current_user.id)
    rows = db.scalars(
        select(EventJob)
        .where(EventJob.event_project_id == project_id, EventJob.user_id == current_user.id)
        .order_by(EventJob.created_at.desc())
        .limit(30)
    ).all()
    return [_serialize_job(j) for j in rows]


@router.delete("/{project_id}")
def delete_event_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    project = _load_owned_project(db, project_id, current_user.id)
    if project.status in ACTIVE_EVENT_STATUSES and job_runner.is_project_active(project.id):
        raise HTTPException(
            status_code=409,
            detail="Cannot delete project while background processing is active.",
        )
    out_file = project.output_file_path
    sub_file = project.subtitle_file_path
    db.delete(project)
    db.commit()
    cleanup_project_storage(project_id, out_file, sub_file)
    return {"deleted": True, "id": project_id}
