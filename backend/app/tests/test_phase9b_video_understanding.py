import asyncio
from pathlib import Path
import subprocess
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import pytest

from app.core.config import settings
from app.llm.gemini_client import GeminiService
from app.llm.groq_client import (
    GroqServiceError,
    GroqTranscriptionResult,
    GroqTranscriptionSegment,
)
from app.services.dashboard_service import resolve_ffmpeg_binary
from app.services.scene_extractor_service import extract_video_scenes_and_transcript


def _auth(client, email: str):
    r = client.post(
        "/api/v1/auth/register",
        json={"email": email, "full_name": "Hackathon Organizer", "password": "Password1234!"},
    )
    assert r.status_code == 201
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def _create_cut_video(
    ffmpeg_bin: str,
    dest: Path,
    *,
    size: str = "1280x720",
    with_audio: bool = False,
    silent_audio: bool = False,
    include_black_intro: bool = False,
) -> None:
    inputs = []
    filter_inputs = []
    idx = 0
    if include_black_intro:
        inputs.extend(["-f", "lavfi", "-i", f"color=c=black:s={size}:rate=24:d=0.6"])
        filter_inputs.append(f"[{idx}:v]")
        idx += 1

    inputs.extend(["-f", "lavfi", "-i", f"testsrc=size={size}:rate=24:d=1.6"])
    filter_inputs.append(f"[{idx}:v]")
    idx += 1

    inputs.extend(["-f", "lavfi", "-i", f"smptebars=size={size}:rate=24:d=1.6"])
    filter_inputs.append(f"[{idx}:v]")
    idx += 1

    total_dur = (0.6 if include_black_intro else 0.0) + 3.2
    v_concat = "".join(filter_inputs) + f"concat=n={len(filter_inputs)}:v=1:a=0[vout]"

    cmd = [ffmpeg_bin, "-y", *inputs]
    if with_audio:
        src = f"anullsrc=r=16000:cl=mono:d={total_dur:.2f}" if silent_audio else f"sine=frequency=440:duration={total_dur:.2f}"
        cmd.extend(["-f", "lavfi", "-i", src])
        a_idx = idx
        cmd.extend(["-filter_complex", v_concat, "-map", "[vout]", "-map", f"{a_idx}:a", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(dest)])
    else:
        cmd.extend(["-filter_complex", v_concat, "-map", "[vout]", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(dest)])

    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=40)
    assert proc.returncode == 0, proc.stderr


