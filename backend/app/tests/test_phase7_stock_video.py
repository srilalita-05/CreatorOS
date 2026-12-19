from pathlib import Path
from unittest.mock import AsyncMock, patch

import httpx
import pytest

from app.core.config import settings
from app.core.logging_utils import SecretRedactingFilter
from app.services.stock_video_service import (
    StockVideoValidationError,
    stock_video_service,
    validate_external_video_url,
    verify_public_hostname_dns,
)


def _auth(client, email: str):
    r = client.post(
        "/api/v1/auth/register",
        json={"email": email, "full_name": "Pixabay Tester", "password": "Password1234!"},
    )
    assert r.status_code == 201
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def _pixabay_sample_payload():
    return {
        "total": 120,
        "totalHits": 120,
        "hits": [
            {
                "id": 98765,
                "pageURL": "https://pixabay.com/videos/id-98765/",
                "type": "film",
                "tags": "student, laptop, coding",
                "duration": 14,
                "user_id": 4421,
                "user": "Alex_Creator",
                "videos": {
                    "large": {
                        "url": "https://cdn.pixabay.com/video/2026/01/01/98765_large.mp4",
                        "width": 1920,
                        "height": 1080,
                        "size": 8_500_000,
                        "thumbnail": "https://cdn.pixabay.com/video/2026/01/01/98765_large.jpg",
                    },
                    "medium": {
                        "url": "https://cdn.pixabay.com/video/2026/01/01/98765_medium.mp4",
                        "width": 1280,
                        "height": 720,
                        "size": 3_100_000,
                        "thumbnail": "https://cdn.pixabay.com/video/2026/01/01/98765_medium.jpg",
                    },
                    "small": {
                        "url": "https://cdn.pixabay.com/video/2026/01/01/98765_small.mp4",
                        "width": 960,
                        "height": 540,
                        "size": 1_200_000,
                        "thumbnail": "https://cdn.pixabay.com/video/2026/01/01/98765_small.jpg",
                    },
                    "tiny": {
                        "url": "https://cdn.pixabay.com/video/2026/01/01/98765_tiny.mp4",
                        "width": 640,
                        "height": 360,
                        "size": 520_000,
                        "thumbnail": "https://cdn.pixabay.com/video/2026/01/01/98765_tiny.jpg",
                    },
                },
            },
            {
                "id": 98766,
                "pageURL": "https://pixabay.com/videos/id-98766/",
                "type": "film",
                "tags": "vertical, phone, study",
                "duration": 10,
                "user_id": 4422,
                "user": "PortraitMaker",
                "videos": {
                    "medium": {
                        "url": "https://cdn.pixabay.com/video/2026/01/02/98766_medium.mp4",
                        "width": 720,
                        "height": 1280,
                        "size": 2_400_000,
                        "thumbnail": "https://cdn.pixabay.com/video/2026/01/02/98766_medium.jpg",
                    },
                    "small": {
                        "url": "https://cdn.pixabay.com/video/2026/01/02/98766_small.mp4",
                        "width": 540,
                        "height": 960,
                        "size": 900_000,
                        "thumbnail": "https://cdn.pixabay.com/video/2026/01/02/98766_small.jpg",
                    },
                },
            },
        ],
    }


