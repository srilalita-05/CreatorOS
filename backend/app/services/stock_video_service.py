from abc import ABC, abstractmethod
import asyncio
import hashlib
from ipaddress import ip_address
import logging
import math
from pathlib import Path
import re
import socket
import time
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

logger = logging.getLogger("creatoros.stock_video")

COVERR_ATTRIBUTION_CREDIT = "Videos by Coverr"
COVERR_ATTRIBUTION_URL = "https://coverr.co/?utm_source=creatoros_ai&utm_medium=referral&utm_campaign=api"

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

_COVERR_INITIAL_HOSTS = ("coverr.co", "cdn.coverr.co", "storage.coverr.co")
_COVERR_REDIRECT_HOSTS = (
    "coverr.co",
    "cdn.coverr.co",
    "storage.coverr.co",
    "storage.googleapis.com",
    "storage.cloud.google.com",
)


class StockVideoError(Exception):
    def __init__(self, message: str, code: str = "STOCK_VIDEO_ERROR", status_code: int = 502):
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code


class StockVideoUnconfiguredError(StockVideoError):
    def __init__(
        self,
        message: str = "COVERR_API_KEY is not configured. Add COVERR_API_KEY in .env to enable stock video search.",
    ):
        super().__init__(message, code="COVERR_UNCONFIGURED", status_code=503)


class StockVideoValidationError(StockVideoError):
    def __init__(self, message: str):
        super().__init__(message, code="STOCK_VIDEO_VALIDATION", status_code=400)


