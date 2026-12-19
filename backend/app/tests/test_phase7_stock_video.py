from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import httpx
import pytest

from app.core.config import settings
from app.services.stock_video_service import (
    StockVideoRateLimitError,
    StockVideoValidationError,
    stock_video_service,
    validate_external_video_url,
    verify_public_hostname_dns,
)


def _auth(client, email: str):
    r = client.post(
        "/api/v1/auth/register",
        json={"email": email, "full_name": "Stock Tester", "password": "Password1234!"},
    )
    assert r.status_code == 201
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def _pexels_sample_payload():
    return {
        "page": 1,
        "per_page": 10,
        "total_results": 42,
        "videos": [
            {
                "id": 123456,
                "width": 1080,
                "height": 1920,
                "duration": 14,
                "url": "https://www.pexels.com/video/student-studying-on-laptop-123456/",
                "image": "https://images.pexels.com/videos/123456/free-video-123456.jpg",
                "user": {
                    "id": 99,
                    "name": "Alex Creator",
                    "url": "https://www.pexels.com/@alex",
                },
                "video_files": [
                    {
                        "id": 1,
                        "quality": "sd",
                        "file_type": "video/mp4",
                        "width": 360,
                        "height": 640,
                        "link": "https://videos.pexels.com/video-files/123456/123456-sd_360_640.mp4",
                    },
                    {
                        "id": 2,
                        "quality": "hd",
                        "file_type": "video/mp4",
                        "width": 1080,
                        "height": 1920,
                        "link": "https://videos.pexels.com/video-files/123456/123456-hd_1080_1920.mp4",
                    },
                    {
                        "id": 3,
                        "quality": "uhd",
                        "file_type": "video/mp4",
                        "width": 2160,
                        "height": 3840,
                        "link": "https://videos.pexels.com/video-files/123456/123456-uhd_2160_3840.mp4",
                    },
                ],
            }
        ],
    }


def test_stock_video_search_error_handling_and_scene_extraction(client, monkeypatch):
    headers = _auth(client, "stock1@example.com")

    # 1. Missing PEXELS_API_KEY reports capabilities=False and returns 503 cleanly
    monkeypatch.setattr(settings, "PEXELS_API_KEY", "")
    cap = client.get("/api/v1/stock-videos/capabilities", headers=headers)
    assert cap.status_code == 200
    assert cap.json()["configured"] is False

    unconf = client.get("/api/v1/stock-videos/search?query=coding", headers=headers)
    assert unconf.status_code == 503
    assert "PEXELS_API_KEY" in unconf.json()["detail"]

    # 2. Valid search picks HD over UHD, preserves attribution, and reports rate-limit headers
    monkeypatch.setattr(settings, "PEXELS_API_KEY", "test-pexels-key-123")

    class _FakeResp:
        def __init__(self, status_code, json_data=None, headers=None):
            self.status_code = status_code
            self._json = json_data or {}
            self.headers = headers or {}

        def json(self):
            return self._json

    mock_resp = _FakeResp(
        200,
        _pexels_sample_payload(),
        {"X-Ratelimit-Remaining": "195", "X-Ratelimit-Reset": "1700000000"},
    )

    with patch("app.services.stock_video_service.httpx.AsyncClient") as mock_client_cls:
        mock_client = mock_client_cls.return_value.__aenter__.return_value
        mock_client.get = AsyncMock(return_value=mock_resp)

        res = client.get("/api/v1/stock-videos/search?query=student+laptop&orientation=portrait", headers=headers)
        assert res.status_code == 200
        body = res.json()
        assert body["provider"] == "pexels"
        assert body["total_results"] == 42
        assert body["rate_limit_remaining"] == 195
        assert len(body["results"]) == 1
        clip = body["results"][0]
        assert clip["external_id"] == "123456"
        assert clip["duration"] == 14.0
        assert clip["width"] == 1080
        assert clip["height"] == 1920
        assert clip["aspect_ratio"] == "9:16"
        # Should pick 360x640 SD for preview and 1080x1920 HD (not 4K UHD) for download
        assert "sd_360_640" in clip["preview_url"]
        assert "hd_1080_1920" in clip["download_url"]
        assert clip["author_name"] == "Alex Creator"
        assert "Alex Creator" in clip["attribution_text"]

    # 3. Upstream 429 rate limit & 401 invalid key handled cleanly
    with patch("app.services.stock_video_service.httpx.AsyncClient") as mock_client_cls:
        mock_client = mock_client_cls.return_value.__aenter__.return_value
        mock_client.get = AsyncMock(return_value=_FakeResp(429, headers={"Retry-After": "60"}))
        rl = client.get("/api/v1/stock-videos/search?query=coding", headers=headers)
        assert rl.status_code == 429

        mock_client.get = AsyncMock(return_value=_FakeResp(401))
        auth_err = client.get("/api/v1/stock-videos/search?query=coding", headers=headers)
        assert auth_err.status_code == 502

    # 4. Scene extraction from script text (deterministic fallback when Gemini disabled)
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "")
    scenes = client.post(
        "/api/v1/stock-videos/extract-scenes",
        headers=headers,
        json={
            "script_text": (
                "[0:00-0:05] College students studying late in the library.\n"
                "[0:05-0:20] Typing coding prompts on a glowing laptop screen.\n"
                "[0:20-0:35] Smiling graduate holding exam notes."
            ),
            "max_scenes": 3,
            "use_ai": False,
        },
    )
    assert scenes.status_code == 200
    sc_body = scenes.json()
    assert sc_body["extraction_source"] == "keyword_extractor"
    assert len(sc_body["scenes"]) == 3
    assert all(s["search_query"] for s in sc_body["scenes"])


def test_external_url_ssrf_and_domain_validation():
    assert validate_external_video_url("https://videos.pexels.com/video-files/123/test.mp4")

    with pytest.raises(StockVideoValidationError):
        validate_external_video_url("http://videos.pexels.com/video-files/123/test.mp4")

    with pytest.raises(StockVideoValidationError):
        validate_external_video_url("https://evil.example.com/payload.mp4")

    with pytest.raises(StockVideoValidationError):
        validate_external_video_url("https://user:pass@videos.pexels.com/test.mp4")

    with pytest.raises(StockVideoValidationError):
        verify_public_hostname_dns("127.0.0.1")

    with pytest.raises(StockVideoValidationError):
        verify_public_hostname_dns("169.254.169.254")


@pytest.mark.asyncio
async def test_stock_clip_download_enforces_size_limit(tmp_path: Path):
    class _FakeStreamResp:
        status_code = 200
        headers = {"content-type": "video/mp4", "content-length": "500000000"}

        async def aclose(self):
            pass

        async def aiter_bytes(self, chunk_size=1024):
            yield b"0" * 1024

    with (
        patch("app.services.stock_video_service.verify_public_hostname_dns"),
        patch("app.services.stock_video_service.httpx.AsyncClient") as mock_client_cls,
    ):
        mock_client = mock_client_cls.return_value.__aenter__.return_value
        mock_client.build_request = lambda method, url: httpx.Request(method, url)
        mock_client.send = AsyncMock(return_value=_FakeStreamResp())

        with pytest.raises(StockVideoValidationError):
            await stock_video_service.download_stock_clip_safely(
                "https://videos.pexels.com/video-files/123/large.mp4",
                tmp_path / "clip.mp4",
                max_bytes=1024 * 1024,
            )