def test_pixabay_search_caching_errors_and_scene_extraction(client, monkeypatch):
    headers = _auth(client, "pix1@example.com")
    stock_video_service.clear_cache()

    # 1. Secret redaction scrubs Pixabay ?key=... query strings
    filt = SecretRedactingFilter(secrets=["pix-super-secret-999"])
    scrubbed = filt._scrub("GET https://pixabay.com/api/videos/?key=pix-super-secret-999&q=coding")
    assert "pix-super-secret-999" not in scrubbed

    # 2. Missing PIXABAY_API_KEY reports configured=False and returns 503 cleanly
    monkeypatch.setattr(settings, "PIXABAY_API_KEY", "")
    cap = client.get("/api/v1/stock-videos/capabilities", headers=headers)
    assert cap.status_code == 200
    assert cap.json()["provider"] == "pixabay"
    assert cap.json()["configured"] is False

    unconf = client.get("/api/v1/stock-videos/search?query=coding", headers=headers)
    assert unconf.status_code == 503
    assert "PIXABAY_API_KEY" in unconf.json()["detail"]

    # 3. Valid Pixabay search selects bounded HD download, lightweight preview, preserves attribution, and caches 24h
    monkeypatch.setattr(settings, "PIXABAY_API_KEY", "test-pixabay-key-123456")

    class _FakeResp:
        def __init__(self, status_code, json_data=None, headers=None, text=""):
            self.status_code = status_code
            self._json = json_data
            self.headers = headers or {}
            self.text = text

        def json(self):
            if isinstance(self._json, Exception):
                raise self._json
            return self._json

    mock_resp = _FakeResp(
        200,
        _pixabay_sample_payload(),
        {"X-RateLimit-Remaining": "95", "X-RateLimit-Reset": "45"},
    )

    with patch("app.services.stock_video_service.httpx.AsyncClient") as mock_client_cls:
        mock_client = mock_client_cls.return_value.__aenter__.return_value
        mock_client.get = AsyncMock(return_value=mock_resp)

        res = client.get("/api/v1/stock-videos/search?query=coding+laptop", headers=headers)
        assert res.status_code == 200
        body = res.json()
        assert body["provider"] == "pixabay"
        assert body["total_results"] == 120
        assert body["rate_limit_remaining"] == 95
        assert len(body["results"]) == 2
        clip = body["results"][0]
        assert clip["external_id"] == "98765"
        assert clip["duration"] == 14.0
        assert clip["width"] == 1920
        assert clip["height"] == 1080
        assert clip["aspect_ratio"] == "16:9"
        assert "98765_small.mp4" in clip["preview_url"]
        assert "98765_large.mp4" in clip["download_url"]
        assert "98765_medium.jpg" in clip["thumbnail_url"]
        assert clip["author_name"] == "Alex_Creator"
        assert clip["attribution_text"] == "Video by Alex_Creator on Pixabay"
        assert "test-pixabay-key-123456" not in str(body)

        # Second identical search hits 24h cache without extra HTTP call
        res_cached = client.get("/api/v1/stock-videos/search?query=coding+laptop", headers=headers)
        assert res_cached.status_code == 200
        assert mock_client.get.await_count == 1

        # Orientation filter returns portrait hit cleanly
        res_port = client.get(
            "/api/v1/stock-videos/search?query=coding+laptop&orientation=portrait",
            headers=headers,
        )
        assert res_port.status_code == 200
        assert len(res_port.json()["results"]) == 1
        assert res_port.json()["results"][0]["external_id"] == "98766"

    # 4. Upstream 429 rate limit, 400 invalid API key, and malformed JSON handled without leaking key
    stock_video_service.clear_cache()
    with patch("app.services.stock_video_service.httpx.AsyncClient") as mock_client_cls:
        mock_client = mock_client_cls.return_value.__aenter__.return_value
        mock_client.get = AsyncMock(return_value=_FakeResp(429, headers={"Retry-After": "60"}))
        rl = client.get("/api/v1/stock-videos/search?query=nature", headers=headers)
        assert rl.status_code == 429

        mock_client.get = AsyncMock(
            return_value=_FakeResp(400, text="[ERROR 400] Invalid or missing API key.")
        )
        auth_err = client.get("/api/v1/stock-videos/search?query=nature", headers=headers)
        assert auth_err.status_code == 502
        assert "test-pixabay-key-123456" not in auth_err.json()["detail"]

        mock_client.get = AsyncMock(return_value=_FakeResp(200, json_data=ValueError("bad json")))
        malformed = client.get("/api/v1/stock-videos/search?query=nature", headers=headers)
        assert malformed.status_code == 502

    # 5. Unsupported provider rejected cleanly
    bad_prov = client.get("/api/v1/stock-videos/search?query=nature&provider=unknown", headers=headers)
    assert bad_prov.status_code == 400

    # 6. Scene extraction from script text (deterministic fallback when Gemini disabled)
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


def test_pixabay_url_ssrf_and_domain_validation():
    assert validate_external_video_url("https://cdn.pixabay.com/video/2026/01/01/98765_medium.mp4")

    with pytest.raises(StockVideoValidationError):
        validate_external_video_url("http://cdn.pixabay.com/video/test.mp4")

    with pytest.raises(StockVideoValidationError):
        validate_external_video_url("https://evil.example.com/payload.mp4")

    with pytest.raises(StockVideoValidationError):
        validate_external_video_url("https://user:pass@cdn.pixabay.com/test.mp4")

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
                "https://cdn.pixabay.com/video/2026/01/01/large.mp4",
                tmp_path / "clip.mp4",
                max_bytes=1024 * 1024,
            )
