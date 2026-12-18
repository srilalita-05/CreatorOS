from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import create_access_token
from app.schemas.auth import TokenResponse
from app.services.auth_service import to_user_response
from app.services.demo_service import DEMO_EMAIL, DEMO_PASSWORD, demo_login_token, seed_or_reset_demo_user

router = APIRouter(prefix="/demo", tags=["Hackathon Demo"])


@router.get("/info")
def demo_account_info():
    return {
        "demo_email": DEMO_EMAIL,
        "demo_password": DEMO_PASSWORD,
        "description": "Pre-seeded Telugu-English AI & student productivity creator workspace for live hackathon evaluation.",
    }


@router.post("/login", response_model=TokenResponse)
async def login_demo_account(db: Session = Depends(get_db)):
    return await demo_login_token(db)


@router.post("/reset", response_model=TokenResponse)
async def reset_demo_account(db: Session = Depends(get_db)):
    user = await seed_or_reset_demo_user(db, reset_existing=True)
    token = create_access_token(subject=user.id, extra_claims={"email": user.email, "is_demo": True})
    return TokenResponse(access_token=token, user=to_user_response(user))
