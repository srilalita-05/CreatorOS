from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.core.database import get_db
from app.core.rate_limit import rate_limit_dependency
from app.core.security import get_current_user
from app.llm.groq_client import GroqServiceError, groq_service
from app.models.analytics import UsageRecord
from app.models.user import User
from app.models.video import UploadedVideo, VideoClip, VideoTranscript
from app.schemas.video import (
    AnalyzeVideoRequest,
    TranscriptImportRequest,
    TranscriptSegmentSchema,
    UpdateClipRequest,
    UploadedVideoResponse,
    VideoClipResponse,
    VideoTranscriptResponse,
)
from app.services.dashboard_service import is_ffmpeg_available
from app.services.video_service import (
    ALLOWED_MIME_PREFIXES,
    ALLOWED_VIDEO_EXTENSIONS,
    export_video_clip,
    extract_audio_mp3,
    probe_media_metadata,
    stream_upload_to_path,
)
from app.workflows.orchestrator import orchestrator

router = APIRouter(prefix="/video", tags=["Video Intelligence"])

_ai_limit = rate_limit_dependency("ai_video", lambda: settings.RATE_LIMIT_AI_PER_MINUTE)


def _serialize_clip(clip: VideoClip) -> VideoClipResponse:
    ready = (
        clip.export_status == "ready_for_download"
        and bool(clip.clip_file_path)
        and Path(clip.clip_file_path).exists()
    )
    return VideoClipResponse(
        id=clip.id,
        video_id=clip.video_id,
        title=clip.title,
        start_seconds=clip.start_seconds,
        end_seconds=clip.end_seconds,
        transcript_excerpt=clip.transcript_excerpt,
        reason_selected=clip.reason_selected,
        hook=clip.hook,
        caption=clip.caption,
        platform=clip.platform,
        export_status=clip.export_status,
        download_ready=ready,
        created_at=clip.created_at,
    )


def _serialize_video(video: UploadedVideo) -> UploadedVideoResponse:
    transcript_resp = None
    if video.transcript:
        transcript_resp = VideoTranscriptResponse(
            id=video.transcript.id,
            language=video.transcript.language,
            full_text=video.transcript.full_text,
            segments_json=[
                TranscriptSegmentSchema(**s) for s in (video.transcript.segments_json or [])
            ],
            transcription_source=video.transcript.transcription_source,
            created_at=video.transcript.created_at,
        )
    return UploadedVideoResponse(
        id=video.id,
        title=video.title,
        original_filename=video.original_filename,
        mime_type=video.mime_type,
        size_bytes=video.size_bytes,
        duration_seconds=video.duration_seconds,
        processing_status=video.processing_status,
        pipeline_notes=video.pipeline_notes,
        created_at=video.created_at,
        transcript=transcript_resp,
        clips=[_serialize_clip(c) for c in video.clips],
    )


@router.get("/capabilities")
def video_capabilities(_current_user: User = Depends(get_current_user)):
    return {
        "ffmpeg_available": is_ffmpeg_available(),
        "groq_whisper_configured": groq_service.is_configured,
        "whisper_model": settings.GROQ_WHISPER_MODEL,
        "max_upload_mb": settings.MAX_UPLOAD_MB,
        "transcript_workflow_available": True,
    }


