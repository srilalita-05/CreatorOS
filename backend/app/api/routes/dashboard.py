from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.memory.hindsight_service import hindsight_service
from app.models.user import User
from app.schemas.dashboard import DashboardOverviewResponse
from app.services.dashboard_service import get_dashboard_overview

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("", response_model=DashboardOverviewResponse)
async def dashboard_overview(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    health = await hindsight_service.check_health()
    return get_dashboard_overview(
        db,
        current_user,
        hindsight_connected=health.connected,
        hindsight_hint=health.message,
    )
