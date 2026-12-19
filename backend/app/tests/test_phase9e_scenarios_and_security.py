import asyncio
from pathlib import Path
import subprocess
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from app.core.config import settings
from app.llm.groq_client import GroqTranscriptionResult, GroqTranscriptionSegment
from app.models.event_video import EventJob, EventProject
from app.services.dashboard_service import resolve_ffmpeg_binary
from app.services.job_runner import job_runner
from app.services.tts_service import TTSSynthesisResult, tts_service
from app.services.video_assembly_service import VideoAssemblyError
from app.services.video_service import probe_media_metadata


def _auth(client, email: str):
    r = client.post(
        "/api/v1/auth/register",
        json={"email": email, "full_name": "E2E Verifier", "password": "Password1234!"},
    )
    assert r.status_code == 201
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def _create_clip(
    ffmpeg_bin: str,
    dest: Path,
    *,
    size: str = "1280x720",
    duration: float = 3.0,
    expr: str = "testsrc",
    with_audio: bool = False,
) -> None:
    cmd = [ffmpeg_bin, "-y", "-f", "lavfi", "-i", f"{expr}=size={size}:rate=24:duration={duration}"]
    if with_audio:
        cmd.extend(["-f", "lavfi", "-i", f"sine=frequency=440:duration={duration}"])
    cmd.extend(["-c:v", "libx264", "-pix_fmt", "yuv420p"])
    if with_audio:
        cmd.extend(["-c:a", "aac"])
    cmd.append(str(dest))
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    assert proc.returncode == 0, proc.stderr


def _create_mp3(ffmpeg_bin: str, dest: Path, duration: float = 5.0, freq: float = 500.0) -> None:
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


async def _poll_until_terminal(client, headers, proj_id: int, max_polls: int = 240) -> dict:
    for _ in range(max_polls):
        res = client.get(f"/api/v1/event-projects/{proj_id}", headers=headers)
        assert res.status_code == 200
        data = res.json()
        if data["status"] in ("completed", "failed"):
            return data
        await asyncio.sleep(0.25)
    raise AssertionError(f"EventProject {proj_id} did not finish within polling limit.")


async def _probe_downloaded_mp4(client, headers, proj_id: int, dest: Path) -> dict:
    dl = client.get(f"/api/v1/event-projects/{proj_id}/file?download=true", headers=headers)
    assert dl.status_code == 200
    assert "attachment" in dl.headers["content-disposition"]
    dest.write_bytes(dl.content)
    return await probe_media_metadata(dest)


