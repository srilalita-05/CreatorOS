import asyncio
import logging
from pathlib import Path
import tempfile
from typing import Any, Awaitable, Callable, Dict, List, Optional, Tuple
from uuid import uuid4

from app.core.config import settings
from app.services.audio_mix_service import PreparedAudioMixPlan, build_ffmpeg_audio_filtergraph
from app.services.caption_branding_service import (
    build_subtitle_cues,
    prepare_logo_watermark_png,
    render_event_card_png,
    write_srt_and_ass,
)
from app.services.dashboard_service import resolve_ffmpeg_binary
from app.services.video_assembly_service import ASPECT_DIMENSIONS, VideoAssemblyError
from app.services.video_service import probe_media_metadata

logger = logging.getLogger("creatoros.event_renderer")


def _build_framing_filter(
    input_idx: int,
    seg_dur: float,
    width: int,
    height: int,
    crop_mode: str,
    out_label: str,
) -> str:
    if crop_mode == "fit_blur":
        return (
            f"[{input_idx}:v]trim=duration={seg_dur:.3f},setpts=PTS-STARTPTS,"
            f"fps=30,split=2[bg_raw_{input_idx}][fg_raw_{input_idx}];"
            f"[bg_raw_{input_idx}]scale={width}:{height}:force_original_aspect_ratio=increase,"
            f"crop={width}:{height},boxblur=20:5[bg_{input_idx}];"
            f"[fg_raw_{input_idx}]scale={width}:{height}:force_original_aspect_ratio=decrease[fg_{input_idx}];"
            f"[bg_{input_idx}][fg_{input_idx}]overlay=(W-w)/2:(H-h)/2,setsar=1,settb=AVTB,format=yuv420p{out_label}"
        )
    return (
        f"[{input_idx}:v]trim=duration={seg_dur:.3f},setpts=PTS-STARTPTS,"
        f"scale={width}:{height}:force_original_aspect_ratio=increase,"
        f"crop={width}:{height},setsar=1,fps=30,settb=AVTB,format=yuv420p{out_label}"
    )