@pytest.mark.asyncio
async def test_phase_b_five_video_scene_extraction_and_multimodal_pipeline(client, tmp_path: Path, monkeypatch):
    ffmpeg_bin = resolve_ffmpeg_binary()
    if not ffmpeg_bin:
        pytest.skip("FFmpeg binary unavailable on host")

    headers = _auth(client, "phaseb_org@example.com")
    proj_res = client.post(
        "/api/v1/event-projects",
        headers=headers,
        json={
            "event_name": "Microsoft Hackathon 2026",
            "event_description": "University & developer AI buildathon",
            "event_date": "2026-12-19",
            "event_location": "MSFT Campus",
            "organizer": "Microsoft Reactor",
            "highlights": ["Coding sprint", "Team discussions", "Live project demos"],
            "target_duration_seconds": 60,
            "aspect_ratio": "9:16",
            "custom_instructions": "Focus on coding demos and team collaboration.",
        },
    )
    assert proj_res.status_code == 201
    proj_id = proj_res.json()["id"]

    # Create 5 realistic test clips matching the 5 acceptance cases
    specs = [
        ("1_silent_coding_demo.mp4", "1280x720", False, False, False),   # 1. Silent coding demo
        ("2_team_discussion.mp4", "720x1280", True, False, False),       # 2. Team discussion (audio speech)
        ("3_noisy_hackathon.mp4", "1280x720", True, False, False),       # 3. Noisy room (empty speech)
        ("4_project_presentation.mp4", "1280x720", True, False, True),   # 4. Presentation w/ black intro + cuts
        ("5_general_event_broll.mp4", "1080x1080", True, False, False),  # 5. General footage + Groq failure tolerance
    ]

    files_payload = []
    for fname, sz, has_a, sil_a, blk in specs:
        p = tmp_path / fname
        _create_cut_video(
            ffmpeg_bin,
            p,
            size=sz,
            with_audio=has_a,
            silent_audio=sil_a,
            include_black_intro=blk,
        )
        files_payload.append(("files", (fname, p.read_bytes(), "video/mp4")))

    up = client.post(
        f"/api/v1/event-projects/{proj_id}/assets",
        headers=headers,
        data={"asset_kind": "video"},
        files=files_payload,
    )
    assert up.status_code == 201
    assets = up.json()
    assert len(assets) == 5

    # Ensure visual scene extractor skips Whisper on silent clip #1 & handles noise/failures gracefully
    monkeypatch.setattr(settings, "GROQ_API_KEY", "gsk_test_fake")
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "AIzaFakeGeminiTestKey123456")

    whisper_calls = {"count": 0}

    async def fake_transcribe(_path: Path, language=None):
        whisper_calls["count"] += 1
        idx = whisper_calls["count"]
        if idx == 1:
            return GroqTranscriptionResult(
                text="Our team is architecting the vector retrieval pipeline now.",
                language="en",
                segments=[GroqTranscriptionSegment(start=0.0, end=2.8, text="Our team is architecting the vector retrieval pipeline now.")],
                model_used="whisper-large-v3-turbo",
                latency_ms=40,
            )
        if idx == 2:
            # Noisy room with no words
            return GroqTranscriptionResult(text="", language="en", segments=[], model_used="whisper-large-v3-turbo", latency_ms=25)
        if idx == 3:
            return GroqTranscriptionResult(
                text="Watch how our live React dashboard runs on local telemetry.",
                language="en",
                segments=[GroqTranscriptionSegment(start=0.6, end=3.5, text="Watch how our live React dashboard runs on local telemetry.")],
                model_used="whisper-large-v3-turbo",
                latency_ms=35,
            )
        raise GroqServiceError("Simulated Whisper upstream timeout")

    multimodal_call_frames = []

    async def fake_gemini_multimodal(*, system_prompt, content_parts, response_model, **_kwargs):
        # Verify real JPEG Paths were passed into Gemini multimodal method!
        paths = [p for p in content_parts if isinstance(p, Path)]
        assert len(paths) >= 1
        assert all(p.exists() and p.stat().st_size > 800 for p in paths)
        multimodal_call_frames.append(len(paths))

        prompt_txt = " ".join(p for p in content_parts if isinstance(p, str))
        if "1_silent_coding_demo" in prompt_txt:
            act, desc = "coding_development", "Silent close-up of IDE coding workspace on laptop screen."
        elif "2_team_discussion" in prompt_txt:
            act, desc = "team_discussion", "Group of hackathon engineers sketching architecture around whiteboard."
        elif "3_noisy_hackathon" in prompt_txt:
            act, desc = "participants_working", "Developers focused at tables despite busy hackathon crowd."
        elif "4_project_presentation" in prompt_txt:
            act, desc = "project_demo", "Presenter demonstrating dashboard UI on wide presentation screen."
        else:
            act, desc = "crowd_atmosphere", "Wide shot of hackathon hall activity and attendees."

        scenes = [
            {
                "scene_index": 0,
                "start_seconds": 0.0,
                "end_seconds": 1.6,
                "activity_type": act,
                "visual_description": desc,
                "event_relevance_score": 8.7,
                "has_audible_speech": False,
                "recommended_crop_mode": "crop",
                "suggested_caption": f"Microsoft Hackathon: {act.replace('_', ' ')}",
            },
            {
                "scene_index": 1,
                "start_seconds": 1.6,
                "end_seconds": 999.0,  # Intentionally out of range -> MUST be clamped!
                "activity_type": act,
                "visual_description": desc + " (part 2)",
                "event_relevance_score": 9.1,
                "has_audible_speech": False,
                "recommended_crop_mode": "crop",
                "suggested_caption": "Building live at the hackathon",
            },
        ]
        data = response_model(overall_video_summary=desc, scenes=scenes)
        return SimpleNamespace(
            data=data,
            model_used="gemini-3.1-flash-lite",
            latency_ms=120,
            prompt_tokens=300,
            completion_tokens=150,
            total_tokens=450,
        )

    with (
        patch("app.services.scene_extractor_service.groq_service.transcribe_audio", side_effect=fake_transcribe),
        patch("app.agents.base.gemini_service.generate_structured_multimodal", side_effect=fake_gemini_multimodal),
    ):
        an_res = client.post(
            f"/api/v1/event-projects/{proj_id}/analyze",
            headers=headers,
            json={"force_reanalyze": True, "allow_preview_fallback": False},
        )
        assert an_res.status_code == 202, an_res.text

        final_proj = None
        for _ in range(100):
            poll = client.get(f"/api/v1/event-projects/{proj_id}", headers=headers)
            assert poll.status_code == 200
            final_proj = poll.json()
            if final_proj["status"] in ("analyzed", "failed"):
                break
            await asyncio.sleep(0.25)

    assert final_proj is not None
    assert final_proj["status"] == "analyzed", f"Analysis failed: {final_proj.get('error_message')}"
    assert final_proj["progress_percent"] == 100
    assert whisper_calls["count"] == 4  # Silent clip #1 skipped Groq Whisper cleanly!
    assert len(multimodal_call_frames) == 5

    analyzed_videos = [a for a in final_proj["assets"] if a["asset_kind"] == "video"]
    assert all(a["analysis_status"] == "analyzed" for a in analyzed_videos)

    # Check silent coding demo (#1) has scenes & auto-flipped crop_mode to fit_blur for 9:16 landscape coding!
    coding_asset = analyzed_videos[0]
    assert len(coding_asset["scenes"]) >= 1
    assert coding_asset["scenes"][0]["activity_type"] == "coding_development"
    assert coding_asset["scenes"][0]["recommended_crop_mode"] == "fit_blur"
    assert all(s["end_seconds"] <= coding_asset["duration_seconds"] + 0.05 for s in coding_asset["scenes"])

    # Check noisy & Groq-failed clips still succeeded visually!
    general_asset = analyzed_videos[4]
    assert general_asset["analysis_status"] == "analyzed"
    assert len(general_asset["scenes"]) >= 1

    # Re-running analyze WITHOUT force_reanalyze reuses cached analysis (0 new Gemini calls)
    multimodal_call_frames.clear()
    with patch("app.agents.base.gemini_service.generate_structured_multimodal", side_effect=fake_gemini_multimodal):
        re_res = client.post(
            f"/api/v1/event-projects/{proj_id}/analyze",
            headers=headers,
            json={"force_reanalyze": False},
        )
        assert re_res.status_code == 202
        for _ in range(40):
            poll2 = client.get(f"/api/v1/event-projects/{proj_id}", headers=headers).json()
            if poll2["status"] in ("analyzed", "failed"):
                break
            await asyncio.sleep(0.15)
        assert poll2["status"] == "analyzed"
        assert multimodal_call_frames == []