@pytest.mark.asyncio
async def test_scenario_1_to_4_full_automated_workflows(client, tmp_path: Path, monkeypatch):
    """
    Tests Scenarios 1, 2, 3, and 4 end-to-end starting from raw uploaded videos
    through scene extraction, EventDirectorAgent storyboard, and FFmpeg MP4 output:
    - Scenario 1: 5 Videos + Uploaded Voiceover (narration_only)
    - Scenario 2: 5 Silent Videos + Built-in Background Music (music_only, skips Whisper & TTS)
    - Scenario 3: 5 Videos + Custom Uploaded Music Track (music_only)
    - Scenario 4: Silent Reel (audio_mode='silent' -> ffprobe asserts 0 audio streams)
    """
    ffmpeg_bin = resolve_ffmpeg_binary()
    if not ffmpeg_bin:
        pytest.skip("FFmpeg unavailable on test host")

    headers = _auth(client, "scenarios14@example.com")

    # Prepare 5 distinct silent videos & 1 audio-enabled voiceover & 1 custom music track
    silent_files = []
    for idx, (sz, expr) in enumerate(
        [
            ("1280x720", "testsrc"),
            ("1280x720", "smptebars"),
            ("720x1280", "testsrc"),
            ("1280x720", "rgbtestsrc"),
            ("1080x1080", "smptebars"),
        ]
    ):
        vp = tmp_path / f"silent_{idx}.mp4"
        _create_clip(ffmpeg_bin, vp, size=sz, duration=2.5, expr=expr, with_audio=False)
        silent_files.append((f"clip_{idx}.mp4", vp.read_bytes(), "video/mp4"))

    voice_mp3 = tmp_path / "organizer_voice.mp3"
    music_mp3 = tmp_path / "event_music.mp3"
    _create_mp3(ffmpeg_bin, voice_mp3, duration=6.5, freq=520.0)
    _create_mp3(ffmpeg_bin, music_mp3, duration=5.5, freq=300.0)

    async def _fake_mm(*, content_parts, response_model, **_kwargs):
        scenes = [
            {
                "scene_index": 0,
                "start_seconds": 0.0,
                "end_seconds": 2.4,
                "activity_type": "project_demo",
                "visual_description": "Participants building and demoing at hackathon.",
                "event_relevance_score": 8.9,
                "has_audible_speech": False,
                "recommended_crop_mode": "fit_blur",
                "suggested_caption": "Building Live at Hackathon",
            }
        ]
        return SimpleNamespace(
            data=response_model(overall_video_summary="Hackathon activity", scenes=scenes),
            model_used="gemini-3.1-flash-lite",
            latency_ms=40,
            prompt_tokens=100,
            completion_tokens=60,
            total_tokens=160,
        )

    async def _fake_dir(*, user_prompt, response_model, **_kwargs):
        import re as _re
        ids = [int(m) for m in _re.findall(r'"asset_id":\s*(\d+)', user_prompt)]
        first_aid = ids[0] if ids else 1
        return SimpleNamespace(
            data=response_model(
                storyboard_theme="Hackathon Recap",
                title_card_text="Microsoft Hackathon 2026",
                title_card_subtitle="Hyderabad Campus",
                outro_card_text="Microsoft Hackathon",
                narration_script="Should be wiped when voiceover or music_only/silent!",
                timeline_clips=[
                    {
                        "asset_id": first_aid,
                        "start_seconds": 0.0,
                        "end_seconds": 2.2,
                        "narrative_role": "project_demo",
                        "transition": "none",
                        "crop_mode": "fit_blur",
                        "caption": "Hackathon Highlight",
                        "visual_note": "Builders live",
                        "use_clip_audio": False,
                    }
                ],
            ),
            model_used="gemini-3.1-flash-lite",
            latency_ms=40,
            prompt_tokens=80,
            completion_tokens=40,
            total_tokens=120,
        )

    # Create project cleanly and upload 5 silent clips
    p_res = client.post(
        "/api/v1/event-projects",
        headers=headers,
        json={
            "event_name": "Microsoft Hackathon 2026",
            "event_date": "2026-12-19",
            "event_location": "MSFT Campus",
            "organizer": "Microsoft Reactor",
            "target_duration_seconds": 12,
            "aspect_ratio": "9:16",
            "audio_mode": "music_only",
            "captions_enabled": True,
            "include_title_cards": True,
        },
    )
    assert p_res.status_code == 201
    proj_id = p_res.json()["id"]

    up_v = client.post(
        f"/api/v1/event-projects/{proj_id}/assets",
        headers=headers,
        data={"asset_kind": "video"},
        files=[("files", item) for item in silent_files],
    )
    assert up_v.status_code == 201 and len(up_v.json()) == 5

    # Scenario 2: 5 Videos Without Audio + Built-in Background Music (Whisper & TTS both skipped)
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "AIzaFakeScenarioTestKey1234")
    with (
        patch("app.agents.base.gemini_service.generate_structured_multimodal", side_effect=_fake_mm),
        patch("app.agents.base.gemini_service.generate_structured", side_effect=_fake_dir),
        patch("app.services.scene_extractor_service.groq_service.transcribe_audio") as mock_stt,
        patch.object(tts_service, "synthesize_to_mp3") as mock_tts,
    ):
        # Allow fallback on auto pipeline for non-live scenarios
        r2 = client.post(
            f"/api/v1/event-projects/{proj_id}/render",
            headers=headers,
            json={"allow_preview_fallback": True, "auto_generate_pipeline": True},
        )
        assert r2.status_code == 202
        out2 = await _poll_until_terminal(client, headers, proj_id)
        assert out2["status"] == "completed", out2.get("error_message")
        mock_stt.assert_not_called()
        mock_tts.assert_not_called()

    meta2 = await _probe_downloaded_mp4(client, headers, proj_id, tmp_path / "scen2_music.mp4")
    assert meta2["has_video_stream"] is True and meta2["has_audio_stream"] is True
    assert out2["output_metadata"]["narration_source"] == "none"

    # Scenario 1: Upload organizer voiceover -> switch audio_mode='narration_only' -> uses uploaded voiceover
    client.post(
        f"/api/v1/event-projects/{proj_id}/assets",
        headers=headers,
        data={"asset_kind": "voiceover"},
        files=[("files", ("voice.mp3", voice_mp3.read_bytes(), "audio/mpeg"))],
    )
    client.patch(
        f"/api/v1/event-projects/{proj_id}",
        headers=headers,
        json={"audio_mode": "narration_only"},
    )
    with patch.object(tts_service, "synthesize_to_mp3") as mock_tts_vo:
        r1 = client.post(
            f"/api/v1/event-projects/{proj_id}/render",
            headers=headers,
            json={"allow_preview_fallback": True, "auto_generate_pipeline": False},
        )
        assert r1.status_code == 202
        out1 = await _poll_until_terminal(client, headers, proj_id)
        assert out1["status"] == "completed", out1.get("error_message")
        mock_tts_vo.assert_not_called()

    meta1 = await _probe_downloaded_mp4(client, headers, proj_id, tmp_path / "scen1_voiceover.mp4")
    assert meta1["has_audio_stream"] is True and meta1["audio_codec"] == "aac"
    assert out1["output_metadata"]["narration_source"] == "uploaded_voiceover"

    # Scenario 3: Upload custom music track -> audio_mode='music_only' -> uses custom music track
    client.post(
        f"/api/v1/event-projects/{proj_id}/assets",
        headers=headers,
        data={"asset_kind": "music"},
        files=[("files", ("event_music.mp3", music_mp3.read_bytes(), "audio/mpeg"))],
    )
    client.patch(
        f"/api/v1/event-projects/{proj_id}",
        headers=headers,
        json={"audio_mode": "music_only"},
    )
    r3 = client.post(
        f"/api/v1/event-projects/{proj_id}/render",
        headers=headers,
        json={"allow_preview_fallback": True, "auto_generate_pipeline": False},
    )
    assert r3.status_code == 202
    out3 = await _poll_until_terminal(client, headers, proj_id)
    assert out3["status"] == "completed", out3.get("error_message")
    assert out3["output_metadata"]["music_track_used"] == "uploaded_music"
    meta3 = await _probe_downloaded_mp4(client, headers, proj_id, tmp_path / "scen3_custom_music.mp4")
    assert meta3["has_audio_stream"] is True

    # Scenario 4: Completely silent reel -> zero audio streams confirmed via ffprobe!
    client.patch(
        f"/api/v1/event-projects/{proj_id}",
        headers=headers,
        json={"audio_mode": "silent", "include_original_audio": False},
    )
    r4 = client.post(
        f"/api/v1/event-projects/{proj_id}/render",
        headers=headers,
        json={"allow_preview_fallback": True, "auto_generate_pipeline": False},
    )
    assert r4.status_code == 202
    out4 = await _poll_until_terminal(client, headers, proj_id)
    assert out4["status"] == "completed", out4.get("error_message")
    meta4 = await _probe_downloaded_mp4(client, headers, proj_id, tmp_path / "scen4_silent.mp4")
    assert meta4["has_video_stream"] is True
    assert meta4["has_audio_stream"] is False
    assert meta4["audio_codec"] == ""


