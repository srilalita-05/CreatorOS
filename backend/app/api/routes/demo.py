from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.rate_limit import rate_limit_dependency
from app.core.security import create_access_token, get_current_user
from app.models.user import User
from app.schemas.auth import TokenResponse
from app.services.auth_service import to_user_response
from app.services.demo_service import DEMO_EMAIL, demo_login_token, seed_or_reset_demo_user

router = APIRouter(prefix="/demo", tags=["Hackathon Demo"])

_demo_limit = rate_limit_dependency("demo", lambda: settings.RATE_LIMIT_AUTH_PER_MINUTE)


@router.get("/info")
def demo_account_info():
    return {
        "demo_email": DEMO_EMAIL,
        "description": "Pre-seeded Telugu-English AI & student productivity creator workspace for live hackathon evaluation.",
    }


@router.post("/login", response_model=TokenResponse, dependencies=[Depends(_demo_limit)])
async def login_demo_account(db: Session = Depends(get_db)):
    return await demo_login_token(db)


@router.post("/reset", response_model=TokenResponse, dependencies=[Depends(_demo_limit)])
async def reset_demo_account(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not current_user.is_demo:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the demo account can reset the demo workspace.",
        )
    user = await seed_or_reset_demo_user(db, reset_existing=True)
    token = create_access_token(subject=user.id, extra_claims={"email": user.email, "is_demo": True})
    return TokenResponse(access_token=token, user=to_user_response(user))
