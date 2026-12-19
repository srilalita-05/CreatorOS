import asyncio
import json
import logging
from pathlib import Path
import subprocess
import tempfile
from typing import Awaitable, Callable, Dict, List, Optional, Tuple
from uuid import uuid4

from app.core.config import settings
from app.services.dashboard_service import resolve_ffmpeg_binary, resolve_ffprobe_binary
from app.services.stock_video_service import StockVideoError, stock_video_service
from app.services.video_service import probe_duration_seconds

logger = logging.getLogger("creatoros.video_assembly")

ASPECT_DIMENSIONS: Dict[str, Tuple[int, int]] = {
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
    "1:1": (1080, 1080),
}


class VideoAssemblyError(Exception):
    def __init__(self, message: str, status_code: int = 422):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def _waterfill_allocate(durations: List[float], target_sum: float) -> List[float]:
    n = len(durations)
    alloc = [0.0] * n
    remaining = target_sum
    active = list(range(n))
    for _ in range(n + 2):
        if remaining <= 1e-4 or not active:
            break
        pool = sum(durations[i] for i in active)
        if pool <= 0:
            break
        next_active: List[int] = []
        used = 0.0
        for i in active:
            share = remaining * (durations[i] / pool)
            add = min(durations[i] - alloc[i], share)
            alloc[i] += add
            used += add
            if alloc[i] + 1e-4 < durations[i]:
                next_active.append(i)
        remaining -= used
        active = next_active
    return alloc


def compute_timeline_plan(
    clip_durations: List[float],
    audio_duration: float,
    transition_style: str = "crossfade",
) -> Tuple[List[Tuple[int, float]], float]:
    """
    Build an ordered list of (clip_index, play_duration) segments that match audio_duration,
    handling both longer footage (proportional trimming so every clip appears) and shorter
    footage (seamless ordered looping). Returns (segments, fade_duration).
    """
    if not clip_durations:
        raise VideoAssemblyError("At least one stock video clip is required for assembly.")
    if audio_duration <= 0:
        raise VideoAssemblyError("Narration audio duration must be greater than zero.")

    clean_durs = [max(0.5, float(d)) for d in clip_durations]
    n = len(clean_durs)

    if n == 1:
        dur0 = clean_durs[0]
        if dur0 >= audio_duration:
            return [(0, round(audio_duration, 3))], 0.0
        segments: List[Tuple[int, float]] = []
        covered = 0.0
        while covered < audio_duration - 1e-3 and len(segments) < 40:
            take = min(dur0, audio_duration - covered)
            segments.append((0, round(max(0.2, take), 3)))
            covered += take
        return segments, 0.0

    want_fade = transition_style == "crossfade"
    total_raw = sum(clean_durs)

    if total_raw >= audio_duration:
        fade_dur = 0.5 if (want_fade and total_raw >= audio_duration + (n - 1) * 0.5) else 0.0
        alloc = _waterfill_allocate(clean_durs, audio_duration + (n - 1) * fade_dur)
        min_seg = min(alloc)
        if fade_dur > 0 and min_seg < 1.3:
            candidate_fade = round(min_seg * 0.35, 2) if min_seg >= 0.8 else 0.0
            if candidate_fade > 0 and total_raw >= audio_duration + (n - 1) * candidate_fade:
                fade_dur = candidate_fade
            else:
                fade_dur = 0.0
            alloc = _waterfill_allocate(clean_durs, audio_duration + (n - 1) * fade_dur)
        return [(i, round(max(0.25, alloc[i]), 3)) for i in range(n)], fade_dur

    # Footage < narration: cycle clips in order until audio_duration is covered
    min_clip = min(clean_durs)
    fade_dur = 0.5 if (want_fade and min_clip >= 1.5) else 0.0

    segments = []
    covered = 0.0
    step = 0
    while covered < audio_duration - 1e-3 and step < 60:
        idx = step % n
        d = clean_durs[idx]
        if not segments:
            take = min(d, audio_duration)
            segments.append((idx, round(take, 3)))
            covered += take
        else:
            needed = audio_duration - covered + fade_dur
            if needed <= d:
                take = min(d, max(needed, fade_dur + 0.4 if fade_dur > 0 else needed))
                segments.append((idx, round(take, 3)))
                covered += take - fade_dur
                break
            segments.append((idx, round(d, 3)))
            covered += d - fade_dur
        step += 1

    return segments, fade_dur


