import asyncio
from ipaddress import ip_address
import logging
import math
from pathlib import Path
import re
import socket
from typing import Dict, List, Optional, Tuple
from urllib.parse import urljoin, urlparse

import httpx
from pydantic import BaseModel, Field

from app.core.config import settings
from app.llm.gemini_client import GeminiServiceError, gemini_service
from app.schemas.media_production import (
    ExtractScenesResponse,
    SceneSuggestion,
    StockVideoClipItem,
    StockVideoSearchResponse,
)

logger = logging.getLogger("creatoros.pexels")

_STOPWORDS = {
    "about", "after", "again", "against", "all", "also", "and", "another", "any", "are",
    "because", "been", "before", "being", "below", "between", "both", "but", "can", "could",
    "did", "does", "doing", "down", "during", "each", "even", "every", "few", "for", "from",
    "further", "get", "getting", "got", "had", "has", "have", "having", "here", "her", "hers",
    "him", "his", "how", "into", "its", "just", "know", "like", "make", "many", "more", "most",
    "much", "must", "need", "new", "not", "now", "off", "once", "one", "only", "other", "our",
    "out", "over", "own", "same", "see", "she", "should", "some", "such", "take", "than", "that",
    "the", "their", "them", "then", "there", "these", "they", "this", "those", "through", "time",
    "today", "too", "under", "until", "use", "using", "very", "want", "was", "way", "were",
    "what", "when", "where", "which", "while", "who", "will", "with", "would", "you", "your",
    "hook", "intro", "outro", "step", "demo", "cta", "save", "comment", "share", "follow",
}

_ALLOWED_INITIAL_HOSTS = ("pexels.com",)
_ALLOWED_REDIRECT_SUFFIXES = ("pexels.com", "vimeocdn.com", "akamaized.net", "cloudfront.net")


class StockVideoError(Exception):
    def __init__(self, message: str, code: str = "STOCK_VIDEO_ERROR", status_code: int = 502):
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code


class StockVideoUnconfiguredError(StockVideoError):
    def __init__(
        self,
        message: str = "PEXELS_API_KEY is not configured. Add PEXELS_API_KEY in .env to enable stock video search.",
    ):
        super().__init__(message, code="PEXELS_UNCONFIGURED", status_code=503)


class StockVideoValidationError(StockVideoError):
    def __init__(self, message: str):
        super().__init__(message, code="STOCK_VIDEO_VALIDATION", status_code=400)


class StockVideoRateLimitError(StockVideoError):
    def __init__(self, retry_after: Optional[str] = None):
        extra = f" Retry after {retry_after}s." if retry_after else ""
        super().__init__(
            f"Pexels API rate limit exceeded.{extra}",
            code="PEXELS_RATE_LIMIT",
            status_code=429,
        )


class _SceneQueryItem(BaseModel):
    scene_number: int
    scene_text: str
    search_query: str = Field(..., min_length=2, max_length=80)
    mood_or_visual: str = ""


class _SceneExtractionOut(BaseModel):
    scenes: List[_SceneQueryItem] = Field(..., min_length=1)


def _format_aspect_ratio(width: int, height: int) -> str:
    if width <= 0 or height <= 0:
        return "16:9"
    ratio = width / height
    if 0.5 <= ratio <= 0.65:
        return "9:16"
    if 1.65 <= ratio <= 1.9:
        return "16:9"
    if 0.9 <= ratio <= 1.1:
        return "1:1"
    g = math.gcd(width, height)
    return f"{width // g}:{height // g}"


def _title_from_pexels_url(url: str, video_id: str) -> str:
    path = urlparse(url).path.strip("/")
    parts = [p for p in path.split("/") if p and p != "video"]
    if parts:
        slug = re.sub(r"-\d+$", "", parts[-1])
        cleaned = slug.replace("-", " ").strip()
        if cleaned:
            return cleaned[:120].capitalize()
    return f"Pexels Stock Clip #{video_id}"