@pytest.mark.asyncio
async def test_phase_b_black_frame_skip_and_silent_audio_skip(tmp_path: Path, monkeypatch):
    ffmpeg_bin = resolve_ffmpeg_binary()
    if not ffmpeg_bin:
        pytest.skip("FFmpeg binary unavailable on host")

    vid = tmp_path / "black_intro_and_silent_track.mp4"
    _create_cut_video(
        ffmpeg_bin,
        vid,
        size="640x360",
        with_audio=True,
        silent_audio=True,
        include_black_intro=True,
    )

    monkeypatch.setattr(settings, "GROQ_API_KEY", "gsk_fake_key")
    with patch("app.services.scene_extractor_service.groq_service.transcribe_audio", new=AsyncMock()) as mock_stt:
        res = await extract_video_scenes_and_transcript(
            video_path=vid,
            project_id=99,
            asset_id=1,
            duration_seconds=3.8,
            has_audio_stream=True,
        )
        assert res.transcription_status == "skipped_silent_audio"
        mock_stt.assert_not_called()
        assert len(res.black_intervals) >= 1
        # Candidate scenes must start after black intro (~0.6s)!
        assert res.candidate_scenes[0].start_seconds >= 0.5
        assert all(Path(kf).exists() for sc in res.candidate_scenes for kf in sc.keyframe_paths)


@pytest.mark.asyncio
async def test_phase_b_live_gemini_multimodal_integration(client, tmp_path: Path):
    """Real unmocked multimodal test against Google Gemini using FFmpeg-extracted video keyframes."""
    if not settings.GEMINI_API_KEY.strip():
        pytest.skip("GEMINI_API_KEY not configured")
    ffmpeg_bin = resolve_ffmpeg_binary()
    if not ffmpeg_bin:
        pytest.skip("FFmpeg binary unavailable on host")

    headers = _auth(client, "live_multimodal@example.com")
    proj_res = client.post(
        "/api/v1/event-projects",
        headers=headers,
        json={
            "event_name": "Live Multimodal Hackathon Test",
            "event_description": "Testing Gemini visual frame comprehension",
            "target_duration_seconds": 30,
            "aspect_ratio": "16:9",
        },
    )
    assert proj_res.status_code == 201
    proj_id = proj_res.json()["id"]

    clip = tmp_path / "live_visual.mp4"
    _create_cut_video(ffmpeg_bin, clip, size="640x360", with_audio=False, include_black_intro=False)

    up = client.post(
        f"/api/v1/event-projects/{proj_id}/assets",
        headers=headers,
        data={"asset_kind": "video"},
        files=[("files", ("live_visual.mp4", clip.read_bytes(), "video/mp4"))],
    )
    assert up.status_code == 201

    an = client.post(
        f"/api/v1/event-projects/{proj_id}/analyze",
        headers=headers,
        json={"force_reanalyze": True, "allow_preview_fallback": False},
    )
    assert an.status_code == 202

    final_proj = None
    for _ in range(120):
        poll = client.get(f"/api/v1/event-projects/{proj_id}", headers=headers).json()
        if poll["status"] in ("analyzed", "failed"):
            final_proj = poll
            break
        await asyncio.sleep(0.5)

    assert final_proj is not None
    assert final_proj["status"] == "analyzed", f"Live Gemini analysis failed: {final_proj.get('error_message')}"
    asset = final_proj["assets"][0]
    assert asset["analysis_status"] == "analyzed"
    assert len(asset["scenes"]) >= 1
    assert len(asset["scenes"][0]["visual_description"]) > 8
    assert asset["scenes"][0]["start_seconds"] >= 0.0
    assert asset["scenes"][0]["end_seconds"] <= asset["duration_seconds"] + 0.1
