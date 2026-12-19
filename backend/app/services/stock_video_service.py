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
from urllib.parse import quote, urljoin, urlparse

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

_PIXABAY_INITIAL_HOSTS = ("pixabay.com", "cdn.pixabay.com", "vimeocdn.com", "akamaized.net")
_PIXABAY_REDIRECT_HOSTS = ("pixabay.com", "cdn.pixabay.com", "vimeocdn.com", "akamaized.net", "cloudfront.net")


class StockVideoError(Exception):
    def __init__(self, message: str, code: str = "STOCK_VIDEO_ERROR", status_code: int = 502):
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code


class StockVideoUnconfiguredError(StockVideoError):
    def __init__(
        self,
        message: str = "PIXABAY_API_KEY is not configured. Add PIXABAY_API_KEY in .env to enable stock video search.",
    ):
        super().__init__(message, code="PIXABAY_UNCONFIGURED", status_code=503)


class StockVideoValidationError(StockVideoError):
    def __init__(self, message: str):
        super().__init__(message, code="STOCK_VIDEO_VALIDATION", status_code=400)


class StockVideoRateLimitError(StockVideoError):
    def __init__(self, retry_after: Optional[str] = None):
        extra = f" Retry after {retry_after}s." if retry_after else ""
        super().__init__(
            f"Pixabay API rate limit exceeded.{extra}",
            code="PIXABAY_RATE_LIMIT",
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

    hosts = allowed_hosts or (_PIXABAY_REDIRECT_HOSTS if allow_cdn_redirect else _PIXABAY_INITIAL_HOSTS)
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
    """Modular stock video provider contract so additional providers can be added without rewriting assembly."""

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
        video_type: Optional[str] = None,
        page: int = 1,
        per_page: int = 12,
        min_duration: Optional[int] = None,
        max_duration: Optional[int] = None,
    ) -> StockVideoSearchResponse:
        raise NotImplementedError


def _select_pixabay_variants(videos_dict: dict, picture_id: Optional[str] = None) -> Tuple[str, str, str, int, int]:
    """Select efficient preview URL, bounded download URL, thumbnail URL, width, and height."""
    max_bytes = settings.MAX_STOCK_CLIP_MB * 1024 * 1024

    def _entry(name: str) -> Optional[dict]:
        item = videos_dict.get(name)
        if not isinstance(item, dict):
            return None
        url = str(item.get("url") or "").strip()
        if not url.startswith("https://"):
            return None
        return item

    preview_entry = _entry("small") or _entry("tiny") or _entry("medium") or _entry("large")
    preview_url = str(preview_entry.get("url") or "") if preview_entry else ""

    # Prefer large (up to 1080p) only when within size cap; otherwise medium (720p) -> small -> tiny
    large = _entry("large")
    medium = _entry("medium")
    small = _entry("small")
    tiny = _entry("tiny")

    download_entry = None
    if large:
        l_size = int(large.get("size") or 0)
        l_max_dim = max(int(large.get("width") or 0), int(large.get("height") or 0))
        if l_max_dim <= 1920 and (l_size == 0 or l_size <= max_bytes):
            download_entry = large
    if download_entry is None:
        download_entry = medium or small or tiny or large

    download_url = str(download_entry.get("url") or "") if download_entry else ""
    width = int((download_entry or {}).get("width") or 0)
    height = int((download_entry or {}).get("height") or 0)

    thumb_url = ""
    for key in ("medium", "small", "large", "tiny"):
        cand = videos_dict.get(key)
        if isinstance(cand, dict):
            t = str(cand.get("thumbnail") or "").strip()
            if t.startswith("https://"):
                thumb_url = t
                break
    if not thumb_url and picture_id:
        thumb_url = f"https://i.vimeocdn.com/video/{picture_id}_640x360.jpg"

    return thumb_url, preview_url or download_url, download_url, width, height


