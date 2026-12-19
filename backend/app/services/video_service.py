import asyncio
import hashlib
import json
import subprocess
from pathlib import Path
from typing import Dict, Iterable, Optional, Tuple
from uuid import uuid4

from fastapi import HTTPException, UploadFile

from app.core.config import settings
from app.services.dashboard_service import (
    resolve_ffmpeg_binary,
    resolve_ffprobe_binary,
)

ALLOWED_VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".webm", ".mp3", ".wav", ".m4a"}
ALLOWED_MIME_PREFIXES = ("video/", "audio/")


async def stream_upload_to_path(
    file: UploadFile,
    dest_dir: Path,
    max_bytes: int,
    allowed_extensions: Iterable[str],
    allowed_mime_prefixes: Tuple[str, ...],
    extra_allowed_mimes: Tuple[str, ...] = ("application/octet-stream",),
) -> Tuple[str, str, Path, int, str]:
    """Stream an UploadFile directly to disk without buffering the full payload in RAM."""
    original = Path(file.filename or "upload.bin").name
    ext = Path(original).suffix.lower()
    allowed_exts_set = {e.lower() for e in allowed_extensions}
    if ext not in allowed_exts_set:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file extension '{ext}'. Allowed: {', '.join(sorted(allowed_exts_set))}.",
        )

    mime = (file.content_type or "application/octet-stream").lower().split(";")[0].strip()
    if mime not in extra_allowed_mimes and not mime.startswith(allowed_mime_prefixes):
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported MIME type '{mime}'.",
        )

    dest_dir = dest_dir.resolve()
    dest_dir.mkdir(parents=True, exist_ok=True)
    safe_name = f"{uuid4().hex}{ext}"
    dest = (dest_dir / safe_name).resolve()
    if dest_dir not in dest.parents:
        raise HTTPException(status_code=400, detail="Invalid upload path.")

    hasher = hashlib.sha256()
    total = 0
    try:
        with open(dest, "wb") as fp:
            while True:
                chunk = await file.read(1024 * 1024)
                if not chunk:
                    break
                total += len(chunk)
                if total > max_bytes:
                    raise HTTPException(
                        status_code=413,
                        detail=f"File exceeds {max_bytes // (1024 * 1024)} MB upload limit.",
                    )
                hasher.update(chunk)
                fp.write(chunk)
        if total == 0:
            raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    except Exception:
        try:
            if dest.exists():
                dest.unlink()
        except OSError:
            pass
        raise

    return original, safe_name, dest, total, hasher.hexdigest()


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
    if upload_dir.resolve() not in dest.parents:
        raise HTTPException(status_code=400, detail="Invalid upload path.")

    dest.write_bytes(content_bytes)
    return original, safe_name, dest


def _parse_fps(raw_fps: str) -> float:
    if not raw_fps or "/" not in raw_fps:
        try:
            return round(float(raw_fps or 0.0), 2)
        except ValueError:
            return 0.0
    parts = raw_fps.split("/", 1)
    try:
        num = float(parts[0])
        den = float(parts[1])
        return round(num / den, 2) if den > 0 else 0.0
    except ValueError:
        return 0.0


async def probe_media_metadata(file_path: Path) -> Dict[str, object]:
    """Inspect video/audio streams, resolution, FPS, codecs, duration, and basic decode health."""
    ffprobe_bin = resolve_ffprobe_binary()
    ffmpeg_bin = resolve_ffmpeg_binary()

    base: Dict[str, object] = {
        "ffprobe_available": bool(ffprobe_bin),
        "duration_seconds": 0.0,
        "width": 0,
        "height": 0,
        "fps": 0.0,
        "video_codec": "",
        "audio_codec": "",
        "has_video_stream": False,
        "has_audio_stream": False,
        "corrupted": False,
        "error": "",
    }
    if not ffprobe_bin:
        return base

    def _run() -> Dict[str, object]:
        try:
            proc = subprocess.run(
                [
                    ffprobe_bin,
                    "-v",
                    "error",
                    "-show_entries",
                    "format=duration,format_name:stream=index,codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate",
                    "-of",
                    "json",
                    str(file_path),
                ],
                capture_output=True,
                text=True,
                timeout=20,
            )
        except Exception as exc:
            base["corrupted"] = True
            base["error"] = f"ffprobe error: {type(exc).__name__}"
            return base

        if proc.returncode != 0:
            base["corrupted"] = True
            base["error"] = (proc.stderr or "Unreadable media container").strip()[:220]
            return base

        try:
            data = json.loads(proc.stdout or "{}")
        except json.JSONDecodeError:
            base["corrupted"] = True
            base["error"] = "Invalid ffprobe metadata output."
            return base

        streams = data.get("streams") or []
        if not streams:
            base["corrupted"] = True
            base["error"] = "Media file contains no valid audio or video streams."
            return base

        fmt = data.get("format") or {}
        try:
            base["duration_seconds"] = round(float(fmt.get("duration") or 0.0), 3)
        except (TypeError, ValueError):
            base["duration_seconds"] = 0.0

        for s in streams:
            ctype = str(s.get("codec_type") or "")
            if ctype == "video" and not base["has_video_stream"]:
                base["has_video_stream"] = True
                base["video_codec"] = str(s.get("codec_name") or "")
                base["width"] = int(s.get("width") or 0)
                base["height"] = int(s.get("height") or 0)
                base["fps"] = _parse_fps(str(s.get("avg_frame_rate") or s.get("r_frame_rate") or "0"))
            elif ctype == "audio" and not base["has_audio_stream"]:
                base["has_audio_stream"] = True
                base["audio_codec"] = str(s.get("codec_name") or "")

        if ffmpeg_bin:
            verify_cmd = [ffmpeg_bin, "-v", "error", "-i", str(file_path)]
            if base["has_video_stream"]:
                verify_cmd.extend(["-frames:v", "1"])
            elif base["has_audio_stream"]:
                verify_cmd.extend(["-t", "0.5"])
            verify_cmd.extend(["-f", "null", "-"])
            try:
                dec = subprocess.run(verify_cmd, capture_output=True, text=True, timeout=20)
                if dec.returncode != 0:
                    base["corrupted"] = True
                    base["error"] = (dec.stderr or "Failed decoding media stream").strip()[:220]
            except Exception as exc:
                base["corrupted"] = True
                base["error"] = f"Decode check failed: {type(exc).__name__}"

        return base

    return await asyncio.to_thread(_run)


async def probe_duration_seconds(file_path: Path) -> float:
    meta = await probe_media_metadata(file_path)
    return float(meta.get("duration_seconds") or 0.0)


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
                "-ac",
                "1",
                "-ar",
                "16000",
                "-acodec",
                "libmp3lame",
                "-b:a",
                "48k",
                str(audio_out),
            ],
            capture_output=True,
            text=True,
            timeout=120,
        )
        if proc.returncode == 0 and audio_out.exists() and audio_out.stat().st_size > 0:
            return audio_out
        if audio_out.exists():
            try:
                audio_out.unlink()
            except OSError:
                pass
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
