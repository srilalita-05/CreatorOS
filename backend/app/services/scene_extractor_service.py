import asyncio
from dataclasses import dataclass, field
import logging
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from typing import Dict, List, Optional, Tuple

from app.core.config import settings
from app.llm.groq_client import GroqServiceError, groq_service
from app.services.dashboard_service import resolve_ffmpeg_binary

logger = logging.getLogger("creatoros.scene_extractor")

_BLACK_RE = re.compile(r"black_start:(?P<start>\d+(?:\.\d+)?)\s+black_end:(?P<end>\d+(?:\.\d+)?)")
_SCDET_RE = re.compile(r"lavfi\.scd\.time:\s*(?P<time>\d+(?:\.\d+)?)")
_MAX_VOL_RE = re.compile(r"max_volume:\s*(?P<db>-?\d+(?:\.\d+)?|inf|-inf)\s*dB", re.IGNORECASE)

_GROQ_CHUNK_LIMIT_BYTES = 20 * 1024 * 1024


@dataclass
class ExtractedCandidateScene:
    scene_index: int
    start_seconds: float
    end_seconds: float
    keyframe_paths: List[str] = field(default_factory=list)
    transcript_excerpt: str = ""
    has_audible_speech: bool = False


@dataclass
class MediaExtractionResult:
    candidate_scenes: List[ExtractedCandidateScene]
    transcript_text: str = ""
    transcript_segments: List[Dict[str, object]] = field(default_factory=list)
    transcription_status: str = "skipped"
    transcription_note: str = ""
    black_intervals: List[Tuple[float, float]] = field(default_factory=list)
    cut_timestamps: List[float] = field(default_factory=list)


def _subtract_intervals(
    duration: float,
    black_spans: List[Tuple[float, float]],
) -> List[Tuple[float, float]]:
    if duration <= 0.1:
        return []
    merged_black: List[Tuple[float, float]] = []
    for s, e in sorted(black_spans):
        cs = max(0.0, min(duration, s))
        ce = max(cs, min(duration, e))
        if ce - cs < 0.25:
            continue
        if merged_black and cs <= merged_black[-1][1] + 0.15:
            merged_black[-1] = (merged_black[-1][0], max(merged_black[-1][1], ce))
        else:
            merged_black.append((cs, ce))

    playable: List[Tuple[float, float]] = []
    cursor = 0.0
    for bs, be in merged_black:
        if bs - cursor >= 0.4:
            playable.append((round(cursor, 2), round(bs, 2)))
        cursor = max(cursor, be)
    if duration - cursor >= 0.4:
        playable.append((round(cursor, 2), round(duration, 2)))

    return playable if playable else [(0.0, round(duration, 2))]


def _build_candidate_intervals(
    duration: float,
    black_spans: List[Tuple[float, float]],
    cut_times: List[float],
    *,
    max_scenes: int,
    min_scene_len: float = 2.0,
) -> List[Tuple[float, float]]:
    playable_spans = _subtract_intervals(duration, black_spans)
    raw_segments: List[Tuple[float, float]] = []

    clean_cuts = sorted(t for t in cut_times if 0.2 < t < duration - 0.2)
    for span_start, span_end in playable_spans:
        local_cuts = [c for c in clean_cuts if span_start + 0.5 < c < span_end - 0.5]
        points = [span_start, *local_cuts, span_end]
        for i in range(len(points) - 1):
            a, b = points[i], points[i + 1]
            if b - a > 0.2:
                raw_segments.append((a, b))

    # Merge overly tiny adjacent sub-segments within contiguous spans
    merged: List[Tuple[float, float]] = []
    for s, e in raw_segments:
        if merged and abs(s - merged[-1][1]) < 0.05 and (merged[-1][1] - merged[-1][0]) < min_scene_len:
            merged[-1] = (merged[-1][0], e)
        elif merged and (e - s) < min_scene_len and abs(s - merged[-1][1]) < 0.05:
            merged[-1] = (merged[-1][0], e)
        else:
            merged.append((s, e))

    # Subdivide long static shots (>10s) so presentations or coding demos remain navigable
    subdivided: List[Tuple[float, float]] = []
    for s, e in merged:
        span_len = e - s
        if span_len > 10.0:
            chunks = max(2, min(max_scenes, int(round(span_len / 6.5))))
            step = span_len / chunks
            for k in range(chunks):
                cs = round(s + k * step, 2)
                ce = round(e if k == chunks - 1 else s + (k + 1) * step, 2)
                if ce - cs >= 0.4:
                    subdivided.append((cs, ce))
        else:
            subdivided.append((round(s, 2), round(e, 2)))

    if not subdivided:
        subdivided = [(0.0, round(duration, 2))]

    # Cap total intervals so keyframes per video never exceed MAX_KEYFRAMES_PER_VIDEO
    if len(subdivided) > max_scenes:
        step = len(subdivided) / max_scenes
        sampled = [subdivided[int(i * step)] for i in range(max_scenes)]
        return sampled
    return subdivided


