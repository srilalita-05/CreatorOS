from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.rate_limit import rate_limit_dependency
from app.core.security import bearer_scheme, decode_access_token, get_current_user
from app.models.user import RevokedToken, User
from app.schemas.auth import (
    LogoutResponse,
    TokenResponse,
    UserLoginRequest,
    UserRegisterRequest,
    UserResponse,
)
from app.services.auth_service import authenticate_user, register_user, to_user_response

router = APIRouter(prefix="/auth", tags=["Authentication"])

_auth_rate_limit = rate_limit_dependency(
    "auth", lambda: settings.RATE_LIMIT_AUTH_PER_MINUTE
)


@router.post("/register", response_model=TokenResponse, status_code=201, dependencies=[Depends(_auth_rate_limit)])
def register(payload: UserRegisterRequest, db: Session = Depends(get_db)):
    return register_user(db, payload)


@router.post("/login", response_model=TokenResponse, dependencies=[Depends(_auth_rate_limit)])
def login(payload: UserLoginRequest, db: Session = Depends(get_db)):
    return authenticate_user(db, payload)


@router.post("/logout", response_model=LogoutResponse)
def logout(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    _current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Revoke the presented JWT so it cannot be reused before its expiry.
    try:
        payload = decode_access_token(credentials.credentials)
        jti = payload.get("jti")
        exp = payload.get("exp")
        if jti and exp:
            existing = db.scalar(select(RevokedToken).where(RevokedToken.jti == str(jti)))
            if not existing:
                db.add(
                    RevokedToken(
                        jti=str(jti),
                        expires_at=datetime.fromtimestamp(int(exp), tz=timezone.utc),
                    )
                )
                db.query(RevokedToken).filter(
                    RevokedToken.expires_at < datetime.now(timezone.utc)
                ).delete(synchronize_session=False)
                db.commit()
    except Exception:
        db.rollback()
    return LogoutResponse(message="Logged out successfully.")


@router.get("/me", response_model=UserResponse)
def me(current_user: User = Depends(get_current_user)):
    return to_user_response(current_user)
