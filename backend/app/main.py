from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import (
    agents,
    analytics,
    audio,
    auth,
    calendar,
    content,
    dashboard,
    demo,
    health,
    memory,
    onboarding,
    stock_video,
    video,
    video_studio,
)
from app.core.config import settings
from app.core.database import Base, SessionLocal, engine
from app.core.logging_utils import configure_logging
from app.services.plan_seed import ensure_default_plans

logger = configure_logging(
    secrets=[
        settings.GEMINI_API_KEY,
        settings.GROQ_API_KEY,
        settings.HINDSIGHT_API_KEY,
        settings.JWT_SECRET_KEY,
        settings.PIXABAY_API_KEY,
    ]
)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
    Path(settings.CLIP_EXPORT_DIR).mkdir(parents=True, exist_ok=True)
    Path(settings.AUDIO_EXPORT_DIR).mkdir(parents=True, exist_ok=True)
    Path(settings.VIDEO_EXPORT_DIR).mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        ensure_default_plans(db)
    finally:
        db.close()
    logger.info("CreatorOS AI backend initialized (%s)", settings.ENVIRONMENT)
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="Memory-powered autonomous multi-agent operating system for content creators.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def safe_exception_handler(_request: Request, exc: Exception):
    logger.exception("Unhandled server exception: %s", type(exc).__name__)
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred. Check server logs for details."},
    )


API_PREFIX = "/api/v1"
app.include_router(health.router, prefix=API_PREFIX)
app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(onboarding.router, prefix=API_PREFIX)
app.include_router(dashboard.router, prefix=API_PREFIX)
app.include_router(memory.router, prefix=API_PREFIX)
app.include_router(agents.router, prefix=API_PREFIX)
app.include_router(content.router, prefix=API_PREFIX)
app.include_router(audio.router, prefix=API_PREFIX)
app.include_router(stock_video.router, prefix=API_PREFIX)
app.include_router(video.router, prefix=API_PREFIX)
app.include_router(video_studio.router, prefix=API_PREFIX)
app.include_router(calendar.router, prefix=API_PREFIX)
app.include_router(analytics.router, prefix=API_PREFIX)
app.include_router(demo.router, prefix=API_PREFIX)