def _matches_orientation(width: int, height: int, orientation: Optional[str]) -> bool:
    if not orientation or orientation == "all" or width <= 0 or height <= 0:
        return True
    if orientation == "portrait":
        return height > width
    if orientation == "landscape":
        return width > height
    if orientation == "square":
        return abs(width - height) <= max(64, int(max(width, height) * 0.15))
    return True


class PixabayStockVideoProvider(StockVideoProvider):
    """Pixabay Video API implementation with 24h caching, attribution, and strict secret hygiene."""

    provider_name = "pixabay"

    def __init__(self) -> None:
        self._cache: Dict[tuple, Tuple[float, StockVideoSearchResponse]] = {}
        self._max_cache_entries = 200

    @property
    def is_configured(self) -> bool:
        return bool(settings.PIXABAY_API_KEY and settings.PIXABAY_API_KEY.strip())

    def clear_cache(self) -> None:
        self._cache.clear()

    def allowed_media_hosts(self, *, allow_cdn_redirect: bool = False) -> Tuple[str, ...]:
        return _PIXABAY_REDIRECT_HOSTS if allow_cdn_redirect else _PIXABAY_INITIAL_HOSTS

    def _parse_int_header(self, headers: httpx.Headers, name: str) -> Optional[int]:
        val = headers.get(name)
        try:
            return int(val) if val is not None else None
        except ValueError:
            return None

    async def search_videos(
        self,
        *,
        query: str,
        orientation: Optional[str] = None,
        video_type: Optional[str] = None,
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

        pixabay_q = clean_query[:100]
        clean_page = max(1, min(page, 50))
        requested_per_page = max(1, min(per_page, 50))
        # Pixabay requires per_page in [3, 200]; fetch extra when client-side orientation/duration filtering is requested
        has_local_filter = bool(
            orientation in ("portrait", "landscape", "square") or min_duration or max_duration
        )
        api_per_page = max(
            3,
            min(50, requested_per_page * 3 if has_local_filter else requested_per_page),
        )
        clean_vtype = video_type if video_type in ("all", "film", "animation") else "all"

        api_key = settings.PIXABAY_API_KEY.strip()
        key_digest = hashlib.sha256(api_key.encode("utf-8")).hexdigest()[:12]
        cache_key = (
            key_digest,
            pixabay_q.lower(),
            orientation or "all",
            clean_vtype,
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
            "key": api_key,
            "q": pixabay_q,
            "video_type": clean_vtype,
            "safesearch": "true",
            "page": clean_page,
            "per_page": api_per_page,
        }

        url = settings.PIXABAY_API_BASE_URL.strip()
        try:
            async with httpx.AsyncClient(timeout=settings.PIXABAY_TIMEOUT_SECONDS) as client:
                resp = await client.get(url, params=params)
        except httpx.TimeoutException as exc:
            raise StockVideoError(
                "Pixabay API request timed out.",
                code="PIXABAY_TIMEOUT",
                status_code=504,
            ) from exc
        except httpx.RequestError as exc:
            # Never expose exception string directly since httpx may embed query parameters (?key=...)
            raise StockVideoError(
                "Could not connect to Pixabay API.",
                code="PIXABAY_CONNECTION_ERROR",
                status_code=503,
            ) from exc

        if resp.status_code in (401, 403):
            raise StockVideoError(
                "Pixabay API authentication failed. Verify PIXABAY_API_KEY in .env.",
                code="PIXABAY_AUTH_ERROR",
                status_code=502,
            )
        if resp.status_code == 429:
            raise StockVideoRateLimitError(retry_after=resp.headers.get("Retry-After"))
        if resp.status_code == 400:
            body_text = (resp.text or "")[:200]
            if "api key" in body_text.lower():
                raise StockVideoError(
                    "Pixabay API authentication failed. Verify PIXABAY_API_KEY in .env.",
                    code="PIXABAY_AUTH_ERROR",
                    status_code=502,
                )
            raise StockVideoValidationError(
                f"Pixabay rejected search parameters: {body_text or 'Invalid query'}"
            )
        if resp.status_code >= 400:
            raise StockVideoError(
                f"Pixabay API returned HTTP {resp.status_code}.",
                code="PIXABAY_UPSTREAM_ERROR",
                status_code=502,
            )

        try:
            payload = resp.json()
            if not isinstance(payload, dict) or "hits" not in payload:
                raise ValueError("Missing hits")
        except Exception as exc:
            raise StockVideoError(
                "Pixabay API returned an invalid response payload.",
                code="PIXABAY_INVALID_RESPONSE",
                status_code=502,
            ) from exc

        raw_hits = payload.get("hits") or []
        results: List[StockVideoClipItem] = []

        for hit in raw_hits:
            if not isinstance(hit, dict):
                continue
            vid_id = str(hit.get("id") or "").strip()
            if not vid_id:
                continue

            videos_obj = hit.get("videos") or {}
            picture_id = str(hit.get("picture_id") or "").strip() or None
            thumb_url, preview_url, download_url, width, height = _select_pixabay_variants(
                videos_obj, picture_id=picture_id
            )
            if not download_url:
                continue

            duration = float(max(1, int(hit.get("duration") or 5)))
            if min_duration is not None and duration < min_duration:
                continue
            if max_duration is not None and duration > max_duration:
                continue
            if not _matches_orientation(width, height, orientation):
                continue

            tags_raw = str(hit.get("tags") or "").strip()
            title = tags_raw.capitalize()[:120] if tags_raw else f"Pixabay Stock Clip #{vid_id}"
            source_url = str(hit.get("pageURL") or f"https://pixabay.com/videos/id-{vid_id}/").strip()
            author_name = str(hit.get("user") or "Pixabay Contributor").strip()
            user_id = hit.get("user_id")
            if user_id:
                author_slug = quote(author_name.replace(" ", "_"), safe="-_")
                author_url = f"https://pixabay.com/users/{author_slug}-{user_id}/"
            else:
                author_url = source_url

            results.append(
                StockVideoClipItem(
                    provider="pixabay",
                    external_id=vid_id,
                    title=title,
                    thumbnail_url=thumb_url,
                    preview_url=preview_url,
                    download_url=download_url,
                    duration=duration,
                    width=width,
                    height=height,
                    aspect_ratio=_format_aspect_ratio(width, height),
                    author_name=author_name,
                    author_url=author_url,
                    source_url=source_url,
                    attribution_text=f"Video by {author_name} on Pixabay",
                )
            )
            if len(results) >= requested_per_page:
                break

        total_hits = int(payload.get("totalHits") or payload.get("total") or len(results))
        response_obj = StockVideoSearchResponse(
            provider="pixabay",
            query=clean_query,
            page=clean_page,
            per_page=requested_per_page,
            total_results=total_hits,
            rate_limit_remaining=self._parse_int_header(resp.headers, "X-RateLimit-Remaining"),
            rate_limit_reset=self._parse_int_header(resp.headers, "X-RateLimit-Reset"),
            results=results,
        )

        # Cache valid responses per Pixabay API terms (up to 24h)
        if len(self._cache) >= self._max_cache_entries:
            oldest_key = min(self._cache.items(), key=lambda kv: kv[1][0])[0]
            self._cache.pop(oldest_key, None)
        ttl = max(60, int(settings.PIXABAY_CACHE_TTL_SECONDS))
        self._cache[cache_key] = (now + ttl, response_obj)

        return response_obj


class StockVideoService:
    """Modular stock video coordinator supporting pluggable providers (active: Pixabay)."""

    def __init__(self) -> None:
        self._providers: Dict[str, StockVideoProvider] = {
            "pixabay": PixabayStockVideoProvider(),
        }
        self.default_provider_name = "pixabay"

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
        if isinstance(provider, PixabayStockVideoProvider):
            provider.clear_cache()

    async def search_videos(
        self,
        query: str,
        orientation: Optional[str] = None,
        video_type: Optional[str] = None,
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
            video_type=video_type,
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
                        "suitable for Pixabay (e.g. 'student studying laptop', 'city night traffic', 'office coding'). "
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
                return dest_path
            finally:
                await response.aclose()


stock_video_service = StockVideoService()
