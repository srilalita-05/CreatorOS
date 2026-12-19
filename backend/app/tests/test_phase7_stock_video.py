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
        json={"email": email, "full_name": "Coverr Tester", "password": "Password1234!"},
    )
    assert r.status_code == 201
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def _coverr_sample_payload():
    return {
        "page": 0,
        "pages": 12,
        "page_size": 2,
        "total": 24,
        "hits": [
            {
                "id": "ewaZWXUxd7",
                "title": "Coding sequences",
                "slug": "coding-sequences-ewazwxuxd7",
                "thumbnail": "https://cdn.coverr.co/videos/coverr-coding-sequences-9906/thumbnail?width=640",
                "poster": "https://cdn.coverr.co/videos/coverr-coding-sequences-9906/thumbnail?width=1920",
                "is_vertical": False,
                "aspect_ratio": "16:9",
                "duration": "14.960000",
                "max_width": 1920,
                "max_height": 1080,
                "is_premium": False,
                "urls": {
                    "mp4": "https://cdn.coverr.co/videos/coverr-coding-sequences-9906/1080p.mp4",
                    "mp4_preview": "https://cdn.coverr.co/videos/coverr-coding-sequences-9906/360p.mp4",
                    "mp4_download": "https://cdn.coverr.co/videos/coverr-coding-sequences-9906/1080p.mp4?download=true",
                },
            },
            {
                "id": "JpCOUuHrLa",
                "title": "Vertical shot of a balloon",
                "slug": "vertical-shot-of-a-balloon-jpcouuhrla",
                "thumbnail": "https://cdn.coverr.co/videos/coverr-vertical-shot-of-a-balloon-7225/thumbnail?width=640",
                "poster": "https://cdn.coverr.co/videos/coverr-vertical-shot-of-a-balloon-7225/thumbnail?width=1920",
                "is_vertical": True,
                "aspect_ratio": "9:16",
                "duration": "10.112000",
                "max_width": 1080,
                "max_height": 1920,
                "is_premium": False,
                "urls": {
                    "mp4": "https://cdn.coverr.co/videos/coverr-vertical-shot-of-a-balloon-7225/1080p.mp4",
                    "mp4_preview": "https://cdn.coverr.co/videos/coverr-vertical-shot-of-a-balloon-7225/360p.mp4",
                    "mp4_download": "https://cdn.coverr.co/videos/coverr-vertical-shot-of-a-balloon-7225/1080p.mp4?download=true",
                },
            },
        ],
    }


