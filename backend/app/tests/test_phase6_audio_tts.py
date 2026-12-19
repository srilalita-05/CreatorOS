from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest

from app.services.tts_service import EdgeTTSService, TTSServiceError


def _auth(client, email: str):
    r = client.post(
        "/api/v1/auth/register",
        json={"email": email, "full_name": "Audio Creator", "password": "Password1234!"},
    )
    assert r.status_code == 201
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def _fake_voices_payload():
    return [
        {
            "ShortName": "en-US-AriaNeural",
            "FriendlyName": "Microsoft Aria Online (Natural) - English (United States)",
            "Locale": "en-US",
            "LocaleName": "English (United States)",
            "Gender": "Female",
            "VoiceTag": {"VoicePersonalities": ["Positive", "Confident"]},
        },
        {
            "ShortName": "en-IN-NeerjaNeural",
            "FriendlyName": "Microsoft Neerja Online (Natural) - English (India)",
            "Locale": "en-IN",
            "LocaleName": "English (India)",
            "Gender": "Female",
            "VoiceTag": {"VoicePersonalities": ["Friendly"]},
        },
        {
            "ShortName": "te-IN-ShrutiNeural",
            "FriendlyName": "Microsoft Shruti Online (Natural) - Telugu (India)",
            "Locale": "te-IN",
            "LocaleName": "Telugu (India)",
            "Gender": "Female",
            "VoiceTag": {"VoicePersonalities": ["Friendly"]},
        },
    ]


class _FakeCommunicate:
    def __init__(self, text: str, voice: str, rate: str = "+0%", pitch: str = "+0Hz"):
        self.text = text
        self.voice = voice
        self.rate = rate
        self.pitch = pitch

    async def stream(self):
        # Minimal valid-looking MP3 frame header + payload bytes per word
        fake_mp3 = b"\xff\xfb\x90\x00" + (b"\x00" * 412)
        yield {"type": "audio", "data": fake_mp3}
        yield {
            "type": "SentenceBoundary",
            "offset": 1_000_000,
            "duration": 25_000_000,
            "text": self.text[:40],
        }
        yield {"type": "audio", "data": fake_mp3}


