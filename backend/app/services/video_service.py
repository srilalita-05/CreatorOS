import asyncio
import json
import subprocess
from pathlib import Path
from typing import Optional, Tuple
from uuid import uuid4

from fastapi import HTTPException, UploadFile

from app.core.config import settings
from app.services.dashboard_service import (
    is_ffmpeg_available,
    resolve_ffmpeg_binary,
    resolve_ffprobe_binary,
)

ALLOWED_VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".webm", ".mp3", ".wav", ".m4a"}
ALLOWED_MIME_PREFIXES = ("video/", "audio/")


def validate_and_store_upload(file: UploadFile, content_bytes: bytes) -> Tuple[str, str, Path]:
    original = Path(file.filename or "upload.mp4").name
    ext = Path(original).suffix.lower()
    if ext not in ALLOWED_VIDEO_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file extension '{ext}'. Allowed: {', '.join(sorted(ALLOWED_VIDEO_EXTENSIONS))}.",
        )
    mime = (file.content_type or "application/octet-stream").lower()
    if mime != "application/octet-stream" and not mime.startswith(ALLOWED_MIME_PREFIXES):
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported MIME type '{mime}'. Upload a valid video or audio file.",
        )
    if len(content_bytes) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(content_bytes) > settings.max_upload_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds {settings.MAX_UPLOAD_MB} MB upload limit.",
        )

    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)
    safe_name = f"{uuid4().hex}{ext}"
    dest = (upload_dir / safe_name).resolve()
    # Path traversal guard
    if upload_dir.resolve() not in dest.parents:
        raise HTTPException(status_code=400, detail="Invalid upload path.")

    dest.write_bytes(content_bytes)
    return original, safe_name, dest


async def probe_duration_seconds(file_path: Path) -> float:
    ffprobe_bin = resolve_ffprobe_binary()
    if not ffprobe_bin:
        return 0.0

    def _run_probe() -> float:
        try:
            proc = subprocess.run(
                [
                    ffprobe_bin,
                    "-v",
                    "error",
                    "-show_entries",
                    "format=duration",
                    "-of",
                    "json",
                    str(file_path),
                ],
                capture_output=True,
                text=True,
                timeout=15,
            )
            if proc.returncode == 0 and proc.stdout:
                data = json.loads(proc.stdout)
                return float(data.get("format", {}).get("duration", 0.0) or 0.0)
        except Exception:
            return 0.0
        return 0.0

    return await asyncio.to_thread(_run_probe)


async def extract_audio_mp3(video_path: Path) -> Optional[Path]:
    ffmpeg_bin = resolve_ffmpeg_binary()
    if not ffmpeg_bin:
        return None
    if video_path.suffix.lower() in {".mp3", ".wav", ".m4a"}:
        return video_path

    audio_out = video_path.with_suffix(".mp3")

    def _extract() -> Optional[Path]:
        proc = subprocess.run(
            [
                ffmpeg_bin,
                "-y",
                "-i",
                str(video_path),
                "-vn",
                "-acodec",
                "libmp3lame",
                "-q:a",
                "4",
                str(audio_out),
            ],
            capture_output=True,
            text=True,
            timeout=120,
        )
        if proc.returncode == 0 and audio_out.exists() and audio_out.stat().st_size > 0:
            return audio_out
        return None

    return await asyncio.to_thread(_extract)


async def export_video_clip(
    source_video_path: Path,
    clip_id: int,
    start_seconds: float,
    end_seconds: float,
) -> Tuple[bool, str, Optional[Path]]:
    ffmpeg_bin = resolve_ffmpeg_binary()
    if not ffmpeg_bin:
        return (
            False,
            "FFmpeg binary is not installed on this host. Cannot trim or download video clips; use the timestamped clip script and EDL export.",
            None,
        )
    if not source_video_path.exists():
        return (
            False,
            "Source video file is not available (this entry was created via transcript-only import).",
            None,
        )

    export_dir = Path(settings.CLIP_EXPORT_DIR)
    export_dir.mkdir(parents=True, exist_ok=True)
    out_path = (export_dir / f"clip_{clip_id}_{uuid4().hex[:8]}.mp4").resolve()

    def _trim() -> Tuple[bool, str]:
        proc = subprocess.run(
            [
                ffmpeg_bin,
                "-y",
                "-ss",
                f"{start_seconds:.2f}",
                "-to",
                f"{end_seconds:.2f}",
                "-i",
                str(source_video_path),
                "-c:v",
                "libx264",
                "-c:a",
                "aac",
                "-movflags",
                "+faststart",
                str(out_path),
            ],
            capture_output=True,
            text=True,
            timeout=120,
        )
        if proc.returncode == 0 and out_path.exists() and out_path.stat().st_size > 0:
            return True, "Clip exported successfully."
        return False, f"FFmpeg trim failed: {proc.stderr[:220]}"

    ok, msg = await asyncio.to_thread(_trim)
    return ok, msg, (out_path if ok else None)
