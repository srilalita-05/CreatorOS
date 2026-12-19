from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont


@dataclass
class SubtitleCue:
    start: float
    end: float
    text: str


def _parse_hex_rgb(hex_color: str, fallback: Tuple[int, int, int] = (79, 70, 229)) -> Tuple[int, int, int]:
    cleaned = (hex_color or "").strip().lstrip("#")
    if len(cleaned) != 6:
        return fallback
    try:
        return (int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16))
    except ValueError:
        return fallback


def _load_font(size: int, *, bold: bool = True) -> ImageFont.ImageFont | ImageFont.FreeTypeFont:
    candidates = (
        [
            "C:/Windows/Fonts/segoeuib.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]
        if bold
        else [
            "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
    )
    for fp in candidates:
        if Path(fp).is_file():
            try:
                return ImageFont.truetype(fp, size=size)
            except OSError:
                continue
    return ImageFont.load_default(size=size)


def _wrap_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.ImageFont | ImageFont.FreeTypeFont,
    max_width: int,
) -> List[str]:
    words = (text or "").split()
    if not words:
        return []
    lines: List[str] = []
    cur = words[0]
    for w in words[1:]:
        candidate = f"{cur} {w}"
        bbox = draw.textbbox((0, 0), candidate, font=font)
        if bbox[2] - bbox[0] <= max_width:
            cur = candidate
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines[:5]


def render_event_card_png(
    dest_path: Path,
    *,
    width: int,
    height: int,
    title_text: str,
    subtitle_text: str = "",
    badge_text: str = "",
    footer_text: str = "",
    brand_color: str = "#4F46E5",
    logo_path: Optional[Path] = None,
) -> Path:
    """Render an event intro or outro card PNG with crisp typography, accent bars, and optional logo."""
    r, g, b = _parse_hex_rgb(brand_color)
    img = Image.new("RGB", (width, height), (9, 13, 28))
    draw = ImageDraw.Draw(img, "RGBA")

    # Subtle vertical ambient gradient tinted cleanly by brand color
    for y in range(0, height, 4):
        ratio = y / max(1, height)
        bg_r = int(9 + (r * 0.16) * (1.0 - ratio))
        bg_g = int(13 + (g * 0.16) * (1.0 - ratio))
        bg_b = int(28 + (b * 0.22) * (1.0 - ratio))
        draw.rectangle([(0, y), (width, min(height, y + 4))], fill=(bg_r, bg_g, bg_b, 255))

    # Accent frame bar at top and bottom
    bar_h = max(10, int(height * 0.008))
    draw.rectangle([(0, 0), (width, bar_h)], fill=(r, g, b, 255))
    draw.rectangle([(0, height - bar_h), (width, height)], fill=(r, g, b, 200))

    short_side = min(width, height)
    title_font = _load_font(max(36, int(short_side * 0.068)), bold=True)
    sub_font = _load_font(max(22, int(short_side * 0.032)), bold=False)
    badge_font = _load_font(max(18, int(short_side * 0.024)), bold=True)

    y_cursor = int(height * 0.20)

    # Optional centered event logo above title
    if logo_path and logo_path.exists():
        try:
            with Image.open(logo_path) as raw_logo:
                logo = raw_logo.convert("RGBA")
                max_logo_w = int(width * 0.22)
                max_logo_h = int(height * 0.16)
                logo.thumbnail((max_logo_w, max_logo_h), Image.Resampling.LANCZOS)
                lx = (width - logo.width) // 2
                ly = max(int(height * 0.12), y_cursor - logo.height // 2)
                img.paste(logo, (lx, ly), logo)
                y_cursor = ly + logo.height + int(height * 0.05)
        except Exception:
            pass

    if badge_text:
        b_upper = badge_text.strip().upper()[:42]
        bb = draw.textbbox((0, 0), b_upper, font=badge_font)
        bw = (bb[2] - bb[0]) + 44
        bh = (bb[3] - bb[1]) + 20
        bx = (width - bw) // 2
        draw.rounded_rectangle(
            [(bx, y_cursor), (bx + bw, y_cursor + bh)],
            radius=bh // 2,
            fill=(r, g, b, 65),
            outline=(min(255, r + 55), min(255, g + 55), min(255, b + 55), 180),
            width=2,
        )
        draw.text((bx + 22, y_cursor + 9), b_upper, font=badge_font, fill=(224, 231, 255, 255))
        y_cursor += bh + int(height * 0.045)

    max_txt_w = int(width * 0.82)
    title_lines = _wrap_text(draw, title_text or "Event Highlights", title_font, max_txt_w)
    for line in title_lines:
        lb = draw.textbbox((0, 0), line, font=title_font)
        lw = lb[2] - lb[0]
        lh = lb[3] - lb[1]
        draw.text(((width - lw) // 2, y_cursor), line, font=title_font, fill=(255, 255, 255, 255))
        y_cursor += lh + int(short_side * 0.022)

    if subtitle_text:
        y_cursor += int(height * 0.02)
        sub_lines = _wrap_text(draw, subtitle_text, sub_font, max_txt_w)
        for line in sub_lines[:3]:
            sb = draw.textbbox((0, 0), line, font=sub_font)
            sw = sb[2] - sb[0]
            sh = sb[3] - sb[1]
            draw.text(((width - sw) // 2, y_cursor), line, font=sub_font, fill=(203, 213, 225, 255))
            y_cursor += sh + int(short_side * 0.015)

    if footer_text:
        fb = draw.textbbox((0, 0), footer_text, font=badge_font)
        fw = fb[2] - fb[0]
        draw.text(
            ((width - fw) // 2, int(height * 0.86)),
            footer_text[:70],
            font=badge_font,
            fill=(165, 180, 252, 230),
        )

    dest_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(dest_path), format="PNG")
    return dest_path


def prepare_logo_watermark_png(
    logo_path: Path,
    dest_path: Path,
    *,
    target_width: int,
) -> Optional[Path]:
    """Scale logo cleanly onto a subtle dark translucent pill badge so watermarks pop on light/dark footage."""
    if not logo_path.exists():
        return None
    try:
        with Image.open(logo_path) as raw:
            logo = raw.convert("RGBA")
            max_w = max(72, int(target_width * 0.12))
            max_h = max(48, int(max_w * 0.75))
            logo.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)

            pad = 10
            canvas = Image.new("RGBA", (logo.width + pad * 2, logo.height + pad * 2), (0, 0, 0, 0))
            draw = ImageDraw.Draw(canvas, "RGBA")
            draw.rounded_rectangle(
                [(0, 0), (canvas.width - 1, canvas.height - 1)],
                radius=14,
                fill=(9, 13, 28, 165),
                outline=(255, 255, 255, 55),
                width=1,
            )
            canvas.paste(logo, (pad, pad), logo)
            canvas.save(str(dest_path), format="PNG")
            return dest_path
    except Exception:
        return None


def _format_srt_ts(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000)))
    hrs, rem = divmod(ms_total, 3_600_000)
    mins, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def _format_ass_ts(seconds: float) -> str:
    cs_total = max(0, int(round(seconds * 100)))
    hrs, rem = divmod(cs_total, 360_000)
    mins, rem = divmod(rem, 6_000)
    secs, cs = divmod(rem, 100)
    return f"{hrs:d}:{mins:02d}:{secs:02d}.{cs:02d}"


def _finalize_cues(raw_cues: List[SubtitleCue], *, max_end: float) -> List[SubtitleCue]:
    """Ensure subtitle cues are strictly non-overlapping, readable, and never overrun title/outro cards."""
    cleaned: List[SubtitleCue] = []
    for cue in raw_cues:
        txt = cue.text.strip()
        if not txt:
            continue
        s = max(0.0, cue.start)
        e = min(max_end, cue.end)
        if s >= max_end - 0.30:
            if cleaned and len(cleaned[-1].text) + len(txt) < 120:
                cleaned[-1] = SubtitleCue(
                    start=cleaned[-1].start,
                    end=round(max_end, 2),
                    text=f"{cleaned[-1].text} {txt}",
                )
            continue
        if cleaned and s < cleaned[-1].end:
            s = cleaned[-1].end
        if e - s < 0.30:
            if cleaned and len(cleaned[-1].text) + len(txt) < 120:
                cleaned[-1] = SubtitleCue(
                    start=cleaned[-1].start,
                    end=round(min(max_end, max(cleaned[-1].end, e)), 2),
                    text=f"{cleaned[-1].text} {txt}",
                )
            continue
        cleaned.append(SubtitleCue(start=round(s, 2), end=round(e, 2), text=txt))
    return cleaned


def build_subtitle_cues(
    *,
    timeline_slot_windows: List[Dict[str, Any]],
    tts_boundaries: List[Dict[str, Any]],
    voiceover_segments: List[Dict[str, Any]],
    narration_script: str,
    intro_offset: float,
    total_duration: float,
    caption_end_limit: Optional[float] = None,
    time_scale: float = 1.0,
) -> List[SubtitleCue]:
    """
    Build synchronized subtitle cues honoring speech timings when available,
    otherwise falling back to storyboard per-clip contextual captions.
    """
    ceiling = min(total_duration, caption_end_limit if caption_end_limit is not None else total_duration)
    cues: List[SubtitleCue] = []

    if tts_boundaries:
        # Group WordBoundary events into crisp 5-7 word readable subtitle phrases
        word_events = [b for b in tts_boundaries if b.get("type") == "WordBoundary" and b.get("text")]
        if word_events:
            chunk: List[Dict[str, Any]] = []
            for ev in word_events:
                chunk.append(ev)
                txt = str(ev["text"])
                if len(chunk) >= 6 or txt.endswith((".", "!", "?", ",")):
                    s = intro_offset + float(chunk[0]["start"]) * time_scale
                    e = max(s + 0.4, intro_offset + float(chunk[-1]["end"]) * time_scale)
                    phrase = " ".join(str(x["text"]) for x in chunk).strip()
                    if phrase:
                        cues.append(SubtitleCue(start=round(s, 2), end=round(e, 2), text=phrase))
                    chunk = []
            if chunk:
                s = intro_offset + float(chunk[0]["start"]) * time_scale
                e = max(s + 0.4, intro_offset + float(chunk[-1]["end"]) * time_scale)
                phrase = " ".join(str(x["text"]) for x in chunk).strip()
                if phrase:
                    cues.append(SubtitleCue(start=round(s, 2), end=round(e, 2), text=phrase))
        else:
            sent_events = [b for b in tts_boundaries if b.get("text")]
            for ev in sent_events:
                s = intro_offset + float(ev["start"]) * time_scale
                e = max(s + 0.4, intro_offset + float(ev["end"]) * time_scale)
                cues.append(SubtitleCue(start=round(s, 2), end=round(e, 2), text=str(ev["text"]).strip()))

    elif voiceover_segments:
        for seg in voiceover_segments:
            txt = str(seg.get("text") or "").strip()
            if not txt:
                continue
            s = intro_offset + float(seg.get("start", 0.0)) * time_scale
            e = max(s + 0.4, intro_offset + float(seg.get("end", s + 1.5)) * time_scale)
            cues.append(SubtitleCue(start=round(s, 2), end=round(e, 2), text=txt))

    elif narration_script.strip() and ceiling > intro_offset + 1.0:
        words = narration_script.strip().split()
        usable = max(1.0, ceiling - intro_offset - 0.5)
        chunk_size = 6
        groups = [" ".join(words[i : i + chunk_size]) for i in range(0, len(words), chunk_size)]
        per_group = usable / max(1, len(groups))
        for idx, g_txt in enumerate(groups):
            s = round(intro_offset + idx * per_group, 2)
            e = round(min(ceiling, s + per_group), 2)
            cues.append(SubtitleCue(start=s, end=e, text=g_txt))

    if not cues:
        for win in timeline_slot_windows:
            cap = str(win.get("caption") or "").strip()
            if not cap:
                continue
            s = round(float(win["timeline_start"]), 2)
            e = round(min(ceiling, float(win["timeline_end"])), 2)
            if e - s >= 0.3:
                cues.append(SubtitleCue(start=s, end=e, text=cap))

    return _finalize_cues(cues, max_end=ceiling)


def write_srt_and_ass(
    cues: List[SubtitleCue],
    *,
    srt_dest: Path,
    ass_dest: Path,
    width: int,
    height: int,
) -> Tuple[Path, Path]:
    """Write both standard SRT download sidecar and stylized ASS subtitle file."""
    srt_lines: List[str] = []
    for idx, cue in enumerate(cues, start=1):
        srt_lines.append(
            f"{idx}\n{_format_srt_ts(cue.start)} --> {_format_srt_ts(cue.end)}\n{cue.text}\n"
        )
    srt_dest.parent.mkdir(parents=True, exist_ok=True)
    srt_dest.write_text("\n".join(srt_lines), encoding="utf-8")

    font_size = max(28, int(min(width, height) * 0.044))
    margin_v = max(48, int(height * 0.085))
    margin_lr = max(40, int(width * 0.07))

    ass_header = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        f"PlayResX: {width}\n"
        f"PlayResY: {height}\n"
        "WrapStyle: 0\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Default,DejaVu Sans,{font_size},&H00FFFFFF,&H000000FF,&H80090D1C,&H90090D1C,"
        f"1,0,0,0,100,100,0,0,3,10,0,2,{margin_lr},{margin_lr},{margin_v},1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )

    events: List[str] = []
    for cue in cues:
        clean_txt = cue.text.replace("{", "(").replace("}", ")").replace("\n", " ")
        events.append(
            f"Dialogue: 0,{_format_ass_ts(cue.start)},{_format_ass_ts(cue.end)},Default,,0,0,0,,{clean_txt}"
        )

    ass_dest.parent.mkdir(parents=True, exist_ok=True)
    ass_dest.write_text(ass_header + "\n".join(events) + "\n", encoding="utf-8")
    return srt_dest, ass_dest