async def render_event_reel(
    *,
    project_id: int,
    event_name: str,
    event_date: str,
    event_location: str,
    organizer: str,
    brand_color: str,
    aspect_ratio: str,
    include_title_cards: bool,
    captions_enabled: bool,
    use_event_logo: bool,
    logo_path: Optional[Path],
    storyboard_edl: Dict[str, Any],
    assets_by_id: Dict[int, Dict[str, Any]],
    audio_plan: PreparedAudioMixPlan,
    voiceover_segments: List[Dict[str, Any]],
    progress_cb: Optional[Callable[[str, int, str], Awaitable[None]]] = None,
) -> Tuple[Path, str, Optional[Path], float, int, Dict[str, Any]]:
    """
    Assemble multi-source event video sub-clips with crop/fit_blur framing, transitions,
    optional title/outro cards, watermark logo, synchronized ASS/SRT captions, and 4-mode audio.
    """
    ffmpeg_bin = resolve_ffmpeg_binary()
    if not ffmpeg_bin:
        raise VideoAssemblyError(
            "FFmpeg binary is not installed on this host. Cannot render event video.",
            status_code=422,
        )

    width, height = ASPECT_DIMENSIONS.get(aspect_ratio, ASPECT_DIMENSIONS["9:16"])
    raw_slots = list(storyboard_edl.get("timeline_clips") or [])
    if not raw_slots:
        raise VideoAssemblyError("Storyboard contains no timeline clips to render.")

    validated_slots: List[Dict[str, Any]] = []
    for sl in raw_slots:
        aid = int(sl.get("asset_id", -1))
        asset = assets_by_id.get(aid)
        if not asset or not Path(asset["file_path"]).exists():
            continue
        max_d = max(0.5, float(asset["duration_seconds"] or 5.0))
        s = max(0.0, min(float(sl.get("start_seconds", 0.0)), max(0.0, max_d - 0.5)))
        e = max(s + 0.5, min(float(sl.get("end_seconds", max_d)), max_d))
        validated_slots.append(
            {
                "asset_id": aid,
                "file_path": Path(asset["file_path"]),
                "has_audio_stream": bool(asset.get("has_audio_stream")),
                "start_seconds": round(s, 3),
                "end_seconds": round(e, 3),
                "duration": round(e - s, 3),
                "transition": str(sl.get("transition") or "crossfade"),
                "crop_mode": str(sl.get("crop_mode") or "crop"),
                "caption": str(sl.get("caption") or "").strip(),
                "use_clip_audio": bool(sl.get("use_clip_audio", False)),
            }
        )

    if not validated_slots:
        raise VideoAssemblyError("No valid source video files found for storyboard clips.")

    export_dir = Path(settings.EVENT_VIDEO_EXPORT_DIR).resolve()
    export_dir.mkdir(parents=True, exist_ok=True)
    safe_name = f"event_{project_id}_{uuid4().hex[:10]}.mp4"
    final_output = (export_dir / safe_name).resolve()
    temp_out = (export_dir / f".tmp_{safe_name}").resolve()
    srt_output = (export_dir / f"event_{project_id}_{uuid4().hex[:10]}.srt").resolve()

    card_dur = 2.2
    fade_dur = 0.4

    with tempfile.TemporaryDirectory(prefix="creatoros_event_render_") as tmp_str:
        tmp_dir = Path(tmp_str)
        cmd: List[str] = [ffmpeg_bin, "-y"]
        filter_parts: List[str] = []
        v_segments: List[Tuple[str, float, str]] = []  # (label, dur, transition_into_this)
        next_idx = 0

        # 1. Optional Intro Title Card
        intro_offset = 0.0
        if include_title_cards:
            sub_default = " · ".join(p for p in (event_date.strip(), event_location.strip()) if p)
            intro_png = render_event_card_png(
                tmp_dir / "intro_card.png",
                width=width,
                height=height,
                title_text=str(storyboard_edl.get("title_card_text") or event_name),
                subtitle_text=str(storyboard_edl.get("title_card_subtitle") or sub_default),
                badge_text="EVENT HIGHLIGHTS",
                footer_text=organizer,
                brand_color=brand_color,
                logo_path=logo_path if (use_event_logo and logo_path) else None,
            )
            cmd.extend(["-loop", "1", "-t", f"{card_dur:.2f}", "-i", str(intro_png)])
            filter_parts.append(
                f"[{next_idx}:v]scale={width}:{height},setsar=1,fps=30,settb=AVTB,format=yuv420p[vc_intro]"
            )
            v_segments.append(("[vc_intro]", card_dur, "none"))
            intro_offset = max(0.0, card_dur - fade_dur)
            next_idx += 1

        # 2. Sub-clip Inputs & Timeline Timing Tracking
        cursor_t = intro_offset
        slot_timeline_windows: List[Dict[str, Any]] = []
        slot_audio_meta: List[Tuple[int, float, float, float, bool, bool]] = []

        for idx, sl in enumerate(validated_slots):
            seg_dur = sl["duration"]
            trans_in = sl["transition"] if (idx > 0 or include_title_cards) and seg_dur > 1.0 else "none"
            cmd.extend(
                [
                    "-ss",
                    f"{sl['start_seconds']:.3f}",
                    "-to",
                    f"{sl['end_seconds']:.3f}",
                    "-i",
                    str(sl["file_path"]),
                ]
            )
            out_lbl = f"[vs_{idx}]"
            filter_parts.append(
                _build_framing_filter(
                    next_idx,
                    seg_dur=seg_dur,
                    width=width,
                    height=height,
                    crop_mode=sl["crop_mode"],
                    out_label=out_lbl,
                )
            )
            v_segments.append((out_lbl, seg_dur, trans_in))

            tl_start = cursor_t
            eff_fade = fade_dur if trans_in == "crossfade" else 0.0
            tl_end = tl_start + seg_dur
            slot_timeline_windows.append(
                {
                    "slot_index": idx,
                    "timeline_start": tl_start,
                    "timeline_end": tl_end,
                    "caption": sl["caption"],
                }
            )
            slot_audio_meta.append(
                (
                    next_idx,
                    seg_dur,
                    tl_start,
                    sl["start_seconds"],
                    sl["use_clip_audio"],
                    sl["has_audio_stream"],
                )
            )
            cursor_t = tl_end - eff_fade
            next_idx += 1

        # 3. Optional Outro Card
        if include_title_cards:
            outro_png = render_event_card_png(
                tmp_dir / "outro_card.png",
                width=width,
                height=height,
                title_text=str(storyboard_edl.get("outro_card_text") or event_name),
                subtitle_text=str(
                    storyboard_edl.get("outro_card_subtitle") or (organizer or "Thank you for building with us")
                ),
                badge_text="HIGHLIGHT REEL",
                footer_text=" · ".join(p for p in (event_date.strip(), event_location.strip()) if p),
                brand_color=brand_color,
                logo_path=logo_path if (use_event_logo and logo_path) else None,
            )
            cmd.extend(["-loop", "1", "-t", f"{card_dur:.2f}", "-i", str(outro_png)])
            filter_parts.append(
                f"[{next_idx}:v]scale={width}:{height},setsar=1,fps=30,settb=AVTB,format=yuv420p[vc_outro]"
            )
            outro_trans = "crossfade" if card_dur > 1.0 else "none"
            v_segments.append(("[vc_outro]", card_dur, outro_trans))
            next_idx += 1

        # 4. Concatenate / xfade Video Segments
        if len(v_segments) == 1:
            video_map = v_segments[0][0]
            total_video_duration = v_segments[0][1]
        else:
            prev_lbl = v_segments[0][0]
            cur_offset = v_segments[0][1]
            for k in range(1, len(v_segments)):
                lbl_k, dur_k, trans_k = v_segments[k]
                out_k = "[vbase]" if k == len(v_segments) - 1 else f"[vx_{k}]"
                use_xfade = trans_k == "crossfade" and dur_k >= (fade_dur + 0.4) and cur_offset > fade_dur
                if use_xfade:
                    xf_offset = max(0.0, cur_offset - fade_dur)
                    filter_parts.append(
                        f"{prev_lbl}{lbl_k}xfade=transition=fade:duration={fade_dur:.3f}:offset={xf_offset:.3f}{out_k}"
                    )
                    cur_offset = xf_offset + dur_k
                else:
                    # Short fall-back hard concat step
                    filter_parts.append(f"{prev_lbl}{lbl_k}concat=n=2:v=1:a=0{out_k}")
                    cur_offset += dur_k
                prev_lbl = out_k
            video_map = prev_lbl
            total_video_duration = round(cur_offset, 3)

        # 5. Optional Event Logo Watermark Overlay
        if use_event_logo and logo_path and logo_path.exists():
            wm_png = prepare_logo_watermark_png(
                logo_path,
                tmp_dir / "watermark.png",
                target_width=width,
            )
            if wm_png is not None:
                wm_idx = next_idx
                next_idx += 1
                cmd.extend(["-i", str(wm_png)])
                filter_parts.append(f"{video_map}[{wm_idx}:v]overlay=W-w-32:32[vwm]")
                video_map = "[vwm]"

        outro_start = max(1.0, total_video_duration - card_dur) if include_title_cards else total_video_duration
        speaking_window = max(2.0, outro_start - intro_offset)
        narration_speed = 1.0
        if audio_plan.narration_path and audio_plan.narration_duration > speaking_window and speaking_window > 4.0:
            narration_speed = min(1.32, max(1.0, (audio_plan.narration_duration + 0.15) / speaking_window))
        subtitle_time_scale = 1.0 / narration_speed

        # 6. Optional Captions / Subtitles (.srt saved permanently + .ass burned into video)
        saved_srt_path: Optional[Path] = None
        cues = build_subtitle_cues(
            timeline_slot_windows=slot_timeline_windows,
            tts_boundaries=audio_plan.tts_boundaries,
            voiceover_segments=voiceover_segments,
            narration_script=str(storyboard_edl.get("narration_script") or ""),
            intro_offset=intro_offset,
            total_duration=total_video_duration,
            caption_end_limit=(outro_start - 0.12) if include_title_cards else total_video_duration,
            time_scale=subtitle_time_scale,
        )
        if cues:
            ass_local = tmp_dir / "captions.ass"
            saved_srt_path, _ass = write_srt_and_ass(
                cues,
                srt_dest=srt_output,
                ass_dest=ass_local,
                width=width,
                height=height,
            )
            if captions_enabled:
                filter_parts.append(f"{video_map}ass=captions.ass[vcap]")
                video_map = "[vcap]"

        # 7. Audio Mixing Filtergraph (Strict 4-mode enforcement)
        audio_parts, audio_map = build_ffmpeg_audio_filtergraph(
            plan=audio_plan,
            input_cmd_args=cmd,
            next_input_index=next_idx,
            slot_input_indices=slot_audio_meta,
            intro_offset=intro_offset,
            total_video_duration=total_video_duration,
            narration_speed=narration_speed,
        )
        filter_parts.extend(audio_parts)

        filter_complex_str = ";".join(filter_parts)

        cmd.extend(
            [
                "-filter_complex",
                filter_complex_str,
                "-map",
                video_map,
            ]
        )
        if audio_map is not None:
            cmd.extend(["-map", audio_map, "-c:a", "aac", "-b:a", "192k", "-ar", "44100"])
        else:
            cmd.append("-an")

        cmd.extend(
            [
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "21",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                "-progress",
                "pipe:1",
                "-nostats",
                str(temp_out),
            ]
        )

        if progress_cb:
            await progress_cb("rendering", 62, "Rendering timeline clips, captions, and audio…")

        last_pct_sent = 62
        stderr_chunks: List[bytes] = []

        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=str(tmp_dir),
        )

        async def _read_stderr() -> None:
            assert proc.stderr is not None
            while True:
                data = await proc.stderr.read(4096)
                if not data:
                    break
                stderr_chunks.append(data)

        async def _read_progress() -> None:
            nonlocal last_pct_sent
            assert proc.stdout is not None
            while True:
                line_bytes = await proc.stdout.readline()
                if not line_bytes:
                    break
                line = line_bytes.decode("utf-8", errors="ignore").strip()
                if line.startswith("out_time_us=") and progress_cb:
                    try:
                        us_val = int(line.split("=", 1)[1])
                        sec_done = us_val / 1_000_000.0
                        frac = min(1.0, max(0.0, sec_done / max(1.0, total_video_duration)))
                        pct = 62 + int(frac * 33)
                        if pct >= last_pct_sent + 5:
                            last_pct_sent = pct
                            await progress_cb(
                                "rendering",
                                pct,
                                f"Encoding final reel ({pct}%)…",
                            )
                    except ValueError:
                        pass

        try:
            await asyncio.wait_for(
                asyncio.gather(_read_stderr(), _read_progress(), proc.wait()),
                timeout=max(60, int(settings.FFMPEG_RENDER_TIMEOUT_SECONDS)),
            )
        except (TimeoutError, asyncio.TimeoutError) as exc:
            try:
                proc.kill()
            except ProcessLookupError:
                pass
            if temp_out.exists():
                temp_out.unlink(missing_ok=True)
            raise VideoAssemblyError(
                "FFmpeg rendering exceeded configured timeout.",
                status_code=504,
            ) from exc

        if proc.returncode != 0 or not temp_out.exists() or temp_out.stat().st_size == 0:
            err_msg = b"".join(stderr_chunks).decode("utf-8", errors="ignore")[-400:]
            if temp_out.exists():
                temp_out.unlink(missing_ok=True)
            raise VideoAssemblyError(f"FFmpeg event assembly failed: {err_msg}", status_code=422)

        if progress_cb:
            await progress_cb("finalizing", 97, "Validating rendered MP4 output streams…")

        temp_out.replace(final_output)
        out_meta = await probe_media_metadata(final_output)
        if out_meta.get("corrupted") or not out_meta.get("has_video_stream"):
            final_output.unlink(missing_ok=True)
            raise VideoAssemblyError("Rendered MP4 failed ffprobe validation.")

        if audio_plan.audio_mode == "silent" and out_meta.get("has_audio_stream"):
            final_output.unlink(missing_ok=True)
            raise VideoAssemblyError("Silent mode validation error: unexpected audio stream present.")

        final_dur = round(float(out_meta.get("duration_seconds") or total_video_duration), 2)
        size_bytes = final_output.stat().st_size
        metadata_summary = {
            "width": out_meta.get("width"),
            "height": out_meta.get("height"),
            "fps": out_meta.get("fps"),
            "video_codec": out_meta.get("video_codec"),
            "audio_codec": out_meta.get("audio_codec"),
            "has_audio_stream": out_meta.get("has_audio_stream"),
            "audio_mode": audio_plan.audio_mode,
            "narration_source": audio_plan.narration_source,
            "music_track_used": audio_plan.music_track_used,
            "captions_burned": bool(captions_enabled and saved_srt_path is not None),
            "subtitles_cues_count": len(cues),
            "clips_rendered": len(validated_slots),
        }
        return (
            final_output,
            safe_name,
            saved_srt_path,
            final_dur,
            size_bytes,
            metadata_summary,
        )