def _select_video_files(video_files: list) -> Tuple[str, str, int, int]:
    """Select an efficient preview MP4 and an HD (<=1080p) download MP4 to avoid huge 4K downloads."""
    mp4s = [
        vf
        for vf in (video_files or [])
        if str(vf.get("file_type", "")).lower() == "video/mp4"
        and str(vf.get("link", "")).startswith("https://")
    ]
    if not mp4s:
        return "", "", 0, 0

    def _dim_area(vf: dict) -> int:
        return int(vf.get("width") or 0) * int(vf.get("height") or 0)

    def _max_dim(vf: dict) -> int:
        return max(int(vf.get("width") or 0), int(vf.get("height") or 0))

    sorted_asc = sorted(mp4s, key=_dim_area)

    # Preview: prefer SD/medium <= 960px on longest side for fast browser playback
    preview_candidates = [vf for vf in sorted_asc if 320 <= _max_dim(vf) <= 960]
    preview_vf = preview_candidates[0] if preview_candidates else sorted_asc[0]

    # Assembly download: prefer HD <= 1920px on longest side (avoid 4K UHD bloat)
    hd_candidates = [vf for vf in sorted_asc if 720 <= _max_dim(vf) <= 1920]
    if hd_candidates:
        download_vf = hd_candidates[-1]
    else:
        non_uhd = [vf for vf in sorted_asc if _max_dim(vf) <= 1920]
        download_vf = non_uhd[-1] if non_uhd else sorted_asc[0]

    return (
        str(preview_vf.get("link") or ""),
        str(download_vf.get("link") or ""),
        int(download_vf.get("width") or 0),
        int(download_vf.get("height") or 0),
    )


def _host_matches(host: str, suffixes: Tuple[str, ...]) -> bool:
    h = (host or "").lower().rstrip(".")
    return any(h == s or h.endswith(f".{s}") for s in suffixes)


def validate_external_video_url(url: str, *, allow_cdn_redirect: bool = False) -> str:
    """Ensure external URL uses HTTPS, valid port, and an allowed stock-provider domain."""
    clean = (url or "").strip()
    parsed = urlparse(clean)
    if parsed.scheme.lower() != "https" or not parsed.hostname:
        raise StockVideoValidationError("External stock video URL must use HTTPS with a valid host.")
    if parsed.username or parsed.password:
        raise StockVideoValidationError("External stock video URL cannot contain embedded credentials.")
    if parsed.port not in (None, 443):
        raise StockVideoValidationError("External stock video URL uses an unsupported port.")

    allowed = _ALLOWED_REDIRECT_SUFFIXES if allow_cdn_redirect else _ALLOWED_INITIAL_HOSTS
    if not _host_matches(parsed.hostname, allowed):
        raise StockVideoValidationError(
            f"External video host '{parsed.hostname}' is not an allowed Pexels media host."
        )
    return clean


def verify_public_hostname_dns(hostname: str) -> None:
    """Block SSRF against loopback, private, link-local, multicast, or reserved IP addresses."""
    try:
        ip_literal = ip_address(hostname)
        if (
            ip_literal.is_private
            or ip_literal.is_loopback
            or ip_literal.is_link_local
            or ip_literal.is_multicast
            or ip_literal.is_reserved
            or ip_literal.is_unspecified
        ):
            raise StockVideoValidationError("Refusing connection to non-public IP address.")
        return
    except ValueError:
        pass

    try:
        infos = socket.getaddrinfo(hostname, 443, type=socket.SOCK_STREAM)
    except OSError as exc:
        raise StockVideoError(
            f"Could not resolve stock video host '{hostname}'.",
            code="STOCK_DNS_ERROR",
            status_code=502,
        ) from exc

    for info in infos:
        addr_str = info[4][0].split("%")[0]
        ip_obj = ip_address(addr_str)
        if (
            ip_obj.is_private
            or ip_obj.is_loopback
            or ip_obj.is_link_local
            or ip_obj.is_multicast
            or ip_obj.is_reserved
            or ip_obj.is_unspecified
        ):
            raise StockVideoValidationError(
                f"Blocked stock video host '{hostname}' resolving to non-public IP."
            )


def _extract_keywords_locally(scene_text: str) -> str:
    cleaned = re.sub(r"\[[^\]]*\]", " ", scene_text)
    words = re.findall(r"[A-Za-z]{3,}", cleaned.lower())
    keywords: List[str] = []
    for w in words:
        if w not in _STOPWORDS and w not in keywords:
            keywords.append(w)
        if len(keywords) >= 4:
            break
    return " ".join(keywords) if keywords else "creator workspace laptop"


def _split_script_into_scenes(script_text: str, max_scenes: int) -> List[str]:
    raw_lines = [ln.strip() for ln in script_text.splitlines() if ln.strip()]
    if len(raw_lines) <= 1:
        sentences = [
            s.strip()
            for s in re.split(r"(?<=[.!?])\s+", script_text.strip())
            if s.strip()
        ]
        raw_lines = sentences if len(sentences) > 1 else [script_text.strip()]

    scenes: List[str] = []
    for line in raw_lines:
        clean_line = re.sub(r"^\[[^\]]+\]\s*", "", line).strip()
        if len(clean_line) >= 6:
            scenes.append(clean_line[:240])
        if len(scenes) >= max_scenes:
            break
    return scenes or [script_text.strip()[:240]]