async def _detect_visual_cuts_and_black(
    ffmpeg_bin: str,
    video_path: Path,
) -> Tuple[List[Tuple[float, float]], List[float]]:
    def _run() -> Tuple[List[Tuple[float, float]], List[float]]:
        proc = subprocess.run(
            [
                ffmpeg_bin,
                "-v",
                "info",
                "-i",
                str(video_path),
                "-vf",
                "fps=6,scale=320:-2,blackdetect=d=0.3:pix_th=0.10,scdet=t=10",
                "-an",
                "-f",
                "null",
                "-",
            ],
            capture_output=True,
            text=True,
            timeout=120,
        )
        stderr = proc.stderr or ""
        blacks: List[Tuple[float, float]] = []
        cuts: List[float] = []
        for line in stderr.splitlines():
            m_b = _BLACK_RE.search(line)
            if m_b:
                blacks.append((float(m_b.group("start")), float(m_b.group("end"))))
            m_c = _SCDET_RE.search(line)
            if m_c:
                cuts.append(float(m_c.group("time")))
        return blacks, cuts

    try:
        return await asyncio.to_thread(_run)
    except Exception as exc:
        logger.warning("Visual cut detection failed cleanly on %s: %s", video_path.name, exc)
        return [], []


async def _extract_frame_jpeg(
    ffmpeg_bin: str,
    video_path: Path,
    timestamp_sec: float,
    dest_path: Path,
) -> bool:
    def _grab() -> bool:
        proc = subprocess.run(
            [
                ffmpeg_bin,
                "-y",
                "-ss",
                f"{max(0.0, timestamp_sec):.2f}",
                "-i",
                str(video_path),
                "-frames:v",
                "1",
                "-vf",
                "scale=640:-2",
                "-q:v",
                "3",
                str(dest_path),
            ],
            capture_output=True,
            text=True,
            timeout=25,
        )
        return proc.returncode == 0 and dest_path.exists() and dest_path.stat().st_size > 800

    try:
        ok = await asyncio.to_thread(_grab)
        if not ok and dest_path.exists():
            dest_path.unlink()
        return ok
    except Exception:
        if dest_path.exists():
            try:
                dest_path.unlink()
            except OSError:
                pass
        return False


async def _probe_audio_max_volume_db(ffmpeg_bin: str, audio_path: Path) -> Optional[float]:
    def _vol() -> Optional[float]:
        proc = subprocess.run(
            [ffmpeg_bin, "-i", str(audio_path), "-af", "volumedetect", "-f", "null", "-"],
            capture_output=True,
            text=True,
            timeout=45,
        )
        m = _MAX_VOL_RE.search(proc.stderr or "")
        if not m:
            return None
        val = m.group("db").lower()
        if val == "-inf":
            return -91.0
        if val == "inf":
            return 0.0
        return float(val)

    try:
        return await asyncio.to_thread(_vol)
    except Exception:
        return None