@router.post("/upload", response_model=UploadedVideoResponse, status_code=201)
async def upload_video(
    title: str = Form(...),
    language: str = Form(default="en"),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    original_name, safe_name, stored_path, size_bytes, _digest = await stream_upload_to_path(
        file=file,
        dest_dir=Path(settings.UPLOAD_DIR),
        max_bytes=settings.max_upload_bytes,
        allowed_extensions=ALLOWED_VIDEO_EXTENSIONS,
        allowed_mime_prefixes=ALLOWED_MIME_PREFIXES,
    )

    meta = await probe_media_metadata(stored_path)
    duration = float(meta.get("duration_seconds") or 0.0)
    has_audio = bool(meta.get("has_audio_stream"))
    ffmpeg_ok = is_ffmpeg_available()

    video = UploadedVideo(
        user_id=current_user.id,
        title=title.strip()[:255] or original_name,
        original_filename=original_name,
        safe_filename=safe_name,
        file_path=str(stored_path),
        mime_type=file.content_type or "video/mp4",
        size_bytes=size_bytes,
        duration_seconds=duration,
        processing_status="uploaded",
        pipeline_notes="File validated and saved safely.",
    )
    db.add(video)
    db.flush()

    if not ffmpeg_ok:
        video.processing_status = "unavailable_ffmpeg"
        video.pipeline_notes = (
            "Video saved safely, but FFmpeg is unavailable on this machine to extract audio. "
            "Use the timestamped transcript import workflow to run Video Intelligence analysis."
        )
    elif meta.get("has_video_stream") and not has_audio and stored_path.suffix.lower() not in {".mp3", ".wav", ".m4a"}:
        video.processing_status = "uploaded"
        video.pipeline_notes = (
            "Video saved safely (no audio stream detected — skipped speech extraction). "
            "Use timestamped transcript import or Event Reel Studio for visual analysis."
        )
    else:
        audio_path = await extract_audio_mp3(stored_path)
        is_temp_mp3 = audio_path is not None and audio_path != stored_path
        if audio_path is None:
            video.processing_status = "uploaded"
            video.pipeline_notes = (
                "Video saved safely, but no transcodable audio track was detected "
                f"({meta.get('error') or 'silent or metadata-only clip'}). "
                "Use the timestamped transcript import workflow if needed."
            )
        elif not groq_service.is_configured:
            video.processing_status = "uploaded"
            video.pipeline_notes = (
                "Audio extracted via FFmpeg, but GROQ_API_KEY is not configured for Whisper transcription. "
                "Configure GROQ_API_KEY or attach a timestamped transcript."
            )
            if is_temp_mp3 and audio_path.exists():
                try:
                    audio_path.unlink()
                except OSError:
                    pass
        else:
            try:
                tr_res = await groq_service.transcribe_audio(audio_path, language=language)
                segs = [
                    {"start": s.start, "end": s.end, "text": s.text} for s in tr_res.segments
                ]
                if not segs and tr_res.text:
                    segs = [{"start": 0.0, "end": max(1.0, duration or 10.0), "text": tr_res.text}]
                db.add(
                    VideoTranscript(
                        user_id=current_user.id,
                        video_id=video.id,
                        language=tr_res.language,
                        full_text=tr_res.text,
                        segments_json=segs,
                        transcription_source="groq_whisper",
                    )
                )
                video.processing_status = "transcript_ready"
                video.pipeline_notes = (
                    f"Audio extracted via FFmpeg and transcribed via Groq ({tr_res.model_used}) in {tr_res.latency_ms}ms."
                )
            except GroqServiceError as exc:
                video.processing_status = "failed"
                video.pipeline_notes = f"Groq transcription failed: {exc.message}"
            finally:
                if is_temp_mp3 and audio_path.exists():
                    try:
                        audio_path.unlink()
                    except OSError:
                        pass

    db.add(
        UsageRecord(
            user_id=current_user.id,
            plan_id=current_user.plan_id,
            action_type="video_process",
            units=1,
            metadata_json={"status": video.processing_status},
        )
    )
    db.commit()
    db.refresh(video)
    loaded = db.scalar(
        select(UploadedVideo)
        .options(selectinload(UploadedVideo.transcript), selectinload(UploadedVideo.clips))
        .where(UploadedVideo.id == video.id)
    )
    assert loaded is not None
    return _serialize_video(loaded)


@router.post("/transcript-import", response_model=UploadedVideoResponse, status_code=201)
def import_timestamped_transcript(
    payload: TranscriptImportRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    for seg in payload.segments:
        if seg.end <= seg.start:
            raise HTTPException(
                status_code=400,
                detail="Every transcript segment must have end > start.",
            )

    max_end = max(s.end for s in payload.segments)
    full_text = " ".join(s.text.strip() for s in payload.segments)
    video = UploadedVideo(
        user_id=current_user.id,
        title=payload.title.strip(),
        original_filename="transcript_import.json",
        safe_filename="transcript_import.json",
        file_path="",
        mime_type="application/json",
        size_bytes=len(full_text.encode("utf-8")),
        duration_seconds=max_end,
        processing_status="transcript_ready",
        pipeline_notes="Created from verified user-provided timestamped transcript segments (no FFmpeg audio extraction required).",
    )
    db.add(video)
    db.flush()
    db.add(
        VideoTranscript(
            user_id=current_user.id,
            video_id=video.id,
            language=payload.language,
            full_text=full_text,
            segments_json=[s.model_dump() for s in payload.segments],
            transcription_source="user_provided_transcript",
        )
    )
    db.commit()
    loaded = db.scalar(
        select(UploadedVideo)
        .options(selectinload(UploadedVideo.transcript), selectinload(UploadedVideo.clips))
        .where(UploadedVideo.id == video.id)
    )
    assert loaded is not None
    return _serialize_video(loaded)


@router.post("/{video_id}/analyze", response_model=UploadedVideoResponse, dependencies=[Depends(_ai_limit)])
async def analyze_video_for_clips(
    video_id: int,
    payload: AnalyzeVideoRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    video = db.scalar(
        select(UploadedVideo)
        .options(selectinload(UploadedVideo.transcript), selectinload(UploadedVideo.clips))
        .where(UploadedVideo.id == video_id, UploadedVideo.user_id == current_user.id)
    )
    if not video:
        raise HTTPException(status_code=404, detail="Video not found.")
    if not video.transcript or not video.transcript.segments_json:
        raise HTTPException(
            status_code=400,
            detail="No timestamped transcript available for this video. Provide a transcript first.",
        )

    run = await orchestrator.execute_workflow(
        db=db,
        user=current_user,
        workflow_type="video_repurposing",
        request_text=f"Find high-retention short-form clip moments for video '{video.title}'",
        extra_inputs={"segments": video.transcript.segments_json},
        allow_preview_fallback=payload.allow_preview_fallback,
    )
    if run.status == "failed":
        raise HTTPException(
            status_code=run.error_status_code or (503 if "GEMINI_API_KEY" in run.error_message else 502),
            detail=run.error_message,
        )

    vi_out = run.final_output_json.get("VideoIntelligenceAgent", {})
    segments = video.transcript.segments_json or []

    # Replace previous suggested clips if re-analyzing
    for old_clip in list(video.clips):
        db.delete(old_clip)
    db.flush()

    for clip_data in vi_out.get("clips", []):
        s = float(clip_data.get("start_seconds", 0.0))
        e = float(clip_data.get("end_seconds", s + 1.0))
        overlapping = [
            seg["text"]
            for seg in segments
            if float(seg["end"]) >= s and float(seg["start"]) <= e
        ]
        excerpt = " ".join(overlapping).strip()
        db.add(
            VideoClip(
                user_id=current_user.id,
                video_id=video.id,
                title=str(clip_data.get("title", "Suggested Clip"))[:255],
                start_seconds=s,
                end_seconds=e,
                transcript_excerpt=excerpt,
                reason_selected=str(clip_data.get("reason_selected", "")),
                hook=str(clip_data.get("hook", "")),
                caption=str(clip_data.get("caption", "")),
                platform=str(clip_data.get("platform", "Instagram Reels"))[:40],
                export_status="suggested",
            )
        )

    video.processing_status = "analyzed"
    video.pipeline_notes = f"Analyzed via VideoIntelligenceAgent ({len(vi_out.get('clips', []))} grounded clips)."
    db.commit()

    refreshed = db.scalar(
        select(UploadedVideo)
        .options(selectinload(UploadedVideo.transcript), selectinload(UploadedVideo.clips))
        .where(UploadedVideo.id == video.id)
    )
    assert refreshed is not None
    return _serialize_video(refreshed)


@router.patch("/clips/{clip_id}", response_model=VideoClipResponse)
def update_clip_boundaries(
    clip_id: int,
    payload: UpdateClipRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    clip = db.scalar(
        select(VideoClip)
        .options(selectinload(VideoClip.video).selectinload(UploadedVideo.transcript))
        .where(VideoClip.id == clip_id, VideoClip.user_id == current_user.id)
    )
    if not clip:
        raise HTTPException(status_code=404, detail="Clip not found.")

    new_start = payload.start_seconds if payload.start_seconds is not None else clip.start_seconds
    new_end = payload.end_seconds if payload.end_seconds is not None else clip.end_seconds
    if new_end <= new_start:
        raise HTTPException(status_code=400, detail="end_seconds must be greater than start_seconds.")

    max_duration = clip.video.duration_seconds or 0.0
    if max_duration > 0 and new_end > max_duration + 0.5:
        raise HTTPException(
            status_code=400,
            detail=f"end_seconds ({new_end}) exceeds video/transcript duration ({max_duration:.2f}s).",
        )

    clip.start_seconds = round(new_start, 2)
    clip.end_seconds = round(new_end, 2)
    if payload.title is not None:
        clip.title = payload.title
    if payload.hook is not None:
        clip.hook = payload.hook
    if payload.caption is not None:
        clip.caption = payload.caption
    if payload.platform is not None:
        clip.platform = payload.platform

    if clip.video.transcript and clip.video.transcript.segments_json:
        overlapping = [
            seg["text"]
            for seg in clip.video.transcript.segments_json
            if float(seg["end"]) >= clip.start_seconds and float(seg["start"]) <= clip.end_seconds
        ]
        clip.transcript_excerpt = " ".join(overlapping).strip()

    # Reset export status if boundaries changed
    if payload.start_seconds is not None or payload.end_seconds is not None:
        clip.export_status = "suggested"
        clip.clip_file_path = ""

    db.commit()
    db.refresh(clip)
    return _serialize_clip(clip)


@router.post("/clips/{clip_id}/export", response_model=VideoClipResponse)
async def export_clip(
    clip_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    clip = db.scalar(
        select(VideoClip)
        .options(selectinload(VideoClip.video))
        .where(VideoClip.id == clip_id, VideoClip.user_id == current_user.id)
    )
    if not clip:
        raise HTTPException(status_code=404, detail="Clip not found.")

    source_path = Path(clip.video.file_path) if clip.video.file_path else Path("__missing__")
    ok, msg, out_path = await export_video_clip(
        source_video_path=source_path,
        clip_id=clip.id,
        start_seconds=clip.start_seconds,
        end_seconds=clip.end_seconds,
    )
    if not ok or out_path is None:
        clip.export_status = "ffmpeg_unavailable" if not is_ffmpeg_available() else "failed"
        db.commit()
        raise HTTPException(status_code=422, detail=msg)

    clip.clip_file_path = str(out_path)
    clip.export_status = "ready_for_download"
    db.commit()
    db.refresh(clip)
    return _serialize_clip(clip)


@router.get("/clips/{clip_id}/download")
def download_exported_clip(
    clip_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    clip = db.scalar(
        select(VideoClip).where(VideoClip.id == clip_id, VideoClip.user_id == current_user.id)
    )
    if not clip:
        raise HTTPException(status_code=404, detail="Clip not found.")
    if clip.export_status != "ready_for_download" or not clip.clip_file_path:
        raise HTTPException(
            status_code=409,
            detail="Clip has not been exported as a video file yet.",
        )
    file_path = Path(clip.clip_file_path)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Exported clip file is missing on disk.")
    return FileResponse(
        path=file_path,
        media_type="video/mp4",
        filename=f"creatoros_clip_{clip.id}.mp4",
    )


@router.get("", response_model=List[UploadedVideoResponse])
def list_videos(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    videos = db.scalars(
        select(UploadedVideo)
        .options(selectinload(UploadedVideo.transcript), selectinload(UploadedVideo.clips))
        .where(UploadedVideo.user_id == current_user.id)
        .order_by(UploadedVideo.created_at.desc())
        .limit(30)
    ).all()
    return [_serialize_video(v) for v in videos]


@router.get("/{video_id}", response_model=UploadedVideoResponse)
def get_video(
    video_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    video = db.scalar(
        select(UploadedVideo)
        .options(selectinload(UploadedVideo.transcript), selectinload(UploadedVideo.clips))
        .where(UploadedVideo.id == video_id, UploadedVideo.user_id == current_user.id)
    )
    if not video:
        raise HTTPException(status_code=404, detail="Video not found.")
    return _serialize_video(video)
