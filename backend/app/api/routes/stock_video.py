from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.rate_limit import rate_limit_dependency
from app.core.security import get_current_user
from app.models.content import ContentItem
from app.models.user import User
from app.schemas.media_production import (
    ExtractScenesRequest,
    ExtractScenesResponse,
    StockVideoSearchResponse,
)
from app.services.stock_video_service import (
    COVERR_ATTRIBUTION_CREDIT,
    COVERR_ATTRIBUTION_URL,
    StockVideoError,
    stock_video_service,
)

router = APIRouter(prefix="/stock-videos", tags=["Stock Video Search (Coverr)"])

_media_limit = rate_limit_dependency("media_stock", lambda: settings.RATE_LIMIT_MEDIA_PER_MINUTE)


@router.get("/capabilities")
def stock_video_capabilities(_current_user: User = Depends(get_current_user)):
    return {
        "provider": stock_video_service.default_provider_name,
        "configured": stock_video_service.is_configured,
        "max_clip_mb": settings.MAX_STOCK_CLIP_MB,
        "attribution_required": True,
        "attribution_credit": COVERR_ATTRIBUTION_CREDIT,
        "attribution_url": COVERR_ATTRIBUTION_URL,
    }


@router.get("/search", response_model=StockVideoSearchResponse, dependencies=[Depends(_media_limit)])
async def search_stock_videos(
    query: str = Query(..., min_length=1, max_length=200),
    orientation: Optional[str] = Query(default=None),
    sort: Optional[str] = Query(default=None),
    page: int = Query(default=1, ge=1, le=50),
    per_page: int = Query(default=12, ge=1, le=30),
    min_duration: Optional[int] = Query(default=None, ge=1),
    max_duration: Optional[int] = Query(default=None, ge=1),
    provider: Optional[str] = Query(default=None),
    _current_user: User = Depends(get_current_user),
):
    try:
        return await stock_video_service.search_videos(
            query=query,
            orientation=orientation,
            sort=sort,
            page=page,
            per_page=per_page,
            min_duration=min_duration,
            max_duration=max_duration,
            provider_name=provider,
        )
    except StockVideoError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc


@router.post("/extract-scenes", response_model=ExtractScenesResponse, dependencies=[Depends(_media_limit)])
async def extract_script_scenes(
    payload: ExtractScenesRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    script_text = (payload.script_text or "").strip()
    if not script_text and payload.content_item_id is not None:
        item = db.scalar(
            select(ContentItem).where(
                ContentItem.id == payload.content_item_id,
                ContentItem.user_id == current_user.id,
            )
        )
        if not item:
            raise HTTPException(status_code=404, detail="Content item not found.")
        script_text = "\n\n".join(
            p.strip() for p in (item.hook, item.body, item.cta) if p and p.strip()
        )

    if not script_text:
        raise HTTPException(
            status_code=400,
            detail="Provide script_text or a valid content_item_id to extract scene queries.",
        )

    try:
        return await stock_video_service.extract_scenes_from_script(
            script_text=script_text,
            max_scenes=payload.max_scenes,
            use_ai=payload.use_ai,
        )
    except StockVideoError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
