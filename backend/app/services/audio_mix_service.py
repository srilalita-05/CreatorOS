import asyncio
from dataclasses import dataclass, field
import logging
import math
from pathlib import Path
import struct
import subprocess
from typing import Any, Dict, List, Optional, Tuple
import wave

from app.core.config import settings
from app.services.dashboard_service import resolve_ffmpeg_binary

logger = logging.getLogger("creatoros.audio_mix")

BUNDLED_TRACKS: List[Dict[str, str]] = [
    {
        "key": "uplifting_tech",
        "title": "Uplifting Tech Showcase",
        "mood": "Bright, optimistic, modern keynote",
        "filename": "uplifting_tech.mp3",
    },
    {
        "key": "ambient_focus",
        "title": "Ambient Builders Pulse",
        "mood": "Warm soft chords, coding & focus",
        "filename": "ambient_focus.mp3",
    },
    {
        "key": "energetic_highlight",
        "title": "Energetic Hackathon Drive",
        "mood": "Upbeat rhythmic demo momentum",
        "filename": "energetic_highlight.mp3",
    },
]


@dataclass
class PreparedAudioMixPlan:
    audio_mode: str
    music_path: Optional[Path] = None
    narration_path: Optional[Path] = None
    narration_source: str = "none"
    narration_duration: float = 0.0
    music_track_used: str = ""
    tts_boundaries: List[Dict[str, Any]] = field(default_factory=list)
    clip_audio_slots: List[Tuple[int, float, float]] = field(default_factory=list)