@pytest.mark.asyncio
async def test_scenario_5_live_custom_hackathon_instruction_end_to_end(client, tmp_path: Path):
    """
    Scenario 5 — Live unmocked end-to-end test using real Google Gemini multimodal understanding,
    real EventDirectorAgent planning, real Edge TTS synthesis, and real FFmpeg rendering across 5 videos.
    """
    if not settings.GEMINI_API_KEY.strip():
        pytest.skip("GEMINI_API_KEY is not configured")
    ffmpeg_bin = resolve_ffmpeg_binary()
    if not ffmpeg_bin:
        pytest.skip("FFmpeg unavailable on test host")

    headers = _auth(client, "live_hack_reel@example.com")
    create_res = client.post(
        "/api/v1/event-projects",
        headers=headers,
        json={
            "event_name": "Microsoft Hackathon",
            "event_description": "Live developer hackathon with coding, teamwork, and demos",
            "event_date": "Dec 19, 2026",
            "event_location": "Microsoft Campus",
            "organizer": "Microsoft Developer Community",
            "highlights": ["Event intro", "Participants working", "Team discussions", "Project demonstrations"],
            "target_duration_seconds": 20,
            "aspect_ratio": "9:16",
            "style_preset": "energetic",
            "audio_mode": "narration_and_music",
            "captions_enabled": True,
            "include_title_cards": True,
            "custom_instructions": (
                "Create a 20-second Microsoft Hackathon highlight reel. Start with the event introduction, "
                "show participants working, include team discussions and project demonstrations, and end with the Microsoft Hackathon title."
            ),
        },
    )
    assert create_res.status_code == 201
    proj_id = create_res.json()["id"]

    files_payload = []
    for idx, (fname, sz, expr) in enumerate(
        [
            ("1_event_intro.mp4", "1280x720", "testsrc"),
            ("2_teams_working.mp4", "1280x720", "smptebars"),
            ("3_team_discussion.mp4", "720x1280", "testsrc"),
            ("4_project_demo.mp4", "1280x720", "rgbtestsrc"),
            ("5_event_highlights.mp4", "1080x1080", "smptebars"),
        ]
    ):
        fp = tmp_path / fname
        _create_clip(ffmpeg_bin, fp, size=sz, duration=3.0, expr=expr, with_audio=False)
        files_payload.append(("files", (fname, fp.read_bytes(), "video/mp4")))

    up = client.post(
        f"/api/v1/event-projects/{proj_id}/assets",
        headers=headers,
        data={"asset_kind": "video"},
        files=files_payload,
    )
    assert up.status_code == 201 and len(up.json()) == 5

    # Launch full unmocked auto pipeline (Analyze -> EventDirector -> Edge TTS -> Music Ducking -> Captions -> FFmpeg Render)
    render = client.post(
        f"/api/v1/event-projects/{proj_id}/render",
        headers=headers,
        json={"allow_preview_fallback": False, "auto_generate_pipeline": True},
    )
    assert render.status_code == 202

    done = await _poll_until_terminal(client, headers, proj_id, max_polls=320)
    assert done["status"] == "completed", f"Live Scenario 5 failed: {done.get('error_message')}"
    assert done["output_ready"] is True
    assert done["subtitle_ready"] is True
    assert done["output_metadata"]["narration_source"] == "edge_tts"
    assert done["output_metadata"]["music_track_used"] != ""
    assert len(done["storyboard_edl"]["timeline_clips"]) >= 4

    out_mp4 = tmp_path / "live_microsoft_hackathon_reel.mp4"
    meta = await _probe_downloaded_mp4(client, headers, proj_id, out_mp4)
    assert meta["corrupted"] is False
    assert meta["width"] == 1080 and meta["height"] == 1920
    assert meta["video_codec"] == "h264" and meta["audio_codec"] == "aac"
    assert 15.0 <= float(meta["duration_seconds"]) <= 25.0


