import asyncio
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

from google.genai import types as genai_types
import pytest

from app.core.config import settings
from app.models.event_video import EventProject, ProjectDetectedScene, ProjectMediaAsset
from app.schemas.agent import EventDirectorOutput
from app.services.dashboard_service import resolve_ffmpeg_binary
from app.services.tts_service import TTSSynthesisResult, tts_service
from app.services.video_service import probe_media_metadata


def _auth(client, email: str):
    r = client.post(
        "/api/v1/auth/register",
        json={"email": email, "full_name": "Reel Director", "password": "Password1234!"},
    )
    assert r.status_code == 201
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def _make_video(
    ffmpeg_bin: str,
    dest: Path,
    *,
    size: str,
    duration: float,
    source_expr: str,
    with_audio: bool = False,
) -> None:
    cmd = [ffmpeg_bin, "-y", "-f", "lavfi", "-i", f"{source_expr}=size={size}:rate=24:duration={duration}"]
    if with_audio:
        cmd.extend(["-f", "lavfi", "-i", f"sine=frequency=500:duration={duration}"])
    cmd.extend(["-c:v", "libx264", "-pix_fmt", "yuv420p"])
    if with_audio:
        cmd.extend(["-c:a", "aac"])
    cmd.append(str(dest))
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    assert proc.returncode == 0, proc.stderr


def _make_mp3(ffmpeg_bin: str, dest: Path, freq: float = 440.0, duration: float = 3.0) -> None:
    proc = subprocess.run(
        [
            ffmpeg_bin,
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"sine=frequency={freq}:duration={duration}",
            "-c:a",
            "libmp3lame",
            "-b:a",
            "128k",
            str(dest),
        ],
        capture_output=True,
        text=True,
        timeout=25,
    )
    assert proc.returncode == 0, proc.stderr


def _make_png(ffmpeg_bin: str, dest: Path) -> None:
    proc = subprocess.run(
        [
            ffmpeg_bin,
            "-y",
            "-f",
            "lavfi",
            "-i",
            "color=c=#4F46E5:size=200x200:d=1",
            "-frames:v",
            "1",
            str(dest),
        ],
        capture_output=True,
        text=True,
        timeout=20,
    )
    assert proc.returncode == 0, proc.stderr


def test_event_director_schema_valid_for_gemini():
    cfg = genai_types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=EventDirectorOutput,
    )
    assert cfg.response_schema is not None