def test_coverr_search_caching_errors_and_scene_extraction(client, monkeypatch):
    headers = _auth(client, "cov1@example.com")
    stock_video_service.clear_cache()

    # 1. Secret redaction scrubs api_key, token, and Coverr keys
    filt = SecretRedactingFilter(secrets=["coverr-secret-key-xyz"])
    scrubbed = filt._scrub("GET https://api.coverr.co/videos?api_key=coverr-secret-key-xyz&token=abc123")
    assert "coverr-secret-key-xyz" not in scrubbed
    assert "abc123" not in scrubbed

    # 2. Missing COVERR_API_KEY reports configured=False and returns 503 cleanly
    monkeypatch.setattr(settings, "COVERR_API_KEY", "")
    cap = client.get("/api/v1/stock-videos/capabilities", headers=headers)
    assert cap.status_code == 200
    assert cap.json()["provider"] == "coverr"
    assert cap.json()["configured"] is False

    unconf = client.get("/api/v1/stock-videos/search?query=coding", headers=headers)
    assert unconf.status_code == 503
    assert "COVERR_API_KEY" in unconf.json()["detail"]

    # 3. Valid Coverr search maps 0-based pagination, resolutions, attribution, and caches
    monkeypatch.setattr(settings, "COVERR_API_KEY", "test-coverr-key-123456")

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
        _coverr_sample_payload(),
        {"X-RateLimit-Remaining": "49", "X-RateLimit-Reset": "3600"},
    )

    with patch("app.services.stock_video_service.httpx.AsyncClient") as mock_client_cls:
        mock_client = mock_client_cls.return_value.__aenter__.return_value
        mock_client.get = AsyncMock(return_value=mock_resp)

        res = client.get("/api/v1/stock-videos/search?query=coding&page=1", headers=headers)
        assert res.status_code == 200
        body = res.json()
        assert body["provider"] == "coverr"
        assert body["page"] == 1
        assert body["total_results"] == 24
        assert body["attribution_credit"] == "Videos by Coverr"
        assert "utm_source=creatoros_ai" in body["attribution_url"]
        assert len(body["results"]) == 2

        # Verify Coverr 0-based page param and x-api-key header were sent
        call_kwargs = mock_client.get.call_args.kwargs
        assert call_kwargs["params"]["page"] == 0
        assert call_kwargs["params"]["urls"] == "true"
        assert call_kwargs["headers"]["x-api-key"] == "test-coverr-key-123456"

        clip = body["results"][0]
        assert clip["external_id"] == "ewaZWXUxd7"
        assert clip["duration"] == 14.96
        assert clip["width"] == 1920
        assert clip["height"] == 1080
        assert "360p preview" in clip["available_resolutions"]
        assert "1080p HD" in clip["available_resolutions"]
        assert "360p.mp4" in clip["preview_url"]
        assert "1080p.mp4" in clip["download_url"]
        assert clip["attribution_text"] == "Videos by Coverr"
        assert "test-coverr-key-123456" not in str(body)

        # Second identical search hits cache without duplicate HTTP call
        res_cached = client.get("/api/v1/stock-videos/search?query=coding&page=1", headers=headers)
        assert res_cached.status_code == 200
        assert mock_client.get.await_count == 1

    # 4. Upstream 429 rate limit, 401 invalid API key, and malformed JSON handled cleanly
    stock_video_service.clear_cache()
    with patch("app.services.stock_video_service.httpx.AsyncClient") as mock_client_cls:
        mock_client = mock_client_cls.return_value.__aenter__.return_value
        mock_client.get = AsyncMock(return_value=_FakeResp(429, headers={"Retry-After": "120"}))
        rl = client.get("/api/v1/stock-videos/search?query=nature", headers=headers)
        assert rl.status_code == 429

        mock_client.get = AsyncMock(return_value=_FakeResp(401, text='{"message":"Invalid API_KEY"}'))
        auth_err = client.get("/api/v1/stock-videos/search?query=nature", headers=headers)
        assert auth_err.status_code == 502
        assert "test-coverr-key-123456" not in auth_err.json()["detail"]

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


def test_coverr_url_ssrf_and_domain_validation():
    assert validate_external_video_url("https://cdn.coverr.co/videos/coverr-coding-sequences-9906/1080p.mp4")
    assert validate_external_video_url("https://storage.coverr.co/videos/QatsCWWAorI71sZ33DkHZREGWruZCHsg")

    with pytest.raises(StockVideoValidationError):
        validate_external_video_url("http://cdn.coverr.co/videos/test/1080p.mp4")

    with pytest.raises(StockVideoValidationError):
        validate_external_video_url("https://evil.example.com/payload.mp4")

    with pytest.raises(StockVideoValidationError):
        validate_external_video_url("https://user:pass@cdn.coverr.co/test.mp4")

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
                "https://cdn.coverr.co/videos/coverr-coding-sequences-9906/1080p.mp4",
                tmp_path / "clip.mp4",
                max_bytes=1024 * 1024,
            )


def test_live_coverr_search_api(client):
    """Live Coverr API integration check (runs whenever COVERR_API_KEY is configured)."""
    if not settings.COVERR_API_KEY.strip():
        pytest.skip("COVERR_API_KEY is not configured")

    stock_video_service.clear_cache()
    headers = _auth(client, "cov_live@example.com")

    cap = client.get("/api/v1/stock-videos/capabilities", headers=headers)
    assert cap.status_code == 200
    assert cap.json()["provider"] == "coverr"
    assert cap.json()["configured"] is True

    res = client.get("/api/v1/stock-videos/search?query=coding&per_page=3", headers=headers)
    assert res.status_code == 200, f"Live Coverr search failed: {res.text}"
    body = res.json()
    assert body["provider"] == "coverr"
    assert body["total_results"] >= 1
    assert len(body["results"]) >= 1
    first = body["results"][0]
    assert first["thumbnail_url"].startswith("https://")
    assert first["preview_url"].startswith("https://")
    assert first["download_url"].startswith("https://")
    assert first["duration"] > 0
    assert first["width"] > 0 and first["height"] > 0
    assert len(first["available_resolutions"]) >= 1
    assert first["attribution_text"] == "Videos by Coverr"
