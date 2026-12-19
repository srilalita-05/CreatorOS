import asyncio
import logging
from pathlib import Path
import shutil
import subprocess
from typing import Any, Dict, Tuple
from uuid import uuid4

from fastapi import HTTPException, UploadFile

from app.core.config import settings
from app.services.dashboard_service import resolve_ffmpeg_binary
from app.services.video_service import probe_media_metadata, stream_upload_to_path

logger = logging.getLogger("creatoros.media_ingest")

EVENT_VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".webm", ".m4v", ".avi"}
EVENT_AUDIO_EXTENSIONS = {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac"}
EVENT_LOGO_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}


def _asset_upload_policy(asset_kind: str) -> Tuple[set[str], Tuple[str, ...], int]:
    kind = (asset_kind or "").strip().lower()
    if kind == "video":
        return EVENT_VIDEO_EXTENSIONS, ("video/",), settings.max_video_file_bytes
    if kind in ("voiceover", "music"):
        # Include video/mp4 because some browsers/OSes tag .m4a audio as video/mp4 or audio/mp4
        return EVENT_AUDIO_EXTENSIONS, ("audio/", "video/mp4"), settings.max_audio_upload_bytes
    if kind == "logo":
        return EVENT_LOGO_EXTENSIONS, ("image/",), settings.max_logo_upload_bytes
    raise HTTPException(
        status_code=400,
        detail="asset_kind must be one of: video, voiceover, music, logo.",
    )


def _quick_image_header_valid(file_path: Path) -> bool:
    try:
        header = file_path.read_bytes()[:16]
    except OSError:
        return False
    if header.startswith(b"\x89PNG\r\n\x1a\n"):
        return True
    if header.startswith(b"\xff\xd8\xff"):
        return True
    if header.startswith(b"RIFF") and header[8:12] == b"WEBP":
        return True
    return False


async def generate_video_thumbnail(video_path: Path, project_id: int, duration: float) -> str:
    """Extract a JPEG preview thumbnail frame from an uploaded video."""
    ffmpeg_bin = resolve_ffmpeg_binary()
    if not ffmpeg_bin or not video_path.exists():
        return ""

    thumb_dir = (Path(settings.KEYFRAME_DIR) / f"project_{project_id}").resolve()
    thumb_dir.mkdir(parents=True, exist_ok=True)
    thumb_path = (thumb_dir / f"thumb_{uuid4().hex[:12]}.jpg").resolve()
    if thumb_dir not in thumb_path.parents:
        return ""

    seek_ts = min(1.5, max(0.0, (duration or 2.0) * 0.25))

    def _run() -> bool:
        try:
            proc = subprocess.run(
                [
                    ffmpeg_bin,
                    "-y",
                    "-ss",
                    f"{seek_ts:.2f}",
                    "-i",
                    str(video_path),
                    "-frames:v",
                    "1",
                    "-vf",
                    "scale=480:-2",
                    "-q:v",
                    "3",
                    str(thumb_path),
                ],
                capture_output=True,
                text=True,
                timeout=20,
            )
            if proc.returncode == 0 and thumb_path.exists() and thumb_path.stat().st_size > 0:
                return True
        except Exception:
            pass
        if thumb_path.exists():
            try:
                thumb_path.unlink()
            except OSError:
                pass
        return False

    ok = await asyncio.to_thread(_run)
    return str(thumb_path) if ok else ""


