import asyncio
from io import BytesIO
from pathlib import Path
import subprocess

import pytest
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.core.database import Base
from app.models.event_video import EventJob, EventProject, ProjectMediaAsset
from app.models.media_production import VideoProject
from app.models.user import User
from app.services.dashboard_service import resolve_ffmpeg_binary
from app.services.job_runner import LocalDBJobRunner, NonRetryableJobError


def _auth(client, email: str):
    r = client.post(
        "/api/v1/auth/register",
        json={"email": email, "full_name": "Event Organizer", "password": "Password1234!"},
    )
    assert r.status_code == 201
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def _create_synthetic_mp4(
    ffmpeg_bin: str,
    dest: Path,
    *,
    size: str = "640x360",
    duration: float = 2.0,
    with_audio: bool = False,
) -> None:
    cmd = [
        ffmpeg_bin,
        "-y",
        "-f",
        "lavfi",
        "-i",
        f"testsrc=size={size}:rate=24:duration={duration}",
    ]
    if with_audio:
        cmd.extend(["-f", "lavfi", "-i", f"sine=frequency=440:duration={duration}"])
    cmd.extend(["-c:v", "libx264", "-pix_fmt", "yuv420p"])
    if with_audio:
        cmd.extend(["-c:a", "aac"])
    cmd.append(str(dest))
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    assert proc.returncode == 0, proc.stderr