@pytest.mark.asyncio
async def test_scenario_6_failures_restart_recovery_and_isolation(client, db_session, tmp_path: Path, monkeypatch):
    """
    Scenario 6 — Invalid inputs, missing API keys, FFmpeg failure preservation,
    restart recovery, and cross-user authorization isolation.
    """
    ffmpeg_bin = resolve_ffmpeg_binary()
    if not ffmpeg_bin:
        pytest.skip("FFmpeg unavailable on test host")

    h1 = _auth(client, "sec1@example.com")
    h2 = _auth(client, "sec2@example.com")

    proj_res = client.post(
        "/api/v1/event-projects",
        headers=h1,
        json={"event_name": "Failure Recovery Hack", "target_duration_seconds": 15},
    )
    proj_id = proj_res.json()["id"]

    # 1. Missing media rejected 400 on analyze & render
    assert client.post(f"/api/v1/event-projects/{proj_id}/analyze", headers=h1).status_code == 400
    assert client.post(f"/api/v1/event-projects/{proj_id}/render", headers=h1).status_code == 400

    # 2. Invalid file & corrupt MP4 rejected 400
    assert (
        client.post(
            f"/api/v1/event-projects/{proj_id}/assets",
            headers=h1,
            data={"asset_kind": "video"},
            files=[("files", ("notes.txt", b"hello", "text/plain"))],
        ).status_code
        == 400
    )
    assert (
        client.post(
            f"/api/v1/event-projects/{proj_id}/assets",
            headers=h1,
            data={"asset_kind": "video"},
            files=[("files", ("bad.mp4", b"garbage-bytes", "video/mp4"))],
        ).status_code
        == 400
    )

    # 3. Upload valid video, then test missing Gemini key -> fails cleanly preserving video
    clip = tmp_path / "valid.mp4"
    _create_clip(ffmpeg_bin, clip, duration=3.0)
    assert (
        client.post(
            f"/api/v1/event-projects/{proj_id}/assets",
            headers=h1,
            data={"asset_kind": "video"},
            files=[("files", ("valid.mp4", clip.read_bytes(), "video/mp4"))],
        ).status_code
        == 201
    )

    monkeypatch.setattr(settings, "GEMINI_API_KEY", "")
    an_miss = client.post(
        f"/api/v1/event-projects/{proj_id}/analyze",
        headers=h1,
        json={"allow_preview_fallback": False},
    )
    assert an_miss.status_code == 202
    failed_proj = await _poll_until_terminal(client, h1, proj_id)
    assert failed_proj["status"] == "failed"
    assert "GEMINI_API_KEY" in failed_proj["error_message"]
    assert len(failed_proj["assets"]) == 1  # valid asset preserved!

    # 4. Run fallback storyboard, then simulate FFmpeg failure -> preserves storyboard, then retry succeeds!
    sb = client.post(
        f"/api/v1/event-projects/{proj_id}/storyboard",
        headers=h1,
        json={"allow_preview_fallback": True},
    )
    assert sb.status_code == 202
    st = None
    for _ in range(120):
        st = client.get(f"/api/v1/event-projects/{proj_id}", headers=h1).json()
        if st["status"] in ("storyboard_ready", "failed"):
            break
        await asyncio.sleep(0.25)
    assert st is not None
    assert st["status"] == "storyboard_ready", st.get("error_message")

    with patch(
        "app.services.event_pipeline_service.render_event_reel",
        side_effect=VideoAssemblyError("Simulated disk full FFmpeg error", status_code=422),
    ):
        fail_r = client.post(
            f"/api/v1/event-projects/{proj_id}/render",
            headers=h1,
            json={"allow_preview_fallback": True, "auto_generate_pipeline": False},
        )
        assert fail_r.status_code == 202
        fail_done = await _poll_until_terminal(client, h1, proj_id)
        assert fail_done["status"] == "failed"
        assert "Simulated disk full FFmpeg error" in fail_done["error_message"]
        # Uploaded clips & storyboard preserved!
        assert len(fail_done["assets"]) == 1
        assert len(fail_done["storyboard_edl"]["timeline_clips"]) >= 1

    # Retry succeeds on clean state!
    retry_r = client.post(
        f"/api/v1/event-projects/{proj_id}/render",
        headers=h1,
        json={"allow_preview_fallback": True, "auto_generate_pipeline": False},
    )
    assert retry_r.status_code == 202
    retry_done = await _poll_until_terminal(client, h1, proj_id)
    assert retry_done["status"] == "completed"

    # 5. Cross-user authorization check across all routes
    assert client.get(f"/api/v1/event-projects/{proj_id}", headers=h2).status_code == 404
    assert client.get(f"/api/v1/event-projects/{proj_id}/file", headers=h2).status_code == 404
    assert client.get(f"/api/v1/event-projects/{proj_id}/subtitles.srt", headers=h2).status_code == 404
    assert client.post(f"/api/v1/event-projects/{proj_id}/render", headers=h2).status_code == 404
    assert client.delete(f"/api/v1/event-projects/{proj_id}", headers=h2).status_code == 404
