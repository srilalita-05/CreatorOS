from sqlalchemy import text
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.memory.hindsight_service import hindsight_service
from app.services.dashboard_service import is_ffmpeg_available

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("")
async def health_check(db: Session = Depends(get_db)):
    db_ok = False
    try:
        db.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        db_ok = False

    hs_health = await hindsight_service.check_health()

    return {
        "status": "ok" if db_ok else "degraded",
        "app_name": settings.APP_NAME,
        "database_connected": db_ok,
        "database_dialect": "postgresql" if "postgres" in settings.DATABASE_URL else "sqlite",
        "gemini_configured": bool(settings.GEMINI_API_KEY.strip()),
        "gemini_model": settings.GEMINI_MODEL,
        "groq_whisper_configured": bool(settings.GROQ_API_KEY.strip()),
        "groq_whisper_model": settings.GROQ_WHISPER_MODEL,
        "hindsight_configured": hs_health.configured,
        "hindsight_connected": hs_health.connected,
        "hindsight_url": hs_health.api_url,
        "hindsight_message": hs_health.message,
        "ffmpeg_available": is_ffmpeg_available(),
        "edge_tts_available": True,
        "pixabay_configured": bool(settings.PIXABAY_API_KEY.strip()),
    }