def _create_synthetic_mp3(ffmpeg_bin: str, dest: Path, duration: float = 2.5) -> None:
    proc = subprocess.run(
        [
            ffmpeg_bin,
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"sine=frequency=523.25:duration={duration}",
            "-c:a",
            "libmp3lame",
            "-b:a",
            "96k",
            str(dest),
        ],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert proc.returncode == 0, proc.stderr


def _create_synthetic_png(ffmpeg_bin: str, dest: Path) -> None:
    proc = subprocess.run(
        [
            ffmpeg_bin,
            "-y",
            "-f",
            "lavfi",
            "-i",
            "color=c=#4F46E5:size=256x256:d=1",
            "-frames:v",
            "1",
            str(dest),
        ],
        capture_output=True,
        text=True,
        timeout=20,
    )
    assert proc.returncode == 0, proc.stderr


def test_phase_a_multi_upload_validation_limits_and_ownership(client, tmp_path: Path, monkeypatch):
    ffmpeg_bin = resolve_ffmpeg_binary()
    if not ffmpeg_bin:
        pytest.skip("FFmpeg binary unavailable on host")

    headers1 = _auth(client, "org1@example.com")
    headers2 = _auth(client, "org2@example.com")

    # 1. Create EventProject
    create_res = client.post(
        "/api/v1/event-projects",
        headers=headers1,
        json={
            "event_name": "Microsoft Hackathon 2026",
            "event_description": "24-hour AI developer challenge",
            "event_date": "2026-12-19",
            "event_location": "Hyderabad Campus",
            "organizer": "Microsoft Student Ambassadors",
            "highlights": ["Opening keynote", "Team coding", "Live demos"],
            "target_duration_seconds": 60,
            "aspect_ratio": "9:16",
            "style_preset": "energetic",
            "audio_mode": "narration_and_music",
        },
    )
    assert create_res.status_code == 201
    proj_id = create_res.json()["id"]
    assert create_res.json()["status"] == "draft"

    # 2. Upload 5 videos (3 silent, 2 with audio tracks)
    files_payload = []
    for idx in range(5):
        clip_path = tmp_path / f"hack_{idx}.mp4"
        _create_synthetic_mp4(
            ffmpeg_bin,
            clip_path,
            size="1280x720" if idx % 2 == 0 else "720x1280",
            duration=2.0,
            with_audio=(idx >= 3),
        )
        files_payload.append(
            ("files", (f"hack_{idx}.mp4", clip_path.read_bytes(), "video/mp4"))
        )

    up_videos = client.post(
        f"/api/v1/event-projects/{proj_id}/assets",
        headers=headers1,
        data={"asset_kind": "video"},
        files=files_payload,
    )
    assert up_videos.status_code == 201, up_videos.text
    videos = up_videos.json()
    assert len(videos) == 5
    assert videos[0]["has_video_stream"] is True
    assert videos[0]["has_audio_stream"] is False  # silent video detected accurately
    assert videos[3]["has_audio_stream"] is True
    assert all(v["thumbnail_ready"] for v in videos)
    assert all("file_path" not in v and "thumbnail_path" not in v for v in videos)

    # Thumbnail & stream endpoints work for owner and isolate non-owner
    thumb_ok = client.get(
        f"/api/v1/event-projects/{proj_id}/assets/{videos[0]['id']}/thumbnail",
        headers=headers1,
    )
    assert thumb_ok.status_code == 200
    assert thumb_ok.headers["content-type"].startswith("image/jpeg")

    # 3. Also verify existing single-upload endpoint no longer mislabels silent videos as unavailable_ffmpeg
    silent_path = tmp_path / "silent_single.mp4"
    _create_synthetic_mp4(ffmpeg_bin, silent_path, with_audio=False)
    legacy_up = client.post(
        "/api/v1/video/upload",
        headers=headers1,
        data={"title": "Silent Screen Demo", "language": "en"},
        files={"file": ("silent_single.mp4", silent_path.read_bytes(), "video/mp4")},
    )
    assert legacy_up.status_code == 201
    assert legacy_up.json()["processing_status"] != "unavailable_ffmpeg"

    # 4. Upload voiceover, music, and logo
    voice_path = tmp_path / "voice.mp3"
    music_path = tmp_path / "music.mp3"
    logo_path = tmp_path / "logo.png"
    _create_synthetic_mp3(ffmpeg_bin, voice_path, duration=3.0)
    _create_synthetic_mp3(ffmpeg_bin, music_path, duration=4.0)
    _create_synthetic_png(ffmpeg_bin, logo_path)

    up_voice = client.post(
        f"/api/v1/event-projects/{proj_id}/assets",
        headers=headers1,
        data={"asset_kind": "voiceover"},
        files=[("files", ("voice.mp3", voice_path.read_bytes(), "audio/mpeg"))],
    )
    assert up_voice.status_code == 201
    assert up_voice.json()[0]["has_audio_stream"] is True

    up_music = client.post(
        f"/api/v1/event-projects/{proj_id}/assets",
        headers=headers1,
        data={"asset_kind": "music"},
        files=[("files", ("music.mp3", music_path.read_bytes(), "audio/mpeg"))],
    )
    assert up_music.status_code == 201

    up_logo = client.post(
        f"/api/v1/event-projects/{proj_id}/assets",
        headers=headers1,
        data={"asset_kind": "logo"},
        files=[("files", ("logo.png", logo_path.read_bytes(), "image/png"))],
    )
    assert up_logo.status_code == 201
    assert up_logo.json()[0]["width"] == 256

    # 5. Reject corrupted MP4 & unsupported format without leaving orphaned files
    media_dir = Path(settings.EVENT_MEDIA_DIR) / f"project_{proj_id}"
    before_files = set(p.name for p in media_dir.iterdir())

    corrupt_res = client.post(
        f"/api/v1/event-projects/{proj_id}/assets",
        headers=headers1,
        data={"asset_kind": "video"},
        files=[("files", ("corrupt.mp4", b"not-a-real-mp4-stream-1234567890", "video/mp4"))],
    )
    assert corrupt_res.status_code == 400

    bad_ext = client.post(
        f"/api/v1/event-projects/{proj_id}/assets",
        headers=headers1,
        data={"asset_kind": "video"},
        files=[("files", ("script.exe", b"MZ90", "application/octet-stream"))],
    )
    assert bad_ext.status_code == 400

    after_files = set(p.name for p in media_dir.iterdir())
    assert before_files == after_files  # Zero orphaned failed uploads left on disk

    # 6. Enforce MAX_PROJECT_VIDEOS limit & size limit
    monkeypatch.setattr(settings, "MAX_PROJECT_VIDEOS", 5)
    limit_res = client.post(
        f"/api/v1/event-projects/{proj_id}/assets",
        headers=headers1,
        data={"asset_kind": "video"},
        files=[("files", ("extra.mp4", silent_path.read_bytes(), "video/mp4"))],
    )
    assert limit_res.status_code == 400

    monkeypatch.setattr(settings, "MAX_AUDIO_UPLOAD_MB", 0)
    oversize_res = client.post(
        f"/api/v1/event-projects/{proj_id}/assets",
        headers=headers1,
        data={"asset_kind": "music"},
        files=[("files", ("big.mp3", music_path.read_bytes(), "audio/mpeg"))],
    )
    assert oversize_res.status_code == 413

    # 7. User isolation
    assert client.get(f"/api/v1/event-projects/{proj_id}", headers=headers2).status_code == 404
    assert (
        client.get(
            f"/api/v1/event-projects/{proj_id}/assets/{videos[0]['id']}/thumbnail",
            headers=headers2,
        ).status_code
        == 404
    )
    assert client.delete(f"/api/v1/event-projects/{proj_id}", headers=headers2).status_code == 404

    # 8. Owner inspect & delete cleans up disk files completely
    proj_check = client.get(f"/api/v1/event-projects/{proj_id}", headers=headers1)
    assert proj_check.status_code == 200
    assert proj_check.json()["voiceover_asset_id"] == up_voice.json()[0]["id"]
    assert proj_check.json()["music_asset_id"] == up_music.json()[0]["id"]
    assert proj_check.json()["logo_asset_id"] == up_logo.json()[0]["id"]

    del_res = client.delete(f"/api/v1/event-projects/{proj_id}", headers=headers1)
    assert del_res.status_code == 200
    assert not media_dir.exists()


@pytest.mark.asyncio
async def test_phase_a_job_runner_retry_concurrency_and_restart_recovery(db_session, tmp_path: Path):
    user = User(email="jobuser@example.com", full_name="Job Runner", hashed_password="x")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    proj = EventProject(user_id=user.id, event_name="Recovery Hack")
    db_session.add(proj)
    db_session.commit()
    db_session.refresh(proj)

    asset_file = tmp_path / "keep_me.mp4"
    asset_file.write_bytes(b"video-bytes")
    asset = ProjectMediaAsset(
        user_id=user.id,
        event_project_id=proj.id,
        asset_kind="video",
        original_filename="keep_me.mp4",
        safe_filename="keep_me.mp4",
        file_path=str(asset_file),
    )
    db_session.add(asset)

    # Simulate stale active records left behind by an unclean server crash
    stale_job = EventJob(
        user_id=user.id,
        event_project_id=proj.id,
        job_type="analyze",
        status="running",
    )
    proj.status = "analyzing_footage"
    stale_vp = VideoProject(
        user_id=user.id,
        title="Interrupted Old VideoProject",
        status="rendering",
        progress_percent=60,
    )
    db_session.add_all([stale_job, stale_vp])
    db_session.commit()

    session_factory = sessionmaker(
        bind=db_session.get_bind(),
        autocommit=False,
        autoflush=False,
        future=True,
    )
    runner = LocalDBJobRunner()
    summary = runner.recover_interrupted_jobs(session_factory)
    assert summary["recovered_event_jobs"] == 1
    assert summary["recovered_event_projects"] == 1
    assert summary["recovered_video_projects"] == 1

    db_session.refresh(proj)
    db_session.refresh(stale_job)
    db_session.refresh(stale_vp)
    assert proj.status == "failed"
    assert stale_job.status == "interrupted"
    assert stale_vp.status == "failed"
    assert asset_file.exists()  # Uploaded asset preserved after restart!

    # Test automatic retry on transient error -> succeeds on attempt 2
    retry_job = EventJob(
        user_id=user.id,
        event_project_id=proj.id,
        job_type="render",
        status="queued",
        max_attempts=2,
    )
    db_session.add(retry_job)
    db_session.commit()
    db_session.refresh(retry_job)

    attempt_counter = {"n": 0}

    async def flaky_worker(_jid, _pid, _uid, _sf):
        attempt_counter["n"] += 1
        if attempt_counter["n"] == 1:
            raise RuntimeError("Transient Glitch")

    await runner.enqueue_event_job(
        job_id=retry_job.id,
        project_id=proj.id,
        user_id=user.id,
        job_type="render",
        session_factory=session_factory,
        worker_fn=flaky_worker,
    )
    for _ in range(40):
        await asyncio.sleep(0.1)
        with session_factory() as s:
            j = s.get(EventJob, retry_job.id)
            if j and j.status in ("completed", "failed"):
                break
    with session_factory() as s:
        done_j = s.get(EventJob, retry_job.id)
        assert done_j is not None
        assert done_j.status == "completed"
        assert done_j.attempts == 2

    # Non-retryable error stops on attempt 1 cleanly
    bad_job = EventJob(
        user_id=user.id,
        event_project_id=proj.id,
        job_type="render",
        status="queued",
        max_attempts=3,
    )
    db_session.add(bad_job)
    db_session.commit()
    db_session.refresh(bad_job)

    async def invalid_worker(_jid, _pid, _uid, _sf):
        raise NonRetryableJobError("Bad audio mode configuration")

    await runner.enqueue_event_job(
        job_id=bad_job.id,
        project_id=proj.id,
        user_id=user.id,
        job_type="render",
        session_factory=session_factory,
        worker_fn=invalid_worker,
    )
    for _ in range(30):
        await asyncio.sleep(0.1)
        with session_factory() as s:
            j = s.get(EventJob, bad_job.id)
            if j and j.status in ("completed", "failed"):
                break
    with session_factory() as s:
        fail_j = s.get(EventJob, bad_job.id)
        assert fail_j is not None
        assert fail_j.status == "failed"
        assert fail_j.attempts == 1


def test_alembic_migration_up_and_down_clean(tmp_path: Path, monkeypatch):
    from alembic import command
    from alembic.config import Config

    db_file = tmp_path / "alembic_test.db"
    db_url = f"sqlite:///{db_file.as_posix()}"
    monkeypatch.setattr(settings, "DATABASE_URL", db_url)

    backend_root = Path(__file__).resolve().parents[2]
    cfg = Config(str(backend_root / "alembic.ini"))
    cfg.set_main_option("script_location", str(backend_root / "alembic"))
    cfg.set_main_option("sqlalchemy.url", db_url)

    command.upgrade(cfg, "head")
    eng = create_engine(db_url)
    tables = set(inspect(eng).get_table_names())
    assert {
        "event_projects",
        "project_media_assets",
        "project_detected_scenes",
        "event_jobs",
    }.issubset(tables)
    eng.dispose()

    command.downgrade(cfg, "b4d2e8a1c7f0")
    eng2 = create_engine(db_url)
    tables_after = set(inspect(eng2).get_table_names())
    assert "event_projects" not in tables_after
    eng2.dispose()