class PexelsStockVideoService:
    """Async Pexels Video API client with rate-limit handling, attribution, and safe downloads."""

    @property
    def is_configured(self) -> bool:
        return bool(settings.PEXELS_API_KEY and settings.PEXELS_API_KEY.strip())

    async def search_videos(
        self,
        query: str,
        orientation: Optional[str] = None,
        size: Optional[str] = None,
        page: int = 1,
        per_page: int = 12,
        min_duration: Optional[int] = None,
        max_duration: Optional[int] = None,
    ) -> StockVideoSearchResponse:
        if not self.is_configured:
            raise StockVideoUnconfiguredError()

        clean_query = (query or "").strip()
        if not clean_query:
            raise StockVideoValidationError("Search query cannot be empty.")
        if len(clean_query) > 200:
            raise StockVideoValidationError("Search query must be 200 characters or fewer.")

        params: Dict[str, str | int] = {
            "query": clean_query,
            "page": max(1, min(page, 50)),
            "per_page": max(1, min(per_page, 30)),
        }
        if orientation in ("landscape", "portrait", "square"):
            params["orientation"] = orientation
        if size in ("small", "medium", "large"):
            params["size"] = size
        if min_duration is not None and min_duration > 0:
            params["min_duration"] = min_duration
        if max_duration is not None and max_duration > 0:
            params["max_duration"] = max_duration

        url = f"{settings.PEXELS_API_BASE_URL.rstrip('/')}/search"
        headers = {"Authorization": settings.PEXELS_API_KEY.strip()}

        try:
            async with httpx.AsyncClient(timeout=settings.PEXELS_TIMEOUT_SECONDS) as client:
                resp = await client.get(url, params=params, headers=headers)
        except httpx.TimeoutException as exc:
            raise StockVideoError(
                "Pexels API request timed out.",
                code="PEXELS_TIMEOUT",
                status_code=504,
            ) from exc
        except httpx.RequestError as exc:
            raise StockVideoError(
                "Could not connect to Pexels API.",
                code="PEXELS_CONNECTION_ERROR",
                status_code=503,
            ) from exc

        if resp.status_code in (401, 403):
            raise StockVideoError(
                "Pexels API authentication failed. Verify PEXELS_API_KEY in .env.",
                code="PEXELS_AUTH_ERROR",
                status_code=502,
            )
        if resp.status_code == 429:
            raise StockVideoRateLimitError(retry_after=resp.headers.get("Retry-After"))
        if resp.status_code >= 400:
            raise StockVideoError(
                f"Pexels API returned HTTP {resp.status_code}.",
                code="PEXELS_UPSTREAM_ERROR",
                status_code=502,
            )

        payload = resp.json()
        raw_videos = payload.get("videos") or []
        results: List[StockVideoClipItem] = []

        for v in raw_videos:
            vid_id = str(v.get("id") or "")
            if not vid_id:
                continue
            preview_url, download_url, sel_w, sel_h = _select_video_files(v.get("video_files") or [])
            if not download_url:
                continue

            width = sel_w or int(v.get("width") or 0)
            height = sel_h or int(v.get("height") or 0)
            source_url = str(v.get("url") or f"https://www.pexels.com/video/{vid_id}/")
            user_obj = v.get("user") or {}
            author_name = str(user_obj.get("name") or "Pexels Creator").strip()
            author_url = str(user_obj.get("url") or source_url).strip()
            attribution = f"Video by {author_name} on Pexels"

            results.append(
                StockVideoClipItem(
                    provider="pexels",
                    external_id=vid_id,
                    title=_title_from_pexels_url(source_url, vid_id),
                    thumbnail_url=str(v.get("image") or ""),
                    preview_url=preview_url or download_url,
                    download_url=download_url,
                    duration=float(max(1, int(v.get("duration") or 5))),
                    width=width,
                    height=height,
                    aspect_ratio=_format_aspect_ratio(width, height),
                    author_name=author_name,
                    author_url=author_url,
                    source_url=source_url,
                    attribution_text=attribution,
                )
            )

        def _parse_int_header(name: str) -> Optional[int]:
            val = resp.headers.get(name)
            try:
                return int(val) if val is not None else None
            except ValueError:
                return None

        return StockVideoSearchResponse(
            provider="pexels",
            query=clean_query,
            page=int(payload.get("page") or params["page"]),
            per_page=int(payload.get("per_page") or params["per_page"]),
            total_results=int(payload.get("total_results") or len(results)),
            rate_limit_remaining=_parse_int_header("X-Ratelimit-Remaining"),
            rate_limit_reset=_parse_int_header("X-Ratelimit-Reset"),
            results=results,
        )

    async def extract_scenes_from_script(
        self,
        script_text: str,
        max_scenes: int = 5,
        use_ai: bool = True,
    ) -> ExtractScenesResponse:
        clean = (script_text or "").strip()
        if not clean:
            raise StockVideoValidationError("Script text cannot be empty when extracting scenes.")

        raw_scenes = _split_script_into_scenes(clean, max_scenes=max_scenes)

        if use_ai and gemini_service.is_configured:
            try:
                res = await gemini_service.generate_structured(
                    system_prompt=(
                        "You convert creator video scripts into concise 2-4 word visual B-roll stock video search queries "
                        "suitable for Pexels (e.g. 'student typing laptop', 'city night traffic', 'team whiteboard meeting'). "
                        "Avoid abstract concepts; output concrete filmable scenes."
                    ),
                    user_prompt=f"Extract up to {max_scenes} visual scenes from this script:\n\n{clean[:4000]}",
                    response_model=_SceneExtractionOut,
                    temperature=0.3,
                    max_tokens=900,
                )
                scenes = [
                    SceneSuggestion(
                        scene_number=idx,
                        scene_text=item.scene_text[:240],
                        search_query=item.search_query[:80],
                        mood_or_visual=item.mood_or_visual[:120],
                    )
                    for idx, item in enumerate(res.data.scenes[:max_scenes], start=1)
                ]
                if scenes:
                    return ExtractScenesResponse(scenes=scenes, extraction_source="gemini_llm")
            except GeminiServiceError:
                pass

        scenes = [
            SceneSuggestion(
                scene_number=idx,
                scene_text=sc,
                search_query=_extract_keywords_locally(sc),
                mood_or_visual="Keyword match from script scene",
            )
            for idx, sc in enumerate(raw_scenes, start=1)
        ]
        return ExtractScenesResponse(scenes=scenes, extraction_source="keyword_extractor")

    async def download_stock_clip_safely(
        self,
        download_url: str,
        dest_path: Path,
        max_bytes: Optional[int] = None,
    ) -> Path:
        """Download a validated HTTPS Pexels clip while guarding against SSRF and oversized files."""
        current_url = validate_external_video_url(download_url, allow_cdn_redirect=False)
        limit_bytes = max_bytes or (settings.MAX_STOCK_CLIP_MB * 1024 * 1024)
        dest_path = dest_path.resolve()

        async with httpx.AsyncClient(
            timeout=httpx.Timeout(connect=10.0, read=60.0, write=10.0, pool=10.0),
            follow_redirects=False,
        ) as client:
            response = None
            for _hop in range(4):
                parsed = urlparse(current_url)
                assert parsed.hostname is not None
                await asyncio.to_thread(verify_public_hostname_dns, parsed.hostname)

                req = client.build_request("GET", current_url)
                response = await client.send(req, stream=True)
                if response.status_code in (301, 302, 303, 307, 308):
                    location = response.headers.get("location")
                    await response.aclose()
                    if not location:
                        raise StockVideoError("Redirect without Location header.", status_code=502)
                    next_url = urljoin(current_url, location)
                    current_url = validate_external_video_url(next_url, allow_cdn_redirect=True)
                    continue
                break
            else:
                raise StockVideoError("Too many redirects while downloading stock clip.", status_code=502)

            assert response is not None
            try:
                if response.status_code == 429:
                    raise StockVideoRateLimitError(retry_after=response.headers.get("Retry-After"))
                if response.status_code >= 400:
                    raise StockVideoError(
                        f"Failed to download stock clip (HTTP {response.status_code}).",
                        status_code=502,
                    )

                ctype = (response.headers.get("content-type") or "").lower()
                if ctype and not (
                    ctype.startswith("video/") or ctype.startswith("application/octet-stream")
                ):
                    raise StockVideoValidationError(
                        f"Unexpected content type '{ctype}' for stock video download."
                    )

                content_len = response.headers.get("content-length")
                if content_len and int(content_len) > limit_bytes:
                    raise StockVideoValidationError(
                        f"Stock clip exceeds {settings.MAX_STOCK_CLIP_MB} MB download safety limit."
                    )

                total = 0
                with open(dest_path, "wb") as fp:
                    async for chunk in response.aiter_bytes(chunk_size=1024 * 256):
                        total += len(chunk)
                        if total > limit_bytes:
                            raise StockVideoValidationError(
                                f"Stock clip exceeded {settings.MAX_STOCK_CLIP_MB} MB download limit."
                            )
                        fp.write(chunk)

                if total == 0:
                    raise StockVideoError("Downloaded stock video clip was empty.", status_code=502)
                return dest_path
            finally:
                await response.aclose()


stock_video_service = PexelsStockVideoService()