def _synthesize_harmonic_track_mp3(
    ffmpeg_bin: str,
    dest_mp3: Path,
    *,
    tempo_hz: float,
    root_chords: List[Tuple[float, float, float]],
    duration_sec: float = 16.0,
) -> bool:
    """Create a copyright-free stereo instrumental background stem using pure math + FFmpeg."""
    sr = 44100
    total_samples = int(sr * duration_sec)
    wav_tmp = dest_mp3.with_suffix(".tmp.wav")
    dest_mp3.parent.mkdir(parents=True, exist_ok=True)

    chord_len = total_samples // len(root_chords)
    frames = bytearray()
    for n in range(total_samples):
        t = n / sr
        chord_idx = min(len(root_chords) - 1, n // max(1, chord_len))
        f1, f2, f3 = root_chords[chord_idx]

        # Smooth chord crossfade envelope + subtle warm LFO pulse
        local_pos = (n % max(1, chord_len)) / max(1, chord_len)
        env = math.sin(math.pi * local_pos) ** 0.4
        pulse = 0.72 + 0.28 * math.sin(2.0 * math.pi * tempo_hz * t)

        pad = (
            0.35 * math.sin(2.0 * math.pi * f1 * t)
            + 0.26 * math.sin(2.0 * math.pi * f2 * t)
            + 0.22 * math.sin(2.0 * math.pi * f3 * t)
            + 0.14 * math.sin(2.0 * math.pi * (f1 * 0.5) * t)
        )
        shimmer = 0.08 * math.sin(2.0 * math.pi * (f3 * 2.0) * t) * max(0.0, math.sin(2.0 * math.pi * tempo_hz * 2 * t))
        sample_l = max(-0.9, min(0.9, (pad * env * pulse + shimmer) * 0.42))
        sample_r = max(-0.9, min(0.9, (pad * env * pulse + shimmer * 0.85) * 0.42))
        frames.extend(struct.pack("<hh", int(sample_l * 32767), int(sample_r * 32767)))

    try:
        with wave.open(str(wav_tmp), "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(bytes(frames))

        proc = subprocess.run(
            [
                ffmpeg_bin,
                "-y",
                "-i",
                str(wav_tmp),
                "-af",
                f"afade=t=in:st=0:d=0.6,afade=t=out:st={duration_sec - 0.8:.2f}:d=0.8",
                "-c:a",
                "libmp3lame",
                "-b:a",
                "160k",
                str(dest_mp3),
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
        return proc.returncode == 0 and dest_mp3.exists() and dest_mp3.stat().st_size > 1000
    except Exception as exc:
        logger.warning("Failed generating bundled music stem %s: %s", dest_mp3.name, exc)
        return False
    finally:
        if wav_tmp.exists():
            try:
                wav_tmp.unlink()
            except OSError:
                pass


def ensure_bundled_music_tracks() -> List[Dict[str, Any]]:
    """Ensure built-in CC0 instrumental stems exist cleanly under MUSIC_ASSETS_DIR."""
    music_dir = Path(settings.MUSIC_ASSETS_DIR).resolve()
    music_dir.mkdir(parents=True, exist_ok=True)
    ffmpeg_bin = resolve_ffmpeg_binary()

    specs = {
        "uplifting_tech": (2.0, [(261.63, 329.63, 392.00), (220.00, 261.63, 329.63), (174.61, 220.00, 261.63), (196.00, 246.94, 293.66)]),
        "ambient_focus": (1.0, [(196.00, 246.94, 293.66), (174.61, 220.00, 261.63), (146.83, 174.61, 220.00), (164.81, 196.00, 246.94)]),
        "energetic_highlight": (3.0, [(293.66, 369.99, 440.00), (246.94, 293.66, 369.99), (196.00, 246.94, 293.66), (220.00, 277.18, 329.63)]),
    }

    available: List[Dict[str, Any]] = []
    for meta in BUNDLED_TRACKS:
        path = (music_dir / meta["filename"]).resolve()
        if not path.exists() and ffmpeg_bin:
            tempo, chords = specs[meta["key"]]
            _synthesize_harmonic_track_mp3(ffmpeg_bin, path, tempo_hz=tempo, root_chords=chords)
        if path.exists():
            available.append({**meta, "path": str(path), "available": True})
    return available


async def resolve_bundled_music_path(track_key: str) -> Optional[Path]:
    tracks = await asyncio.to_thread(ensure_bundled_music_tracks)
    if not tracks:
        return None
    if track_key:
        for t in tracks:
            if t["key"] == track_key:
                return Path(t["path"])
    return Path(tracks[0]["path"])


def build_ffmpeg_audio_filtergraph(
    *,
    plan: PreparedAudioMixPlan,
    input_cmd_args: List[str],
    next_input_index: int,
    slot_input_indices: List[Tuple[int, float, float, float, bool, bool]],
    intro_offset: float,
    total_video_duration: float,
    narration_speed: float = 1.0,
) -> Tuple[List[str], Optional[str]]:
    """
    Append required audio inputs and build FFmpeg filtergraph parts strictly enforcing
    all 4 modes: silent (-an), music_only, narration_only, narration_and_music (+ optional clip audio).
    Returns (filter_parts, final_audio_map_label_or_None).
    """
    mode = plan.audio_mode
    if mode == "silent":
        return [], None

    filter_parts: List[str] = []
    voice_idx: Optional[int] = None
    music_idx: Optional[int] = None

    if mode in ("narration_only", "narration_and_music") and plan.narration_path and plan.narration_path.exists():
        voice_idx = next_input_index
        next_input_index += 1
        input_cmd_args.extend(["-i", str(plan.narration_path)])

    if mode in ("music_only", "narration_and_music") and plan.music_path and plan.music_path.exists():
        music_idx = next_input_index
        next_input_index += 1
        input_cmd_args.extend(["-stream_loop", "-1", "-i", str(plan.music_path)])

    # Optional original clip audio streams (synchronized via sample-accurate anullsrc + concat)
    clip_audio_labels: List[str] = []
    for c_idx, (_inp_idx, seg_dur, timeline_start, _s, use_clip_audio, has_clip_audio) in enumerate(slot_input_indices):
        if use_clip_audio and has_clip_audio:
            lbl = f"[ca{c_idx}]"
            clip_vol = "0.45" if (voice_idx is not None) else "0.85"
            norm_lbl = f"[ca_norm_{c_idx}]"
            filter_parts.append(
                f"[{_inp_idx}:a]atrim=0:{seg_dur:.3f},asetpts=PTS-STARTPTS,"
                f"aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo,"
                f"volume={clip_vol}{norm_lbl}"
            )
            if timeline_start > 0.02:
                pre_lbl = f"[ca_pre_{c_idx}]"
                filter_parts.append(f"anullsrc=r=44100:cl=stereo:d={timeline_start:.3f}{pre_lbl}")
                filter_parts.append(
                    f"{pre_lbl}{norm_lbl}concat=n=2:v=0:a=1,"
                    f"apad=whole_dur={total_video_duration:.3f},"
                    f"atrim=0:{total_video_duration:.3f},asetpts=PTS-STARTPTS{lbl}"
                )
            else:
                filter_parts.append(
                    f"{norm_lbl}apad=whole_dur={total_video_duration:.3f},"
                    f"atrim=0:{total_video_duration:.3f},asetpts=PTS-STARTPTS{lbl}"
                )
            clip_audio_labels.append(lbl)

    voice_label: Optional[str] = None
    if voice_idx is not None:
        tempo_filter = f"atempo={min(1.5, max(0.75, narration_speed)):.3f}," if narration_speed > 1.015 else ""
        # loudnorm internally resamples to 192kHz; always resample & reset PTS before concat/sidechain
        filter_parts.append(
            f"[{voice_idx}:a]{tempo_filter}"
            f"loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100,"
            f"aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo,asetpts=PTS-STARTPTS[v_clean]"
        )
        if intro_offset > 0.02:
            filter_parts.append(f"anullsrc=r=44100:cl=stereo:d={intro_offset:.3f}[v_pre]")
            filter_parts.append(
                f"[v_pre][v_clean]concat=n=2:v=0:a=1,"
                f"apad=whole_dur={total_video_duration:.3f},"
                f"atrim=0:{total_video_duration:.3f},asetpts=PTS-STARTPTS[v_aud]"
            )
        else:
            filter_parts.append(
                f"[v_clean]apad=whole_dur={total_video_duration:.3f},"
                f"atrim=0:{total_video_duration:.3f},asetpts=PTS-STARTPTS[v_aud]"
            )
        voice_label = "[v_aud]"

    music_label: Optional[str] = None
    if music_idx is not None:
        fade_out_start = max(0.2, total_video_duration - 1.5)
        filter_parts.append(
            f"[{music_idx}:a]atrim=0:{total_video_duration:.3f},asetpts=PTS-STARTPTS,"
            f"loudnorm=I=-18:TP=-2.0:LRA=11,aresample=44100,"
            f"aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo,asetpts=PTS-STARTPTS,"
            f"afade=t=in:st=0:d=0.6,afade=t=out:st={fade_out_start:.3f}:d=1.5[m_aud]"
        )
        music_label = "[m_aud]"

    # Compose active audio tracks deterministically
    mix_inputs: List[str] = []

    if voice_label and music_label:
        # Duck music cleanly underneath voiceover using FFmpeg sidechaincompress
        filter_parts.append("[v_aud]asplit=2[v_sc][v_mix]")
        filter_parts.append(
            "[m_aud]volume=0.35[m_duck_in];"
            "[m_duck_in][v_sc]sidechaincompress=threshold=0.02:ratio=6:attack=80:release=450[m_ducked]"
        )
        mix_inputs.extend(["[v_mix]", "[m_ducked]"])
    elif voice_label:
        mix_inputs.append(voice_label)
    elif music_label:
        if clip_audio_labels:
            filter_parts.append("[m_aud]volume=0.30[m_soft]")
            mix_inputs.append("[m_soft]")
        else:
            mix_inputs.append(music_label)

    mix_inputs.extend(clip_audio_labels)

    if not mix_inputs:
        return [], None

    if len(mix_inputs) == 1:
        filter_parts.append(f"{mix_inputs[0]}atrim=0:{total_video_duration:.3f},asetpts=PTS-STARTPTS[aout]")
    else:
        joined = "".join(mix_inputs)
        filter_parts.append(
            f"{joined}amix=inputs={len(mix_inputs)}:duration=longest:dropout_transition=0:normalize=0,"
            f"atrim=0:{total_video_duration:.3f},asetpts=PTS-STARTPTS[aout]"
        )

    return filter_parts, "[aout]"