async def probe_video_stream(file_path: Path) -> Dict[str, float]:
    ffprobe_bin = resolve_ffprobe_binary()
    if not ffprobe_bin:
        return {"duration": 0.0, "width": 0.0, "height": 0.0}

    def _probe() -> Dict[str, float]:
        try:
            proc = subprocess.run(
                [
                    ffprobe_bin,
                    "-v",
                    "error",
                    "-show_entries",
                    "format=duration:stream=codec_type,width,height",
                    "-of",
                    "json",
                    str(file_path),
                ],
                capture_output=True,
                text=True,
                timeout=20,
            )
            if proc.returncode == 0 and proc.stdout:
                data = json.loads(proc.stdout)
                dur = float(data.get("format", {}).get("duration", 0.0) or 0.0)
                w, h = 0.0, 0.0
                for s in data.get("streams") or []:
                    if s.get("codec_type") == "video":
                        w = float(s.get("width") or 0.0)
                        h = float(s.get("height") or 0.0)
                        break
                return {"duration": dur, "width": w, "height": h}
        except Exception:
            pass
        return {"duration": 0.0, "width": 0.0, "height": 0.0}

    return await asyncio.to_thread(_probe)


def build_ffmpeg_assembly_command(
    ffmpeg_bin: str,
    clip_paths: List[Path],
    segments: List[Tuple[int, float]],
    fade_dur: float,
    audio_path: Path,
    audio_duration: float,
    width: int,
    height: int,
    output_path: Path,
) -> List[str]:
    cmd: List[str] = [ffmpeg_bin, "-y"]
    for clip_idx, _seg_dur in segments:
        cmd.extend(["-i", str(clip_paths[clip_idx])])
    audio_input_idx = len(segments)
    cmd.extend(["-i", str(audio_path)])

    filter_parts: List[str] = []
    for i, (_clip_idx, seg_dur) in enumerate(segments):
        filter_parts.append(
            f"[{i}:v]trim=duration={seg_dur:.3f},setpts=PTS-STARTPTS,"
            f"scale={width}:{height}:force_original_aspect_ratio=increase,"
            f"crop={width}:{height},setsar=1,fps=30,format=yuv420p[v{i}]"
        )

    k = len(segments)
    if k == 1:
        video_map = "[v0]"
    elif fade_dur <= 0.0:
        inputs = "".join(f"[v{i}]" for i in range(k))
        filter_parts.append(f"{inputs}concat=n={k}:v=1:a=0[vout]")
        video_map = "[vout]"
    else:
        offset = segments[0][1] - fade_dur
        prev_label = "[v0]"
        for i in range(1, k):
            out_label = "[vout]" if i == k - 1 else f"[xf{i}]"
            filter_parts.append(
                f"{prev_label}[v{i}]xfade=transition=fade:duration={fade_dur:.3f}:offset={max(0.0, offset):.3f}{out_label}"
            )
            prev_label = out_label
            offset += segments[i][1] - fade_dur
        video_map = "[vout]"

    filter_complex = ";".join(filter_parts)
    cmd.extend(
        [
            "-filter_complex",
            filter_complex,
            "-map",
            video_map,
            "-map",
            f"{audio_input_idx}:a",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "22",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "44100",
            "-t",
            f"{audio_duration:.3f}",
            "-movflags",
            "+faststart",
            str(output_path),
        ]
    )
    return cmd