@pytest.mark.asyncio
async def test_phase_c_director_storyboard_editing_and_all_four_audio_modes(
    client, db_session, tmp_path: Path, monkeypatch
):
    ffmpeg_bin = resolve_ffmpeg_binary()
    if not ffmpeg_bin:
        pytest.skip("FFmpeg unavailable on test host")

    headers = _auth(client, "phasec@example.com")

    # Verify bundled music tracks capability endpoint generates CC0 stems cleanly
    cap = client.get("/api/v1/event-projects/capabilities", headers=headers)
    assert cap.status_code == 200
    assert len(cap.json()["bundled_music_tracks"]) == 3

    # Create EventProject for Microsoft Hackathon
    proj_res = client.post(
        "/api/v1/event-projects",
        headers=headers,
        json={
            "event_name": "Microsoft Hackathon 2026",
            "event_description": "Teams build AI solutions in 24 hours",
            "event_date": "Dec 19, 2026",
            "event_location": "MSFT Innovation Hub",
            "organizer": "Microsoft Reactor",
            "highlights": ["Opening keynote", "Team coding", "Live demos"],
            "target_duration_seconds": 12,
            "aspect_ratio": "9:16",
            "style_preset": "energetic",
            "custom_instructions": (
                "Start with event intro, show participants working, include team discussions "
                "and project demos, end with Microsoft Hackathon branding."
            ),
            "audio_mode": "narration_only",
            "captions_enabled": True,
            "include_title_cards": True,
            "use_event_logo": True,
        },
    )
    assert proj_res.status_code == 201
    proj_id = proj_res.json()["id"]

    # Upload 5 mixed-aspect clips (1280x720, 720x1280, 800x800, with & without audio)
    clip_specs = [
        ("1_venue_intro.mp4", "1280x720", 3.5, "testsrc", False),
        ("2_coding_demo.mp4", "1280x720", 4.0, "smptebars", False),
        ("3_team_chat.mp4", "720x1280", 3.5, "testsrc", True),
        ("4_live_demo.mp4", "1280x720", 4.0, "rgbtestsrc", True),
        ("5_awards.mp4", "800x800", 3.5, "smptebars", False),
    ]
    files_payload = []
    for fname, sz, dur, expr, has_a in clip_specs:
        p = tmp_path / fname
        _make_video(ffmpeg_bin, p, size=sz, duration=dur, source_expr=expr, with_audio=has_a)
        files_payload.append(("files", (fname, p.read_bytes(), "video/mp4")))

    up_vids = client.post(
        f"/api/v1/event-projects/{proj_id}/assets",
        headers=headers,
        data={"asset_kind": "video"},
        files=files_payload,
    )
    assert up_vids.status_code == 201
    video_assets = up_vids.json()
    assert len(video_assets) == 5

    # Upload voiceover, custom music, and PNG logo
    voice_mp3 = tmp_path / "organizer_voice.mp3"
    music_mp3 = tmp_path / "custom_bg.mp3"
    logo_png = tmp_path / "msft_logo.png"
    _make_mp3(ffmpeg_bin, voice_mp3, freq=520.0, duration=7.5)
    _make_mp3(ffmpeg_bin, music_mp3, freq=260.0, duration=6.0)
    _make_png(ffmpeg_bin, logo_png)

    assert client.post(
        f"/api/v1/event-projects/{proj_id}/assets",
        headers=headers,
        data={"asset_kind": "voiceover"},
        files=[("files", ("organizer_voice.mp3", voice_mp3.read_bytes(), "audio/mpeg"))],
    ).status_code == 201
    assert client.post(
        f"/api/v1/event-projects/{proj_id}/assets",
        headers=headers,
        data={"asset_kind": "music"},
        files=[("files", ("custom_bg.mp3", music_mp3.read_bytes(), "audio/mpeg"))],
    ).status_code == 201
    assert client.post(
        f"/api/v1/event-projects/{proj_id}/assets",
        headers=headers,
        data={"asset_kind": "logo"},
        files=[("files", ("msft_logo.png", logo_png.read_bytes(), "image/png"))],
    ).status_code == 201

    # Mark assets analyzed with realistic multi-role scenes (tests Phase C directly in isolation from Gemini latency)
    roles = [
        ("event_intro_venue", "crop", "Welcome to Microsoft Hackathon"),
        ("coding_development", "fit_blur", "Builders shipping AI code"),
        ("team_discussion", "crop", "Collaborating on architecture"),
        ("project_demo", "fit_blur", "Live prototype demo on stage"),
        ("award_highlights", "crop", "Winning teams celebrated"),
    ]
    for idx, va in enumerate(video_assets):
        db_asset = db_session.get(ProjectMediaAsset, va["id"])
        assert db_asset is not None
        db_asset.analysis_status = "analyzed"
        db_asset.analysis_json = {"overall_summary": f"Summary for {va['original_filename']}"}
        act, crop_m, cap_txt = roles[idx]
        db_session.add(
            ProjectDetectedScene(
                user_id=db_asset.user_id,
                event_project_id=proj_id,
                media_asset_id=db_asset.id,
                scene_index=0,
                start_seconds=0.3,
                end_seconds=2.8,
                activity_type=act,
                visual_description=f"{act} activity detected visually",
                relevance_score=9.2 - idx * 0.2,
                has_audible_speech=False,
                recommended_crop_mode=crop_m,
                suggested_caption=cap_txt,
            )
        )
    db_session.commit()

    # 1. Generate storyboard using deterministic fallback (testing EventDirectorAgent validation)
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "")
    sb_res = client.post(
        f"/api/v1/event-projects/{proj_id}/storyboard",
        headers=headers,
        json={"allow_preview_fallback": True},
    )
    assert sb_res.status_code == 202
    for _ in range(40):
        sb_poll = client.get(f"/api/v1/event-projects/{proj_id}", headers=headers).json()
        if sb_poll["status"] in ("storyboard_ready", "failed"):
            break
        await asyncio.sleep(0.1)

    assert sb_poll["status"] == "storyboard_ready"
    tl = sb_poll["storyboard_edl"]["timeline_clips"]
    assert len(tl) == 5
    # Verify all 5 uploaded clips were included & fit_blur preserved for demos
    assert len({c["asset_id"] for c in tl}) == 5
    assert any(c["crop_mode"] == "fit_blur" for c in tl)
    # Uploaded voiceover exists, so director MUST NOT invent TTS script
    assert sb_poll["storyboard_edl"]["narration_script"] == ""

    # Test manual storyboard PATCH edit & boundary validation
    bad_edit = client.patch(
        f"/api/v1/event-projects/{proj_id}/storyboard",
        headers=headers,
        json={
            "timeline_clips": [
                {"slot_index": 0, "asset_id": video_assets[0]["id"], "start_seconds": 0.0, "end_seconds": 999.0}
            ]
        },
    )
    assert bad_edit.status_code == 400

    reordered = [dict(c, slot_index=i) for i, c in enumerate(tl)]
    reordered[0]["caption"] = "Edited Intro Caption"
    ok_edit = client.patch(
        f"/api/v1/event-projects/{proj_id}/storyboard",
        headers=headers,
        json={"timeline_clips": reordered},
    )
    assert ok_edit.status_code == 200
    assert ok_edit.json()["storyboard_edl"]["timeline_clips"][0]["caption"] == "Edited Intro Caption"

    async def _poll_render() -> dict:
        r = client.post(
            f"/api/v1/event-projects/{proj_id}/render",
            headers=headers,
            json={"auto_generate_pipeline": False},
        )
        assert r.status_code == 202, r.text
        for _ in range(180):
            p = client.get(f"/api/v1/event-projects/{proj_id}", headers=headers).json()
            if p["status"] in ("completed", "failed"):
                return p
            await asyncio.sleep(0.25)
        raise AssertionError("Render timed out")

    # Helper verifying downloaded MP4 via real ffprobe
    async def _verify_rendered_output(
        expected_w: int,
        expected_h: int,
        expect_audio: bool,
        name: str,
        min_dur: float = 6.0,
    ):
        dl = client.get(f"/api/v1/event-projects/{proj_id}/file?download=true", headers=headers)
        assert dl.status_code == 200
        assert dl.headers["content-type"].startswith("video/mp4")
        out_file = tmp_path / name
        out_file.write_bytes(dl.content)
        meta = await probe_media_metadata(out_file)
        assert meta["corrupted"] is False
        assert meta["has_video_stream"] is True
        assert meta["video_codec"] == "h264"
        assert meta["width"] == expected_w
        assert meta["height"] == expected_h
        assert meta["has_audio_stream"] is expect_audio
        if expect_audio:
            assert meta["audio_codec"] == "aac"
        assert float(meta["duration_seconds"]) >= min_dur

    # --- MODE 1: narration_only (uses uploaded voiceover, 9:16 = 1080x1920) ---
    p1 = await _poll_render()
    assert p1["status"] == "completed", p1.get("error_message")
    assert p1["output_metadata"]["narration_source"] == "uploaded_voiceover"
    assert p1["subtitle_ready"] is True
    srt = client.get(f"/api/v1/event-projects/{proj_id}/subtitles.srt", headers=headers)
    assert srt.status_code == 200
    assert "00:00:" in srt.text
    await _verify_rendered_output(1080, 1920, True, "mode1_narration_only.mp4")

    # --- MODE 2: music_only (uses bundled CC0 music, 16:9 = 1920x1080, NO TTS called!) ---
    client.patch(
        f"/api/v1/event-projects/{proj_id}",
        headers=headers,
        json={
            "audio_mode": "music_only",
            "clear_music": True,
            "music_track_key": "uplifting_tech",
            "aspect_ratio": "16:9",
            "include_original_audio": True,
        },
    )
    with patch.object(tts_service, "synthesize_to_mp3") as mock_tts:
        p2 = await _poll_render()
        mock_tts.assert_not_called()
    assert p2["status"] == "completed", p2.get("error_message")
    assert p2["output_metadata"]["music_track_used"] == "uplifting_tech"
    await _verify_rendered_output(1920, 1080, True, "mode2_music_only.mp4")

    # --- MODE 3: narration_and_music (uses Edge TTS + custom music ducking, 1:1 = 1080x1080) ---
    synth_mp3 = tmp_path / "edge_tts_synth.mp3"
    _make_mp3(ffmpeg_bin, synth_mp3, freq=660.0, duration=5.0)
    custom_music_asset = [a for a in p1["assets"] if a["asset_kind"] == "music"][0]

    # Attach narration script onto storyboard & switch to Edge TTS narration + custom music
    client.patch(
        f"/api/v1/event-projects/{proj_id}",
        headers=headers,
        json={
            "audio_mode": "narration_and_music",
            "clear_voiceover": True,
            "narration_source": "edge_tts",
            "music_asset_id": custom_music_asset["id"],
            "aspect_ratio": "1:1",
            "include_original_audio": False,
        },
    )
    client.patch(
        f"/api/v1/event-projects/{proj_id}/storyboard",
        headers=headers,
        json={
            "narration_script": "Welcome to the Microsoft Hackathon highlight reel featuring teams coding and demoing.",
            "timeline_clips": reordered,
        },
    )

    async def _fake_tts(text, voice, rate="+0%", pitch="+0Hz", target_dir=None):
        dest_dir = Path(target_dir or settings.AUDIO_EXPORT_DIR).resolve()
        dest_dir.mkdir(parents=True, exist_ok=True)
        fp = dest_dir / "fake_event_tts.mp3"
        fp.write_bytes(synth_mp3.read_bytes())
        return TTSSynthesisResult(
            file_path=fp,
            safe_filename="fake_event_tts.mp3",
            size_bytes=fp.stat().st_size,
            duration_seconds=5.0,
            voice=voice,
            language="English",
            boundaries=[
                {"type": "WordBoundary", "start": 0.0, "end": 1.2, "text": "Welcome"},
                {"type": "WordBoundary", "start": 1.2, "end": 2.6, "text": "to Microsoft Hackathon."},
            ],
        )

    with patch.object(tts_service, "synthesize_to_mp3", side_effect=_fake_tts):
        p3 = await _poll_render()
    assert p3["status"] == "completed", p3.get("error_message")
    assert p3["output_metadata"]["narration_source"] == "edge_tts"
    assert p3["output_metadata"]["music_track_used"] == "uploaded_music"
    await _verify_rendered_output(1080, 1080, True, "mode3_narration_and_music.mp4")

    # --- MODE 4: silent (MUST have zero audio streams, no title cards test too!) ---
    client.patch(
        f"/api/v1/event-projects/{proj_id}",
        headers=headers,
        json={
            "audio_mode": "silent",
            "aspect_ratio": "9:16",
            "include_title_cards": False,
            "captions_enabled": True,
        },
    )
    with patch.object(tts_service, "synthesize_to_mp3") as mock_tts_silent:
        p4 = await _poll_render()
        mock_tts_silent.assert_not_called()
    assert p4["status"] == "completed", p4.get("error_message")
    assert p4["output_metadata"]["has_audio_stream"] is False
    await _verify_rendered_output(1080, 1920, False, "mode4_silent.mp4", min_dur=3.8)

    # Verify all temporary FFmpeg render directories were cleaned up
    leftover = list(Path(tempfile.gettempdir()).glob("creatoros_event_render_*"))
    assert leftover == []