async def _transcribe_video_audio_resilient(
    ffmpeg_bin: str,
    video_path: Path,
    duration_seconds: float,
) -> Tuple[str, List[Dict[str, object]], str, str]:
    """
    Extract 16kHz mono MP3 audio safely, skip near-silent tracks, chunk >20MB files for Groq,
    and gracefully recover if Groq transcription fails without blocking visual scene analysis.
    """
    if not groq_service.is_configured:
        return "", [], "skipped_unconfigured", "GROQ_API_KEY not configured; relying on visual analysis."

    with tempfile.TemporaryDirectory(prefix="creatoros_stt_") as tmp_str:
        tmp_dir = Path(tmp_str)
        mp3_path = tmp_dir / "speech_16k.mp3"

        def _extract() -> bool:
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
                    str(mp3_path),
                ],
                capture_output=True,
                text=True,
                timeout=120,
            )
            return proc.returncode == 0 and mp3_path.exists() and mp3_path.stat().st_size > 0

        extracted = await asyncio.to_thread(_extract)
        if not extracted:
            return "", [], "no_extractable_audio", "No extractable audio track present; analyzed visually."

        max_db = await _probe_audio_max_volume_db(ffmpeg_bin, mp3_path)
        if max_db is not None and max_db < -55.0:
            return (
                "",
                [],
                "skipped_silent_audio",
                f"Audio signal is silent ({max_db:.1f} dB max); analyzed visually.",
            )

        chunk_paths: List[Tuple[Path, float]] = []
        if mp3_path.stat().st_size <= _GROQ_CHUNK_LIMIT_BYTES:
            chunk_paths.append((mp3_path, 0.0))
        else:
            seg_pattern = tmp_dir / "chunk_%03d.mp3"

            def _split() -> List[Path]:
                subprocess.run(
                    [
                        ffmpeg_bin,
                        "-y",
                        "-i",
                        str(mp3_path),
                        "-f",
                        "segment",
                        "-segment_time",
                        "600",
                        "-c",
                        "copy",
                        str(seg_pattern),
                    ],
                    capture_output=True,
                    text=True,
                    timeout=90,
                    check=True,
                )
                return sorted(tmp_dir.glob("chunk_*.mp3"))

            try:
                parts = await asyncio.to_thread(_split)
                for idx, p in enumerate(parts):
                    chunk_paths.append((p, idx * 600.0))
            except Exception:
                chunk_paths = [(mp3_path, 0.0)]

        all_segments: List[Dict[str, object]] = []
        all_texts: List[str] = []
        try:
            for c_path, offset_sec in chunk_paths:
                tr = await groq_service.transcribe_audio(c_path)
                if tr.text.strip():
                    all_texts.append(tr.text.strip())
                if tr.segments:
                    for seg in tr.segments:
                        all_segments.append(
                            {
                                "start": round(float(seg.start) + offset_sec, 2),
                                "end": round(float(seg.end) + offset_sec, 2),
                                "text": seg.text.strip(),
                            }
                        )
                elif tr.text.strip():
                    all_segments.append(
                        {
                            "start": round(offset_sec, 2),
                            "end": round(max(offset_sec + 1.0, duration_seconds), 2),
                            "text": tr.text.strip(),
                        }
                    )

            full_text = " ".join(all_texts).strip()
            if not full_text:
                return "", [], "empty_speech", "No clear spoken words detected (background ambiance/noise)."
            return (
                full_text,
                all_segments,
                "transcribed",
                f"Transcribed {len(all_segments)} speech segments via Groq Whisper.",
            )
        except GroqServiceError as exc:
            logger.warning("Groq Whisper transcription failed cleanly (%s): %s", video_path.name, exc.message)
            return (
                "",
                [],
                "transcription_error",
                f"Speech transcription unavailable ({exc.message}); visual keyframes analyzed.",
            )