async def assemble_narrated_video(
    *,
    audio_path: Path,
    audio_duration_hint: float,
    selected_clips: List[dict],
    aspect_ratio: str = "9:16",
    transition_style: str = "crossfade",
    progress_cb: Optional[Callable[[str, int, str], Awaitable[None]]] = None,
) -> Tuple[Path, str, float, int]:
    """
    Download selected stock clips into an isolated temporary directory, normalize
    resolutions/aspect ratios, synchronize duration with Edge TTS narration, render
    final MP4 via FFmpeg, and always clean up temporary files.
    """
    ffmpeg_bin = resolve_ffmpeg_binary()
    if not ffmpeg_bin:
        raise VideoAssemblyError(
            "FFmpeg binary is not installed on this host. Install FFmpeg to assemble final videos."
        )
    if not audio_path.exists():
        raise VideoAssemblyError("Generated narration audio file was not found on disk.")
    if not selected_clips:
        raise VideoAssemblyError("Select at least one stock video clip before rendering.")

    width, height = ASPECT_DIMENSIONS.get(aspect_ratio, ASPECT_DIMENSIONS["9:16"])

    probed_audio_dur = await probe_duration_seconds(audio_path)
    audio_duration = probed_audio_dur if probed_audio_dur > 0 else float(audio_duration_hint or 0.0)
    if audio_duration <= 0:
        raise VideoAssemblyError("Could not determine narration audio duration.")

    export_dir = Path(settings.VIDEO_EXPORT_DIR).resolve()
    export_dir.mkdir(parents=True, exist_ok=True)
    safe_name = f"project_{uuid4().hex}.mp4"
    final_output = (export_dir / safe_name).resolve()
    if export_dir not in final_output.parents:
        raise VideoAssemblyError("Invalid video output path.")

    temp_out = (export_dir / f".tmp_{safe_name}").resolve()

    with tempfile.TemporaryDirectory(prefix="creatoros_assemble_") as tmp_dir_str:
        tmp_dir = Path(tmp_dir_str)
        downloaded_paths: List[Path] = []
        clip_durations: List[float] = []
        cached_by_url: Dict[str, Tuple[Path, float]] = {}

        total_clips = len(selected_clips)
        for idx, clip in enumerate(selected_clips):
            download_url = str(clip.get("download_url") or "")
            if download_url in cached_by_url:
                c_path, c_dur = cached_by_url[download_url]
                downloaded_paths.append(c_path)
                clip_durations.append(c_dur)
                continue

            if progress_cb:
                pct = 15 + int((idx / max(1, total_clips)) * 35)
                await progress_cb(
                    "downloading_clips",
                    pct,
                    f"Downloading stock clip {idx + 1} of {total_clips}…",
                )
            clip_dest = tmp_dir / f"clip_{idx}_{clip.get('external_id', idx)}.mp4"
            provider_name = str(clip.get("provider") or stock_video_service.default_provider_name)
            ext_id = str(clip.get("external_id") or "")
            try:
                await stock_video_service.download_stock_clip_safely(
                    download_url,
                    clip_dest,
                    provider_name=provider_name,
                    external_id=ext_id,
                )
            except StockVideoError as exc:
                raise VideoAssemblyError(
                    f"Failed downloading clip #{idx + 1} ({clip.get('title', 'clip')}): {exc.message}"
                ) from exc

            stream_info = await probe_video_stream(clip_dest)
            if stream_info["width"] <= 0 or stream_info["height"] <= 0:
                raise VideoAssemblyError(
                    f"Downloaded stock clip #{idx + 1} does not contain a valid video stream."
                )
            dur = stream_info["duration"] if stream_info["duration"] > 0 else float(clip.get("duration") or 5.0)
            cached_by_url[download_url] = (clip_dest, dur)
            downloaded_paths.append(clip_dest)
            clip_durations.append(dur)

        if progress_cb:
            await progress_cb("rendering", 60, "Synchronizing footage and rendering final MP4…")

        segments, fade_dur = compute_timeline_plan(
            clip_durations=clip_durations,
            audio_duration=audio_duration,
            transition_style=transition_style,
        )

        cmd = build_ffmpeg_assembly_command(
            ffmpeg_bin=ffmpeg_bin,
            clip_paths=downloaded_paths,
            segments=segments,
            fade_dur=fade_dur,
            audio_path=audio_path,
            audio_duration=audio_duration,
            width=width,
            height=height,
            output_path=temp_out,
        )

        def _run_ffmpeg() -> Tuple[int, str]:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=240,
            )
            return proc.returncode, proc.stderr

        try:
            rc, stderr_out = await asyncio.to_thread(_run_ffmpeg)
            if rc != 0 or not temp_out.exists() or temp_out.stat().st_size == 0:
                raise VideoAssemblyError(
                    f"FFmpeg assembly failed: {(stderr_out or 'Unknown error')[-280:]}"
                )

            temp_out.replace(final_output)
            out_dur = await probe_duration_seconds(final_output)
            final_dur = round(out_dur, 2) if out_dur > 0 else round(audio_duration, 2)
            size_bytes = final_output.stat().st_size
            logger.info(
                "Video assembly complete file=%s duration=%.2fs size=%d",
                safe_name,
                final_dur,
                size_bytes,
            )
            return final_output, safe_name, final_dur, size_bytes
        finally:
            if temp_out.exists():
                try:
                    temp_out.unlink()
                except OSError:
                    pass


def delete_assembled_video_file(file_path: str) -> None:
    if not file_path:
        return
    try:
        target = Path(file_path).resolve()
        video_root = Path(settings.VIDEO_EXPORT_DIR).resolve()
        if target.exists() and (video_root in target.parents or target.parent == video_root):
            target.unlink()
    except OSError:
        pass