def test_edge_tts_audio_lifecycle_and_user_isolation(client, monkeypatch):
    headers1 = _auth(client, "tts1@example.com")
    headers2 = _auth(client, "tts2@example.com")

    # Create a ContentItem script first
    script_res = client.post(
        "/api/v1/content",
        headers=headers1,
        json={
            "title": "3 AI Prompts for Lab Viva",
            "platform": "Instagram",
            "language": "English",
            "hook": "Stop cramming 60 pages before your lab viva.",
            "body": "Use structured active recall prompts to test yourself in ten minutes.",
            "cta": "Save this reel before exams.",
        },
    )
    assert script_res.status_code == 201
    content_id = script_res.json()["id"]

    with (
        patch("app.services.tts_service.edge_tts.list_voices", new=AsyncMock(return_value=_fake_voices_payload())),
        patch("app.services.tts_service.edge_tts.Communicate", side_effect=_FakeCommunicate),
        patch("app.api.routes.audio.probe_duration_seconds", new=AsyncMock(return_value=3.2)),
    ):
        # Reset service cache for test isolation
        from app.services.tts_service import tts_service

        tts_service._voices_cache = None
        tts_service._voices_by_name = {}

        # 1. List and filter voices
        voices_all = client.get("/api/v1/audio/voices", headers=headers1)
        assert voices_all.status_code == 200
        assert len(voices_all.json()) == 3

        voices_te = client.get("/api/v1/audio/voices?locale=te", headers=headers1)
        assert voices_te.status_code == 200
        assert len(voices_te.json()) == 1
        assert voices_te.json()[0]["short_name"] == "te-IN-ShrutiNeural"

        # 2. Reject invalid inputs
        bad_empty = client.post(
            "/api/v1/audio/generate",
            headers=headers1,
            json={"text": "   ", "voice": "en-US-AriaNeural"},
        )
        assert bad_empty.status_code == 400

        bad_voice = client.post(
            "/api/v1/audio/generate",
            headers=headers1,
            json={"text": "Hello world", "voice": "not-a-real-voice"},
        )
        assert bad_voice.status_code == 400

        bad_rate = client.post(
            "/api/v1/audio/generate",
            headers=headers1,
            json={"text": "Hello world", "voice": "en-US-AriaNeural", "rate": "+500%"},
        )
        assert bad_rate.status_code == 400

        # 3. Generate audio from existing ContentItem (without explicit text)
        gen_from_script = client.post(
            "/api/v1/audio/generate",
            headers=headers1,
            json={"content_item_id": content_id, "voice": "en-US-AriaNeural", "rate": "+10%"},
        )
        assert gen_from_script.status_code == 201
        audio_data = gen_from_script.json()
        audio_id = audio_data["id"]
        assert audio_data["content_item_id"] == content_id
        assert audio_data["audio_ready"] is True
        assert audio_data["duration_seconds"] == 3.2
        assert audio_data["voice"] == "en-US-AriaNeural"
        assert "Stop cramming" in audio_data["source_text"]
        assert "file_path" not in audio_data
        assert "safe_filename" not in audio_data

        # 4. Generate audio from custom manual text
        gen_manual = client.post(
            "/api/v1/audio/generate",
            headers=headers1,
            json={
                "title": "Custom Voiceover",
                "text": "Welcome back creators, here is today's quick workflow.",
                "voice": "en-IN-NeerjaNeural",
            },
        )
        assert gen_manual.status_code == 201
        assert gen_manual.json()["voice"] == "en-IN-NeerjaNeural"

        # 5. Playback (inline) and Download (attachment)
        stream_res = client.get(f"/api/v1/audio/{audio_id}/file", headers=headers1)
        assert stream_res.status_code == 200
        assert stream_res.headers["content-type"].startswith("audio/mpeg")
        assert stream_res.headers["content-disposition"].startswith("inline")
        assert len(stream_res.content) > 100

        dl_res = client.get(f"/api/v1/audio/{audio_id}/file?download=true", headers=headers1)
        assert dl_res.status_code == 200
        assert "attachment" in dl_res.headers["content-disposition"]

        # 6. Regenerate audio after changing script and voice
        regen_res = client.post(
            f"/api/v1/audio/{audio_id}/regenerate",
            headers=headers1,
            json={
                "text": "Updated narration script with a punchier hook!",
                "voice": "en-IN-NeerjaNeural",
                "rate": "+5%",
            },
        )
        assert regen_res.status_code == 200
        assert regen_res.json()["voice"] == "en-IN-NeerjaNeural"
        assert "Updated narration script" in regen_res.json()["source_text"]

        # 7. User isolation: user2 cannot view, stream, regenerate, or delete user1's audio
        assert client.get(f"/api/v1/audio/{audio_id}", headers=headers2).status_code == 404
        assert client.get(f"/api/v1/audio/{audio_id}/file", headers=headers2).status_code == 404
        assert (
            client.post(
                f"/api/v1/audio/{audio_id}/regenerate",
                headers=headers2,
                json={"voice": "en-US-AriaNeural"},
            ).status_code
            == 404
        )
        assert client.delete(f"/api/v1/audio/{audio_id}", headers=headers2).status_code == 404

        # User2 cannot generate audio referencing user1's ContentItem
        cross_ref = client.post(
            "/api/v1/audio/generate",
            headers=headers2,
            json={"content_item_id": content_id, "voice": "en-US-AriaNeural"},
        )
        assert cross_ref.status_code == 404

        # 8. Delete audio cleanly
        del_res = client.delete(f"/api/v1/audio/{audio_id}", headers=headers1)
        assert del_res.status_code == 200
        assert client.get(f"/api/v1/audio/{audio_id}", headers=headers1).status_code == 404


@pytest.mark.asyncio
async def test_edge_tts_service_handles_upstream_failure(tmp_path: Path):
    svc = EdgeTTSService()

    class _EmptyStream:
        def __init__(self, *_args, **_kwargs):
            pass

        async def stream(self):
            if False:
                yield {}

    with (
        patch("app.services.tts_service.edge_tts.list_voices", new=AsyncMock(return_value=_fake_voices_payload())),
        patch("app.services.tts_service.edge_tts.Communicate", side_effect=_EmptyStream),
    ):
        with pytest.raises(TTSServiceError) as exc_info:
            await svc.synthesize_to_mp3(
                text="Test text",
                voice="en-US-AriaNeural",
                target_dir=tmp_path,
            )
        assert exc_info.value.status_code == 502
        # Temp files must be cleaned up
        assert list(tmp_path.glob(".tmp_*")) == []
