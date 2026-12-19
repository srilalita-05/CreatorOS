from pathlib import Path
import re
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.rate_limit import rate_limit_dependency
from app.core.security import get_current_user
from app.models.analytics import UsageRecord
from app.models.content import ContentItem
from app.models.media_production import GeneratedAudio
from app.models.user import User
from app.schemas.media_production import (
    GenerateAudioRequest,
    GeneratedAudioResponse,
    RegenerateAudioRequest,
    TTSVoiceInfo,
)
from app.services.tts_service import TTSServiceError, tts_service
from app.services.video_service import probe_duration_seconds

router = APIRouter(prefix="/audio", tags=["Audio Narration (Edge TTS)"])

_media_limit = rate_limit_dependency("media_tts", lambda: settings.RATE_LIMIT_MEDIA_PER_MINUTE)


def _serialize_audio(audio: GeneratedAudio) -> GeneratedAudioResponse:
    ready = (
        audio.status == "ready"
        and bool(audio.file_path)
        and Path(audio.file_path).exists()
    )
    return GeneratedAudioResponse(
        id=audio.id,
        content_item_id=audio.content_item_id,
        title=audio.title,
        source_text=audio.source_text,
        voice=audio.voice,
        language=audio.language,
        rate=audio.rate,
        pitch=audio.pitch,
        mime_type=audio.mime_type,
        size_bytes=audio.size_bytes,
        duration_seconds=audio.duration_seconds,
        status=audio.status,
        error_message=audio.error_message,
        audio_ready=ready,
        created_at=audio.created_at,
        updated_at=audio.updated_at,
    )


def _compose_script_narration(item: ContentItem) -> str:
    parts = [p.strip() for p in (item.hook, item.body, item.cta) if p and p.strip()]
    return "\n\n".join(parts)


def _safe_download_filename(title: str, audio_id: int) -> str:
    slug = re.sub(r"[^A-Za-z0-9_-]+", "_", (title or "").strip()).strip("_")[:50]
    return f"{slug or f'creatoros_narration_{audio_id}'}.mp3"


@router.get("/voices", response_model=List[TTSVoiceInfo])
async def list_tts_voices(
    locale: Optional[str] = Query(default=None),
    q: Optional[str] = Query(default=None),
    _current_user: User = Depends(get_current_user),
):
    try:
        return await tts_service.list_voices(locale=locale, query=q)
    except TTSServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc


@router.post("/generate", response_model=GeneratedAudioResponse, status_code=201, dependencies=[Depends(_media_limit)])
async def generate_audio(
    payload: GenerateAudioRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    content_item: Optional[ContentItem] = None
    if payload.content_item_id is not None:
        content_item = db.scalar(
            select(ContentItem).where(
                ContentItem.id == payload.content_item_id,
                ContentItem.user_id == current_user.id,
            )
        )
        if not content_item:
            raise HTTPException(status_code=404, detail="Referenced script/content item not found.")

    raw_text = (payload.text or "").strip()
    if not raw_text and content_item is not None:
        raw_text = _compose_script_narration(content_item)
    if not raw_text:
        raise HTTPException(
            status_code=400,
            detail="Provide script text or select a content item with non-empty text.",
        )

    title = (payload.title or "").strip()
    if not title:
        title = content_item.title if content_item else raw_text.splitlines()[0][:80]

    try:
        synth = await tts_service.synthesize_to_mp3(
            text=raw_text,
            voice=payload.voice,
            rate=payload.rate,
            pitch=payload.pitch,
        )
    except TTSServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc

    probed_duration = await probe_duration_seconds(synth.file_path)
    duration = round(probed_duration, 2) if probed_duration > 0 else synth.duration_seconds

    record = GeneratedAudio(
        user_id=current_user.id,
        content_item_id=content_item.id if content_item else None,
        title=title[:255],
        source_text=raw_text,
        voice=synth.voice,
        language=synth.language[:80],
        rate=payload.rate.strip(),
        pitch=payload.pitch.strip(),
        file_path=str(synth.file_path),
        safe_filename=synth.safe_filename,
        mime_type="audio/mpeg",
        size_bytes=synth.size_bytes,
        duration_seconds=duration,
        status="ready",
        error_message="",
    )
    db.add(record)
    db.add(
        UsageRecord(
            user_id=current_user.id,
            plan_id=current_user.plan_id,
            action_type="tts_audio",
            units=1,
            model_name=synth.voice,
            metadata_json={"chars": len(raw_text), "duration_seconds": duration},
        )
    )
    db.commit()
    db.refresh(record)
    return _serialize_audio(record)


@router.post("/{audio_id}/regenerate", response_model=GeneratedAudioResponse, dependencies=[Depends(_media_limit)])
async def regenerate_audio(
    audio_id: int,
    payload: RegenerateAudioRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record = db.scalar(
        select(GeneratedAudio).where(
            GeneratedAudio.id == audio_id,
            GeneratedAudio.user_id == current_user.id,
        )
    )
    if not record:
        raise HTTPException(status_code=404, detail="Generated audio not found.")

    new_text = payload.text.strip() if payload.text is not None else record.source_text
    new_voice = payload.voice.strip() if payload.voice is not None else record.voice
    new_rate = payload.rate.strip() if payload.rate is not None else record.rate
    new_pitch = payload.pitch.strip() if payload.pitch is not None else record.pitch
    new_title = payload.title.strip() if payload.title is not None and payload.title.strip() else record.title

    try:
        synth = await tts_service.synthesize_to_mp3(
            text=new_text,
            voice=new_voice,
            rate=new_rate,
            pitch=new_pitch,
        )
    except TTSServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc

    probed_duration = await probe_duration_seconds(synth.file_path)
    duration = round(probed_duration, 2) if probed_duration > 0 else synth.duration_seconds

    old_path = record.file_path
    record.title = new_title[:255]
    record.source_text = new_text
    record.voice = synth.voice
    record.language = synth.language[:80]
    record.rate = new_rate
    record.pitch = new_pitch
    record.file_path = str(synth.file_path)
    record.safe_filename = synth.safe_filename
    record.size_bytes = synth.size_bytes
    record.duration_seconds = duration
    record.status = "ready"
    record.error_message = ""

    db.add(
        UsageRecord(
            user_id=current_user.id,
            plan_id=current_user.plan_id,
            action_type="tts_audio_regen",
            units=1,
            model_name=synth.voice,
            metadata_json={"audio_id": record.id, "chars": len(new_text)},
        )
    )
    db.commit()
    db.refresh(record)

    if old_path and old_path != record.file_path:
        tts_service.delete_audio_file(old_path)

    return _serialize_audio(record)


@router.get("", response_model=List[GeneratedAudioResponse])
def list_generated_audio(
    content_item_id: Optional[int] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    stmt = select(GeneratedAudio).where(GeneratedAudio.user_id == current_user.id)
    if content_item_id is not None:
        stmt = stmt.where(GeneratedAudio.content_item_id == content_item_id)
    rows = db.scalars(stmt.order_by(GeneratedAudio.updated_at.desc()).limit(50)).all()
    return [_serialize_audio(r) for r in rows]


@router.get("/{audio_id}", response_model=GeneratedAudioResponse)
def get_generated_audio(
    audio_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record = db.scalar(
        select(GeneratedAudio).where(
            GeneratedAudio.id == audio_id,
            GeneratedAudio.user_id == current_user.id,
        )
    )
    if not record:
        raise HTTPException(status_code=404, detail="Generated audio not found.")
    return _serialize_audio(record)


@router.get("/{audio_id}/file")
def stream_or_download_audio(
    audio_id: int,
    download: bool = Query(default=False),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record = db.scalar(
        select(GeneratedAudio).where(
            GeneratedAudio.id == audio_id,
            GeneratedAudio.user_id == current_user.id,
        )
    )
    if not record:
        raise HTTPException(status_code=404, detail="Generated audio not found.")
    if record.status != "ready" or not record.file_path:
        raise HTTPException(status_code=409, detail="Audio file is not ready.")
    file_path = Path(record.file_path)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Generated audio file is missing on disk.")

    disposition = "attachment" if download else "inline"
    return FileResponse(
        path=file_path,
        media_type=record.mime_type or "audio/mpeg",
        filename=_safe_download_filename(record.title, record.id),
        content_disposition_type=disposition,
    )


@router.delete("/{audio_id}")
def delete_generated_audio(
    audio_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record = db.scalar(
        select(GeneratedAudio).where(
            GeneratedAudio.id == audio_id,
            GeneratedAudio.user_id == current_user.id,
        )
    )
    if not record:
        raise HTTPException(status_code=404, detail="Generated audio not found.")
    old_path = record.file_path
    db.delete(record)
    db.commit()
    tts_service.delete_audio_file(old_path)
    return {"deleted": True, "id": audio_id}