class StockVideoRateLimitError(StockVideoError):
    def __init__(self, retry_after: Optional[str] = None):
        extra = f" Retry after {retry_after}s." if retry_after else ""
        super().__init__(
            f"Coverr API rate limit exceeded.{extra}",
            code="COVERR_RATE_LIMIT",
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


def _host_matches(host: str, suffixes: Tuple[str, ...]) -> bool:
    h = (host or "").lower().rstrip(".")
    return any(h == s or h.endswith(f".{s}") for s in suffixes)


def validate_external_video_url(
    url: str,
    *,
    allow_cdn_redirect: bool = False,
    allowed_hosts: Optional[Tuple[str, ...]] = None,
) -> str:
    """Ensure external URL uses HTTPS, safe port, and an allowed stock-provider media domain."""
    clean = (url or "").strip()
    parsed = urlparse(clean)
    if parsed.scheme.lower() != "https" or not parsed.hostname:
        raise StockVideoValidationError("External stock video URL must use HTTPS with a valid host.")
    if parsed.username or parsed.password:
        raise StockVideoValidationError("External stock video URL cannot contain embedded credentials.")
    if parsed.port not in (None, 443):
        raise StockVideoValidationError("External stock video URL uses an unsupported port.")

    hosts = allowed_hosts or (_COVERR_REDIRECT_HOSTS if allow_cdn_redirect else _COVERR_INITIAL_HOSTS)
    if not _host_matches(parsed.hostname, hosts):
        raise StockVideoValidationError(
            f"External video host '{parsed.hostname}' is not an allowed stock media host."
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
    return " ".join(keywords) if keywords else "technology workspace laptop"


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


class StockVideoProvider(ABC):
    """Modular stock video provider contract so Storyblocks or other providers can plug in cleanly."""

    provider_name: str = ""

    @property
    @abstractmethod
    def is_configured(self) -> bool:
        raise NotImplementedError

    @abstractmethod
    def allowed_media_hosts(self, *, allow_cdn_redirect: bool = False) -> Tuple[str, ...]:
        raise NotImplementedError

    @abstractmethod
    async def search_videos(
        self,
        *,
        query: str,
        orientation: Optional[str] = None,
        sort: Optional[str] = None,
        page: int = 1,
        per_page: int = 12,
        min_duration: Optional[int] = None,
        max_duration: Optional[int] = None,
    ) -> StockVideoSearchResponse:
        raise NotImplementedError

    async def on_clip_downloaded(self, _external_id: str) -> None:
        return None


def _parse_coverr_resolutions(urls_obj: dict, max_w: int, max_h: int) -> Tuple[List[str], int, int]:
    """Derive available rendition labels and effective download resolution from Coverr metadata."""
    resolutions: List[str] = []
    preview_url = str(urls_obj.get("mp4_preview") or "").strip()
    mp4_url = str(urls_obj.get("mp4") or "").strip()

    if preview_url:
        m_prev = re.search(r"/(\d{3,4}p)\.mp4", preview_url)
        resolutions.append(f"{m_prev.group(1)} preview" if m_prev else "360p preview")

    eff_w, eff_h = max_w, max_h
    if mp4_url:
        m_hd = re.search(r"/(\d{3,4}p)\.mp4", mp4_url)
        if m_hd:
            label = m_hd.group(1)
            resolutions.append(f"{label} HD")
            target_short = int(label.rstrip("p"))
            if max_w > 0 and max_h > 0:
                short_side = min(max_w, max_h)
                if short_side > target_short:
                    scale = target_short / short_side
                    eff_w = max(2, int(round(max_w * scale / 2.0) * 2))
                    eff_h = max(2, int(round(max_h * scale / 2.0) * 2))
        else:
            resolutions.append("MP4 HD")

    if max_w > 0 and max_h > 0 and (max_w != eff_w or max_h != eff_h or max(max_w, max_h) >= 3840):
        resolutions.append(f"{max_w}×{max_h} source")

    if not resolutions and max_w > 0 and max_h > 0:
        resolutions.append(f"{max_w}×{max_h}")

    return resolutions, eff_w, eff_h


def _matches_orientation(width: int, height: int, is_vertical: Optional[bool], orientation: Optional[str]) -> bool:
    if not orientation or orientation == "all":
        return True
    if orientation == "portrait":
        return bool(is_vertical) or (height > width > 0)
    if orientation == "landscape":
        return (is_vertical is False) or (width > height > 0)
    if orientation == "square":
        if width <= 0 or height <= 0:
            return False
        return abs(width - height) <= max(64, int(max(width, height) * 0.15))
    return True


class CoverrStockVideoProvider(StockVideoProvider):
    """Coverr Stock Videos API client using x-api-key header authentication and official /videos endpoints."""

    provider_name = "coverr"

    def __init__(self) -> None:
        self._cache: Dict[tuple, Tuple[float, StockVideoSearchResponse]] = {}
        self._max_cache_entries = 200

    @property
    def is_configured(self) -> bool:
        return bool(settings.COVERR_API_KEY and settings.COVERR_API_KEY.strip())

    def clear_cache(self) -> None:
        self._cache.clear()

    def allowed_media_hosts(self, *, allow_cdn_redirect: bool = False) -> Tuple[str, ...]:
        return _COVERR_REDIRECT_HOSTS if allow_cdn_redirect else _COVERR_INITIAL_HOSTS

    def _parse_int_header(self, headers: httpx.Headers, name: str) -> Optional[int]:
        val = headers.get(name)
        try:
            return int(val) if val is not None else None
        except ValueError:
            return None

    async def on_clip_downloaded(self, external_id: str) -> None:
        if not self.is_configured or not external_id:
            return
        url = f"{settings.COVERR_API_BASE_URL.rstrip('/')}/videos/{external_id}/stats/downloads"
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                await client.patch(url, headers={"x-api-key": settings.COVERR_API_KEY.strip()})
        except Exception:
            # Download telemetry ping is recommended by Coverr docs but non-fatal if transient network error occurs
            pass

    async def search_videos(
        self,
        *,
        query: str,
        orientation: Optional[str] = None,
        sort: Optional[str] = None,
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

        clean_page = max(1, min(page, 50))
        api_page = clean_page - 1  # Coverr pagination is 0-based
        requested_per_page = max(1, min(per_page, 50))
        has_local_filter = bool(
            orientation == "square" or min_duration is not None or max_duration is not None
        )
        api_page_size = min(100, requested_per_page * 3 if has_local_filter else requested_per_page)
        clean_sort = sort if sort in ("popular", "trending", "date") else "popular"

        filters: List[str] = ["is_premium:false"]
        if orientation == "portrait":
            filters.append("is_vertical:true")
        elif orientation == "landscape":
            filters.append("is_vertical:false")

        api_key = settings.COVERR_API_KEY.strip()
        key_digest = hashlib.sha256(api_key.encode("utf-8")).hexdigest()[:12]
        cache_key = (
            key_digest,
            clean_query.lower(),
            orientation or "all",
            clean_sort,
            clean_page,
            requested_per_page,
            min_duration,
            max_duration,
        )

        now = time.monotonic()
        cached = self._cache.get(cache_key)
        if cached and now < cached[0]:
            return cached[1]

        params: Dict[str, str | int] = {
            "query": clean_query[:120],
            "urls": "true",
            "page": api_page,
            "page_size": api_page_size,
            "sort": clean_sort,
            "filter": ",".join(filters),
        }

        url = f"{settings.COVERR_API_BASE_URL.rstrip('/')}/videos"
        headers = {"x-api-key": api_key}

        try:
            async with httpx.AsyncClient(timeout=settings.COVERR_TIMEOUT_SECONDS) as client:
                resp = await client.get(url, params=params, headers=headers)
        except httpx.TimeoutException as exc:
            raise StockVideoError(
                "Coverr API request timed out.",
                code="COVERR_TIMEOUT",
                status_code=504,
            ) from exc
        except httpx.RequestError as exc:
            raise StockVideoError(
                "Could not connect to Coverr API.",
                code="COVERR_CONNECTION_ERROR",
                status_code=503,
            ) from exc

        if resp.status_code in (401, 403):
            raise StockVideoError(
                "Coverr API authentication failed. Verify COVERR_API_KEY in .env.",
                code="COVERR_AUTH_ERROR",
                status_code=502,
            )
        if resp.status_code == 429:
            raise StockVideoRateLimitError(retry_after=resp.headers.get("Retry-After"))
        if resp.status_code in (400, 422):
            body_text = (resp.text or "")[:200]
            raise StockVideoValidationError(
                f"Coverr rejected search parameters: {body_text or 'Invalid query'}"
            )
        if resp.status_code >= 400:
            raise StockVideoError(
                f"Coverr API returned HTTP {resp.status_code}.",
                code="COVERR_UPSTREAM_ERROR",
                status_code=502,
            )

        try:
            payload = resp.json()
            if not isinstance(payload, dict) or "hits" not in payload:
                raise ValueError("Missing hits")
        except Exception as exc:
            raise StockVideoError(
                "Coverr API returned an invalid response payload.",
                code="COVERR_INVALID_RESPONSE",
                status_code=502,
            ) from exc

        raw_hits = payload.get("hits") or []
        results: List[StockVideoClipItem] = []

        for hit in raw_hits:
            if not isinstance(hit, dict):
                continue
            vid_id = str(hit.get("id") or hit.get("video_id") or "").strip()
            if not vid_id:
                continue

            urls_obj = hit.get("urls") or {}
            if not isinstance(urls_obj, dict):
                continue

            preview_url = str(
                urls_obj.get("mp4_preview") or urls_obj.get("mp4") or urls_obj.get("mp4_download") or ""
            ).strip()
            download_url = str(
                urls_obj.get("mp4") or urls_obj.get("mp4_download") or urls_obj.get("mp4_preview") or ""
            ).strip()
            if not download_url.startswith("https://"):
                continue
            if not preview_url.startswith("https://"):
                preview_url = download_url

            thumb_url = str(hit.get("thumbnail") or hit.get("poster") or "").strip()
            if not thumb_url.startswith("https://"):
                thumb_url = ""

            try:
                duration = round(max(0.5, float(hit.get("duration") or 5.0)), 2)
            except (TypeError, ValueError):
                duration = 5.0

            if min_duration is not None and duration < min_duration:
                continue
            if max_duration is not None and duration > max_duration:
                continue

            max_w = int(hit.get("max_width") or 1920)
            max_h = int(hit.get("max_height") or 1080)
            is_vert = hit.get("is_vertical")
            if not _matches_orientation(max_w, max_h, is_vert if isinstance(is_vert, bool) else None, orientation):
                continue

            avail_resolutions, eff_w, eff_h = _parse_coverr_resolutions(urls_obj, max_w, max_h)
            aspect_str = str(hit.get("aspect_ratio") or _format_aspect_ratio(eff_w, eff_h)).strip()
            title = str(hit.get("title") or "").strip()
            if not title:
                tags = hit.get("tags") or []
                title = ", ".join(str(t) for t in tags[:4]) if tags else f"Coverr Clip #{vid_id}"

            slug = str(hit.get("slug") or "").strip()
            source_url = (
                f"https://coverr.co/videos/{slug}?utm_source=creatoros_ai&utm_medium=referral&utm_campaign=api"
                if slug
                else COVERR_ATTRIBUTION_URL
            )

            results.append(
                StockVideoClipItem(
                    provider="coverr",
                    external_id=vid_id,
                    title=title[:120],
                    thumbnail_url=thumb_url,
                    preview_url=preview_url,
                    download_url=download_url,
                    duration=duration,
                    width=eff_w,
                    height=eff_h,
                    aspect_ratio=aspect_str,
                    available_resolutions=avail_resolutions,
                    author_name="Coverr",
                    author_url=COVERR_ATTRIBUTION_URL,
                    source_url=source_url,
                    attribution_text=COVERR_ATTRIBUTION_CREDIT,
                )
            )
            if len(results) >= requested_per_page:
                break

        total_hits = int(payload.get("total") or payload.get("nbHits") or len(results))
        response_obj = StockVideoSearchResponse(
            provider="coverr",
            query=clean_query,
            page=clean_page,
            per_page=requested_per_page,
            total_results=total_hits,
            rate_limit_remaining=self._parse_int_header(resp.headers, "X-RateLimit-Remaining"),
            rate_limit_reset=self._parse_int_header(resp.headers, "X-RateLimit-Reset"),
            attribution_credit=COVERR_ATTRIBUTION_CREDIT,
            attribution_url=COVERR_ATTRIBUTION_URL,
            results=results,
        )

        if len(self._cache) >= self._max_cache_entries:
            oldest_key = min(self._cache.items(), key=lambda kv: kv[1][0])[0]
            self._cache.pop(oldest_key, None)
        ttl = max(60, int(settings.COVERR_CACHE_TTL_SECONDS))
        self._cache[cache_key] = (now + ttl, response_obj)

        return response_obj


class StockVideoService:
    """Modular stock video coordinator supporting pluggable providers (active: Coverr)."""

    def __init__(self) -> None:
        self._providers: Dict[str, StockVideoProvider] = {
            "coverr": CoverrStockVideoProvider(),
        }
        self.default_provider_name = "coverr"

    def register_provider(self, provider: StockVideoProvider) -> None:
        self._providers[provider.provider_name.lower()] = provider

    def get_provider(self, provider_name: Optional[str] = None) -> StockVideoProvider:
        key = (provider_name or self.default_provider_name).strip().lower()
        provider = self._providers.get(key)
        if provider is None:
            raise StockVideoValidationError(
                f"Stock video provider '{key}' is not enabled. Active provider: {self.default_provider_name}."
            )
        return provider

    @property
    def is_configured(self) -> bool:
        return self.get_provider().is_configured

    def clear_cache(self) -> None:
        provider = self.get_provider()
        if isinstance(provider, CoverrStockVideoProvider):
            provider.clear_cache()

    async def search_videos(
        self,
        query: str,
        orientation: Optional[str] = None,
        sort: Optional[str] = None,
        page: int = 1,
        per_page: int = 12,
        min_duration: Optional[int] = None,
        max_duration: Optional[int] = None,
        provider_name: Optional[str] = None,
    ) -> StockVideoSearchResponse:
        provider = self.get_provider(provider_name)
        return await provider.search_videos(
            query=query,
            orientation=orientation,
            sort=sort,
            page=page,
            per_page=per_page,
            min_duration=min_duration,
            max_duration=max_duration,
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
                        "suitable for Coverr (e.g. 'student studying laptop', 'city night traffic', 'office coding'). "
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
        provider_name: Optional[str] = None,
        external_id: Optional[str] = None,
    ) -> Path:
        """Download a validated HTTPS stock video clip while guarding against SSRF and oversized files."""
        provider = self.get_provider(provider_name)
        current_url = validate_external_video_url(
            download_url,
            allow_cdn_redirect=False,
            allowed_hosts=provider.allowed_media_hosts(allow_cdn_redirect=False),
        )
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
                    current_url = validate_external_video_url(
                        next_url,
                        allow_cdn_redirect=True,
                        allowed_hosts=provider.allowed_media_hosts(allow_cdn_redirect=True),
                    )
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
            finally:
                await response.aclose()

        if external_id:
            await provider.on_clip_downloaded(external_id)
        return dest_path


stock_video_service = StockVideoService()
