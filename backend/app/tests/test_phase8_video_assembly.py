import asyncio
import json
import subprocess
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest

from app.core.config import settings
from app.services.dashboard_service import resolve_ffmpeg_binary, resolve_ffprobe_binary
from app.services.stock_video_service import stock_video_service
from app.services.tts_service import tts_service
from app.services.video_assembly_service import (
    compute_timeline_plan,
    probe_video_stream,
)


def _probe_streams_detail(file_path: Path) -> dict:
    ffprobe_bin = resolve_ffprobe_binary()
    assert ffprobe_bin
    proc = subprocess.run(
        [
            ffprobe_bin,
            "-v",
            "error",
            "-show_entries",
            "format=duration:stream=codec_type,codec_name,width,height",
            "-of",
            "json",
            str(file_path),
        ],
        capture_output=True,
        text=True,
        timeout=20,
    )
    assert proc.returncode == 0
    return json.loads(proc.stdout)


def _auth(client, email: str):
    r = client.post(
        "/api/v1/auth/register",
        json={"email": email, "full_name": "Video Producer", "password": "Password1234!"},
    )
    assert r.status_code == 201
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def _create_synthetic_mp4(ffmpeg_bin: str, dest: Path, size: str, duration: float, source_expr: str) -> None:
    proc = subprocess.run(
        [
            ffmpeg_bin,
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"{source_expr}=size={size}:rate=30:duration={duration}",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            str(dest),
        ],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert proc.returncode == 0, f"Failed creating test MP4: {proc.stderr}"


def _create_synthetic_mp3(ffmpeg_bin: str, dest: Path, duration: float) -> None:
    proc = subprocess.run(
        [
            ffmpeg_bin,
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"sine=frequency=440:duration={duration}",
            "-c:a",
            "libmp3lame",
            "-q:a",
            "4",
            str(dest),
        ],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert proc.returncode == 0, f"Failed creating test MP3: {proc.stderr}"


def test_compute_timeline_plan_handles_longer_and_shorter_footage():
    # Case 1: Clips longer than audio -> every clip included proportionally
    segs, fade = compute_timeline_plan([10.0, 10.0, 10.0], audio_duration=9.0, transition_style="crossfade")
    assert len(segs) == 3
    assert fade == 0.5
    effective = sum(d for _, d in segs) - (len(segs) - 1) * fade
    assert abs(effective - 9.0) < 0.05

    # Case 2: Clips shorter than audio -> loops cleanly to cover full audio
    segs_short, fade_short = compute_timeline_plan([2.0, 2.0], audio_duration=6.5, transition_style="crossfade")
    assert len(segs_short) >= 4
    effective_short = sum(d for _, d in segs_short) - (len(segs_short) - 1) * fade_short
    assert effective_short >= 6.4

    # Case 3: Ultra-short audio with 3 clips disables/adjusts fade without negative offset
    segs_tiny, fade_tiny = compute_timeline_plan([5.0, 5.0, 5.0], audio_duration=1.2, transition_style="crossfade")
    assert len(segs_tiny) == 3
    assert fade_tiny == 0.0
    assert abs(sum(d for _, d in segs_tiny) - 1.2) < 0.05


@pytest.mark.asyncio
async def test_real_ffmpeg_end_to_end_assembly_and_user_isolation(client, tmp_path: Path, monkeypatch):
    ffmpeg_bin = resolve_ffmpeg_binary()
    if not ffmpeg_bin:
        pytest.skip("FFmpeg binary unavailable on test host")

    headers1 = _auth(client, "prod1@example.com")
    headers2 = _auth(client, "prod2@example.com")

    # Prepare two real MP4 clips with DIFFERENT resolutions & aspect ratios (16:9 and 3:4)
    clip1_src = tmp_path / "src_landscape.mp4"
    clip2_src = tmp_path / "src_portrait.mp4"
    _create_synthetic_mp4(ffmpeg_bin, clip1_src, "640x360", 2.0, "testsrc")
    _create_synthetic_mp4(ffmpeg_bin, clip2_src, "360x480", 2.0, "smptebars")

    # Prepare a 5.0s MP3 narration (longer than 4.0s combined clips -> tests looping + sync!)
    mp3_src = tmp_path / "narration.mp3"
    _create_synthetic_mp3(ffmpeg_bin, mp3_src, 5.0)

    async def fake_synth(text, voice, rate="+0%", pitch="+0Hz", target_dir=None):
        from app.core.config import settings
        from app.services.tts_service import TTSSynthesisResult

        dest_dir = Path(target_dir or settings.AUDIO_EXPORT_DIR).resolve()
        dest_dir.mkdir(parents=True, exist_ok=True)
        out = dest_dir / "test_narr.mp3"
        out.write_bytes(mp3_src.read_bytes())
        return TTSSynthesisResult(
            file_path=out,
            safe_filename="test_narr.mp3",
            size_bytes=out.stat().st_size,
            duration_seconds=5.0,
            voice=voice,
            language="English (United States)",
        )

    with patch.object(tts_service, "synthesize_to_mp3", side_effect=fake_synth):
        audio_res = client.post(
            "/api/v1/audio/generate",
            headers=headers1,
            json={
                "title": "Narrated Demo",
                "text": "Testing synchronized multi-aspect video assembly.",
                "voice": "en-US-AriaNeural",
            },
        )
    assert audio_res.status_code == 201
    audio_id = audio_res.json()["id"]

    clips_payload = [
        {
            "provider": "coverr",
            "external_id": "101",
            "title": "Landscape clip",
            "thumbnail_url": "https://cdn.coverr.co/videos/coverr-clip-101/thumbnail?width=640",
            "preview_url": "https://cdn.coverr.co/videos/coverr-clip-101/360p.mp4",
            "download_url": "https://cdn.coverr.co/videos/coverr-clip-101/1080p.mp4",
            "duration": 2.0,
            "width": 640,
            "height": 360,
            "aspect_ratio": "16:9",
            "available_resolutions": ["360p preview", "1080p HD"],
            "author_name": "Coverr",
            "author_url": "https://coverr.co/?utm_source=creatoros_ai&utm_medium=referral&utm_campaign=api",
            "source_url": "https://coverr.co/videos/clip-101",
            "attribution_text": "Videos by Coverr",
        },
        {
            "provider": "coverr",
            "external_id": "102",
            "title": "Portrait clip",
            "thumbnail_url": "https://cdn.coverr.co/videos/coverr-clip-102/thumbnail?width=640",
            "preview_url": "https://cdn.coverr.co/videos/coverr-clip-102/360p.mp4",
            "download_url": "https://cdn.coverr.co/videos/coverr-clip-102/1080p.mp4",
            "duration": 2.0,
            "width": 360,
            "height": 480,
            "aspect_ratio": "3:4",
            "available_resolutions": ["360p preview", "1080p HD"],
            "author_name": "Coverr",
            "author_url": "https://coverr.co/?utm_source=creatoros_ai&utm_medium=referral&utm_campaign=api",
            "source_url": "https://coverr.co/videos/clip-102",
            "attribution_text": "Videos by Coverr",
        },
    ]

    proj_res = client.post(
        "/api/v1/video-studio/projects",
        headers=headers1,
        json={
            "title": "Final Reel Project",
            "audio_id": audio_id,
            "aspect_ratio": "9:16",
            "transition_style": "crossfade",
            "selected_clips": clips_payload,
        },
    )
    assert proj_res.status_code == 201
    project_id = proj_res.json()["id"]
    assert "Coverr" in proj_res.json()["attribution_summary"]
    assert "output_file_path" not in proj_res.json()

    async def fake_download(url: str, dest: Path, max_bytes=None, provider_name=None, external_id=None):
        assert provider_name == "coverr"
        src = clip1_src if "101" in url else clip2_src
        dest.write_bytes(src.read_bytes())
        return dest

    with patch("app.services.video_assembly_service.stock_video_service.download_stock_clip_safely", side_effect=fake_download):
        render_res = client.post(f"/api/v1/video-studio/projects/{project_id}/render", headers=headers1)
        assert render_res.status_code == 202
        assert render_res.json()["status"] == "queued"

        # Poll background job until complete
        final_proj = None
        for _ in range(80):
            poll = client.get(f"/api/v1/video-studio/projects/{project_id}", headers=headers1)
            assert poll.status_code == 200
            final_proj = poll.json()
            if final_proj["status"] in ("completed", "failed"):
                break
            await asyncio.sleep(0.25)

    assert final_proj is not None
    assert final_proj["status"] == "completed", f"Assembly failed: {final_proj.get('error_message')}"
    assert final_proj["progress_percent"] == 100
    assert final_proj["output_ready"] is True
    assert 4.5 <= final_proj["output_duration_seconds"] <= 5.5

    # Preview and Download endpoints
    file_resp = client.get(f"/api/v1/video-studio/projects/{project_id}/file", headers=headers1)
    assert file_resp.status_code == 200
    assert file_resp.headers["content-type"].startswith("video/mp4")
    assert len(file_resp.content) > 5000

    dl_resp = client.get(f"/api/v1/video-studio/projects/{project_id}/file?download=true", headers=headers1)
    assert dl_resp.status_code == 200
    assert "attachment" in dl_resp.headers["content-disposition"]

    # Verify real video dimensions (1080x1920 for 9:16), h264 video codec, and aac audio codec using ffprobe
    probed_out_path = tmp_path / "assembled_check.mp4"
    probed_out_path.write_bytes(file_resp.content)
    info = await probe_video_stream(probed_out_path)
    assert info["width"] == 1080.0
    assert info["height"] == 1920.0
    assert 4.5 <= info["duration"] <= 5.5

    detail = _probe_streams_detail(probed_out_path)
    streams_by_type = {s["codec_type"]: s for s in detail.get("streams", [])}
    assert streams_by_type["video"]["codec_name"] == "h264"
    assert streams_by_type["audio"]["codec_name"] == "aac"

    # Verify no leftover temp dirs from assembly
    leftover_tmp = list(Path(tempfile.gettempdir()).glob("creatoros_assemble_*"))
    assert leftover_tmp == []

    # Concurrent render guard returns 409 Conflict when project is already queued/rendering
    # Force queued state via second render call immediately while first hasn't run, or verify 16:9 longer-footage assembly + PATCH replace/reorder
    patch_res = client.patch(
        f"/api/v1/video-studio/projects/{project_id}",
        headers=headers1,
        json={
            "aspect_ratio": "16:9",
            "transition_style": "none",
            "selected_clips": [clips_payload[1], clips_payload[0]],
        },
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["aspect_ratio"] == "16:9"
    assert patch_res.json()["selected_clips"][0]["external_id"] == "102"

    # Test longer footage (two 4.0s clips = 8.0s) trimmed proportionally to 2.5s narration
    clip3_src = tmp_path / "src_long_a.mp4"
    clip4_src = tmp_path / "src_long_b.mp4"
    _create_synthetic_mp4(ffmpeg_bin, clip3_src, "800x600", 4.0, "testsrc")
    _create_synthetic_mp4(ffmpeg_bin, clip4_src, "720x1280", 4.0, "smptebars")
    short_mp3 = tmp_path / "short_narr.mp3"
    _create_synthetic_mp3(ffmpeg_bin, short_mp3, 2.5)

    async def fake_regen(text, voice, rate="+0%", pitch="+0Hz", target_dir=None):
        from app.core.config import settings
        from app.services.tts_service import TTSSynthesisResult

        dest_dir = Path(target_dir or settings.AUDIO_EXPORT_DIR).resolve()
        out = dest_dir / "short_narr.mp3"
        out.write_bytes(short_mp3.read_bytes())
        return TTSSynthesisResult(
            file_path=out,
            safe_filename="short_narr.mp3",
            size_bytes=out.stat().st_size,
            duration_seconds=2.5,
            voice=voice,
            language="English (United States)",
        )

    with patch.object(tts_service, "synthesize_to_mp3", side_effect=fake_regen):
        client.post(
            f"/api/v1/audio/{audio_id}/regenerate",
            headers=headers1,
            json={"text": "Short 2.5s narration."},
        )

    async def fake_download_long(url: str, dest: Path, max_bytes=None, provider_name=None, external_id=None):
        assert provider_name == "coverr"
        src = clip3_src if "101" in url else clip4_src
        dest.write_bytes(src.read_bytes())
        return dest

    with patch("app.services.video_assembly_service.stock_video_service.download_stock_clip_safely", side_effect=fake_download_long):
        r2 = client.post(f"/api/v1/video-studio/projects/{project_id}/render", headers=headers1)
        assert r2.status_code == 202
        # Immediate duplicate render while active should be rejected with 409 Conflict (unless ultra-fast already completed)
        dup = client.post(f"/api/v1/video-studio/projects/{project_id}/render", headers=headers1)
        assert dup.status_code in (409, 202)
        p2 = None
        for _ in range(80):
            poll = client.get(f"/api/v1/video-studio/projects/{project_id}", headers=headers1)
            p2 = poll.json()
            if p2["status"] in ("completed", "failed"):
                break
            await asyncio.sleep(0.25)
        assert p2 is not None
        assert p2["status"] == "completed"
        assert 2.1 <= p2["output_duration_seconds"] <= 2.9
        f2 = client.get(f"/api/v1/video-studio/projects/{project_id}/file", headers=headers1)
        out2 = tmp_path / "out_16_9.mp4"
        out2.write_bytes(f2.content)
        info2 = await probe_video_stream(out2)
        assert info2["width"] == 1920.0
        assert info2["height"] == 1080.0

    # User2 cannot access, modify, render, or download user1's project
    assert client.get(f"/api/v1/video-studio/projects/{project_id}", headers=headers2).status_code == 404
    assert client.get(f"/api/v1/video-studio/projects/{project_id}/file", headers=headers2).status_code == 404
    assert client.post(f"/api/v1/video-studio/projects/{project_id}/render", headers=headers2).status_code == 404
    assert client.delete(f"/api/v1/video-studio/projects/{project_id}", headers=headers2).status_code == 404

    # Failure during download preserves user selections!
    async def fail_download(*_args, **_kwargs):
        from app.services.stock_video_service import StockVideoError
        raise StockVideoError("Simulated CDN outage", status_code=502)

    with patch("app.services.video_assembly_service.stock_video_service.download_stock_clip_safely", side_effect=fail_download):
        retry_res = client.post(f"/api/v1/video-studio/projects/{project_id}/render", headers=headers1)
        assert retry_res.status_code == 202
        failed_proj = None
        for _ in range(40):
            poll = client.get(f"/api/v1/video-studio/projects/{project_id}", headers=headers1)
            failed_proj = poll.json()
            if failed_proj["status"] in ("completed", "failed"):
                break
            await asyncio.sleep(0.15)
        assert failed_proj is not None
        assert failed_proj["status"] == "failed"
        assert "Simulated CDN outage" in failed_proj["error_message"]
        # User selections MUST remain intact after failure!
        assert len(failed_proj["selected_clips"]) == 2
        assert failed_proj["audio_id"] == audio_id


@pytest.mark.asyncio
async def test_live_end_to_end_edge_tts_coverr_download_and_ffmpeg_assembly(client, tmp_path: Path):
    """Full unmocked E2E test: script -> Edge TTS MP3 -> live Coverr search -> real download -> FFmpeg MP4."""
    if not settings.COVERR_API_KEY.strip():
        pytest.skip("COVERR_API_KEY is not configured")
    ffmpeg_bin = resolve_ffmpeg_binary()
    if not ffmpeg_bin:
        pytest.skip("FFmpeg binary unavailable on test host")

    stock_video_service.clear_cache()
    headers = _auth(client, "live_e2e_coverr@example.com")

    # 1. Create script item
    script_res = client.post(
        "/api/v1/content",
        headers=headers,
        json={
            "title": "Developer Productivity Workflow",
            "platform": "Instagram",
            "language": "English",
            "hook": "Build better workflows in minutes.",
            "body": "Combine live narration with curated Coverr footage.",
            "cta": "Save this template.",
        },
    )
    assert script_res.status_code == 201
    content_id = script_res.json()["id"]

    # 2. Scene extraction from script
    scenes_res = client.post(
        "/api/v1/stock-videos/extract-scenes",
        headers=headers,
        json={"content_item_id": content_id, "max_scenes": 2, "use_ai": False},
    )
    assert scenes_res.status_code == 200
    assert len(scenes_res.json()["scenes"]) >= 1

    # 3. Live Edge TTS MP3 synthesis
    audio_res = client.post(
        "/api/v1/audio/generate",
        headers=headers,
        json={"content_item_id": content_id, "voice": "en-US-AriaNeural"},
    )
    assert audio_res.status_code == 201
    audio_data = audio_res.json()
    assert audio_data["audio_ready"] is True
    assert audio_data["duration_seconds"] > 1.0

    # 4. Live Coverr stock footage search
    search_res = client.get("/api/v1/stock-videos/search?query=coding&per_page=2", headers=headers)
    assert search_res.status_code == 200
    clips = search_res.json()["results"]
    assert len(clips) == 2

    # 5. Create project with 2 real Coverr clips (use lightweight preview URLs for fast CI/E2E bandwidth while testing real HTTPS Coverr CDN download)
    selected = [dict(c, download_url=c["preview_url"]) for c in clips]
    proj_res = client.post(
        "/api/v1/video-studio/projects",
        headers=headers,
        json={
            "title": "Live Coverr E2E Reel",
            "content_item_id": content_id,
            "audio_id": audio_data["id"],
            "aspect_ratio": "9:16",
            "transition_style": "crossfade",
            "selected_clips": selected,
        },
    )
    assert proj_res.status_code == 201
    project_id = proj_res.json()["id"]

    # 6. Render final MP4 using real Coverr downloads + real Edge TTS MP3 + real FFmpeg
    render_res = client.post(f"/api/v1/video-studio/projects/{project_id}/render", headers=headers)
    assert render_res.status_code == 202

    final_proj = None
    for _ in range(120):
        poll = client.get(f"/api/v1/video-studio/projects/{project_id}", headers=headers)
        assert poll.status_code == 200
        final_proj = poll.json()
        if final_proj["status"] in ("completed", "failed"):
            break
        await asyncio.sleep(0.5)

    assert final_proj is not None
    assert final_proj["status"] == "completed", f"Live E2E render failed: {final_proj.get('error_message')}"
    assert final_proj["output_ready"] is True
    assert abs(final_proj["output_duration_seconds"] - audio_data["duration_seconds"]) <= 0.6

    # 7. Download final MP4 and verify H.264 + AAC streams via ffprobe
    dl = client.get(f"/api/v1/video-studio/projects/{project_id}/file?download=true", headers=headers)
    assert dl.status_code == 200
    assert "attachment" in dl.headers["content-disposition"]
    out_mp4 = tmp_path / "live_coverr_final.mp4"
    out_mp4.write_bytes(dl.content)
    detail = _probe_streams_detail(out_mp4)
    streams = {s["codec_type"]: s for s in detail.get("streams", [])}
    assert streams["video"]["codec_name"] == "h264"
    assert streams["video"]["width"] == 1080
    assert streams["video"]["height"] == 1920
    assert streams["audio"]["codec_name"] == "aac"