async def extract_video_scenes_and_transcript(
    *,
    video_path: Path,
    project_id: int,
    asset_id: int,
    duration_seconds: float,
    has_audio_stream: bool,
) -> MediaExtractionResult:
    """
    Extract FFmpeg visual scene boundaries, black-filtered keyframe JPEGs (capped at MAX_KEYFRAMES_PER_VIDEO),
    and resilient Groq Whisper speech segments aligned to each candidate scene interval.
    """
    ffmpeg_bin = resolve_ffmpeg_binary()
    dur = max(0.5, float(duration_seconds or 1.0))
    max_frames = max(2, int(settings.MAX_KEYFRAMES_PER_VIDEO))
    min_scene_len = max(1.0, float(settings.SCENE_MIN_DURATION_SECONDS))

    if not ffmpeg_bin or not video_path.exists():
        return MediaExtractionResult(
            candidate_scenes=[
                ExtractedCandidateScene(scene_index=0, start_seconds=0.0, end_seconds=round(dur, 2))
            ],
            transcription_status="skipped_no_ffmpeg",
            transcription_note="FFmpeg unavailable; using single full-duration candidate interval.",
        )

    black_spans, cut_times = await _detect_visual_cuts_and_black(ffmpeg_bin, video_path)
    intervals = _build_candidate_intervals(
        duration=dur,
        black_spans=black_spans,
        cut_times=cut_times,
        max_scenes=max_frames,
        min_scene_len=min_scene_len,
    )

    frame_dir = (Path(settings.KEYFRAME_DIR) / f"project_{project_id}" / f"asset_{asset_id}").resolve()
    if frame_dir.exists():
        shutil.rmtree(frame_dir, ignore_errors=True)
    frame_dir.mkdir(parents=True, exist_ok=True)

    frames_remaining = max_frames
    candidate_scenes: List[ExtractedCandidateScene] = []
    for idx, (start_s, end_s) in enumerate(intervals):
        kf_paths: List[str] = []
        if frames_remaining > 0:
            # Extract midpoint frame, or two frames when few candidate scenes exist in longer footage
            span = max(0.2, end_s - start_s)
            wants_two = len(intervals) <= max_frames // 2 and span >= 4.0 and frames_remaining >= 2
            sample_times = (
                [round(start_s + span * 0.3, 2), round(start_s + span * 0.72, 2)]
                if wants_two
                else [round(start_s + span * 0.5, 2)]
            )
            for f_sub_idx, ts in enumerate(sample_times):
                out_jpg = (frame_dir / f"scene_{idx:02d}_{f_sub_idx}_{ts:.2f}s.jpg").resolve()
                if frame_dir in out_jpg.parents:
                    if await _extract_frame_jpeg(ffmpeg_bin, video_path, ts, out_jpg):
                        kf_paths.append(str(out_jpg))
                        frames_remaining -= 1

        candidate_scenes.append(
            ExtractedCandidateScene(
                scene_index=idx,
                start_seconds=start_s,
                end_seconds=end_s,
                keyframe_paths=kf_paths,
            )
        )

    transcript_text = ""
    transcript_segments: List[Dict[str, object]] = []
    tr_status = "skipped_silent_video"
    tr_note = "Video has no audio track; visual analysis only."

    if has_audio_stream:
        (
            transcript_text,
            transcript_segments,
            tr_status,
            tr_note,
        ) = await _transcribe_video_audio_resilient(ffmpeg_bin, video_path, dur)

    # Align transcript segments to each candidate scene interval
    for sc in candidate_scenes:
        overlapping = [
            str(seg["text"])
            for seg in transcript_segments
            if float(seg["end"]) >= sc.start_seconds and float(seg["start"]) <= sc.end_seconds
        ]
        sc.transcript_excerpt = " ".join(overlapping).strip()[:400]
        sc.has_audible_speech = bool(sc.transcript_excerpt)

    return MediaExtractionResult(
        candidate_scenes=candidate_scenes,
        transcript_text=transcript_text,
        transcript_segments=transcript_segments,
        transcription_status=tr_status,
        transcription_note=tr_note,
        black_intervals=black_spans,
        cut_timestamps=cut_times,
    )
