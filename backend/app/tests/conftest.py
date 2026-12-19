import os
from pathlib import Path
from typing import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings
from app.core.database import Base, get_db
from app.core.rate_limit import rate_limiter
from app.main import app
from app.services.plan_seed import ensure_default_plans


@pytest.fixture(scope="function")
def db_session(tmp_path: Path, monkeypatch) -> Generator[Session, None, None]:
    monkeypatch.setattr(settings, "UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setattr(settings, "CLIP_EXPORT_DIR", str(tmp_path / "clips"))
    monkeypatch.setattr(settings, "AUDIO_EXPORT_DIR", str(tmp_path / "audio"))
    monkeypatch.setattr(settings, "VIDEO_EXPORT_DIR", str(tmp_path / "assembled"))
    monkeypatch.setattr(settings, "EVENT_MEDIA_DIR", str(tmp_path / "event_media"))
    monkeypatch.setattr(settings, "KEYFRAME_DIR", str(tmp_path / "keyframes"))
    monkeypatch.setattr(settings, "EVENT_VIDEO_EXPORT_DIR", str(tmp_path / "event_reels"))
    db_path = tmp_path / "test_creatoros.db"
    engine = create_engine(
        f"sqlite:///{db_path.as_posix()}",
        connect_args={"check_same_thread": False},
        future=True,
    )

    @event.listens_for(engine, "connect")
    def _pragma(conn, _rec):
        cur = conn.cursor()
        cur.execute("PRAGMA foreign_keys=ON")
        cur.close()

    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)
    session = TestingSessionLocal()
    ensure_default_plans(session)
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture(scope="function")
def client(db_session: Session) -> Generator[TestClient, None, None]:
    rate_limiter.reset()

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