async def ingest_event_media_asset(
    *,
    file: UploadFile,
    project_id: int,
    asset_kind: str,
) -> Dict[str, Any]:
    """
    Stream, validate, inspect via ffprobe/ffmpeg, and thumbnail-generate an event project asset.
    Automatically removes partial or invalid files on validation failure.
    """
    allowed_exts, allowed_mimes, max_bytes = _asset_upload_policy(asset_kind)
    dest_dir = (Path(settings.EVENT_MEDIA_DIR) / f"project_{project_id}").resolve()

    original_name, safe_name, stored_path, size_bytes, file_hash = await stream_upload_to_path(
        file=file,
        dest_dir=dest_dir,
        max_bytes=max_bytes,
        allowed_extensions=allowed_exts,
        allowed_mime_prefixes=allowed_mimes,
    )

    try:
        meta = await probe_media_metadata(stored_path)
        ffprobe_available = bool(meta.get("ffprobe_available"))

        if asset_kind == "logo":
            if not _quick_image_header_valid(stored_path):
                raise HTTPException(
                    status_code=400,
                    detail="Uploaded logo file header is not a valid PNG, JPEG, or WebP image.",
                )
            if ffprobe_available and (
                meta.get("corrupted") or not meta.get("has_video_stream") or int(meta.get("width") or 0) <= 0
            ):
                raise HTTPException(
                    status_code=400,
                    detail=f"Uploaded logo image appears corrupted: {meta.get('error') or 'Invalid image'}",
                )
            thumb_path = str(stored_path)
        elif asset_kind == "video":
            if meta.get("corrupted"):
                raise HTTPException(
                    status_code=400,
                    detail=f"Corrupted video file '{original_name}': {meta.get('error') or 'Unreadable stream.'}",
                )
            if ffprobe_available:
                if not meta.get("has_video_stream") or int(meta.get("width") or 0) <= 0:
                    raise HTTPException(
                        status_code=400,
                        detail=f"File '{original_name}' does not contain a valid video stream.",
                    )
                if float(meta.get("duration_seconds") or 0.0) <= 0.1:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Video '{original_name}' has invalid zero duration.",
                    )
            thumb_path = await generate_video_thumbnail(
                stored_path,
                project_id=project_id,
                duration=float(meta.get("duration_seconds") or 0.0),
            )
        else:
            # voiceover | music
            if meta.get("corrupted"):
                raise HTTPException(
                    status_code=400,
                    detail=f"Corrupted audio file '{original_name}': {meta.get('error') or 'Unreadable stream.'}",
                )
            if ffprobe_available:
                if not meta.get("has_audio_stream"):
                    raise HTTPException(
                        status_code=400,
                        detail=f"File '{original_name}' contains no valid audio stream.",
                    )
                if float(meta.get("duration_seconds") or 0.0) <= 0.1:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Audio '{original_name}' has invalid zero duration.",
                    )
            thumb_path = ""

        return {
            "original_filename": original_name,
            "safe_filename": safe_name,
            "file_path": str(stored_path),
            "file_hash": file_hash,
            "mime_type": (file.content_type or "").strip() or "application/octet-stream",
            "size_bytes": size_bytes,
            "duration_seconds": float(meta.get("duration_seconds") or 0.0),
            "width": int(meta.get("width") or 0),
            "height": int(meta.get("height") or 0),
            "fps": float(meta.get("fps") or 0.0),
            "video_codec": str(meta.get("video_codec") or ""),
            "audio_codec": str(meta.get("audio_codec") or ""),
            "has_video_stream": bool(meta.get("has_video_stream")),
            "has_audio_stream": bool(meta.get("has_audio_stream")),
            "thumbnail_path": thumb_path,
            "validation_status": "valid",
        }
    except Exception:
        try:
            if stored_path.exists():
                stored_path.unlink()
        except OSError:
            pass
        raise


def safe_unlink_within(path_str: str, root_dirs: Tuple[Path, ...]) -> None:
    if not path_str:
        return
    try:
        target = Path(path_str).resolve()
        for root in root_dirs:
            root_resolved = root.resolve()
            if root_resolved in target.parents or target == root_resolved:
                if target.is_file():
                    target.unlink()
                break
    except OSError:
        pass


def cleanup_asset_files(file_path: str, thumbnail_path: str, keyframe_paths: list | None = None) -> None:
    media_root = Path(settings.EVENT_MEDIA_DIR)
    keyframe_root = Path(settings.KEYFRAME_DIR)
    safe_unlink_within(file_path, (media_root,))
    if thumbnail_path and thumbnail_path != file_path:
        safe_unlink_within(thumbnail_path, (keyframe_root,))
    for kf in keyframe_paths or []:
        safe_unlink_within(str(kf), (keyframe_root,))


def cleanup_project_storage(project_id: int, output_file_path: str = "", subtitle_file_path: str = "") -> None:
    for root in (Path(settings.EVENT_MEDIA_DIR), Path(settings.KEYFRAME_DIR)):
        proj_dir = (root / f"project_{project_id}").resolve()
        try:
            if root.resolve() in proj_dir.parents and proj_dir.exists():
                shutil.rmtree(proj_dir, ignore_errors=True)
        except OSError:
            pass

    export_root = Path(settings.EVENT_VIDEO_EXPORT_DIR)
    safe_unlink_within(output_file_path, (export_root,))
    safe_unlink_within(subtitle_file_path, (export_root,))
