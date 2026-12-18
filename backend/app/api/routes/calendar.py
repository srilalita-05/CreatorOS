from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.analytics import ContentSchedule
from app.models.content import ContentItem
from app.models.creator import CreatorPreference
from app.models.user import User
from app.schemas.calendar_analytics import (
    CreateScheduleRequest,
    ScheduleResponse,
    UpdateScheduleRequest,
)

router = APIRouter(prefix="/calendar", tags=["Smart Content Calendar"])


@router.get("")
def list_schedule(
    start: Optional[datetime] = Query(default=None),
    end: Optional[datetime] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    stmt = select(ContentSchedule).where(ContentSchedule.user_id == current_user.id)
    if start:
        stmt = stmt.where(ContentSchedule.scheduled_for >= start)
    if end:
        stmt = stmt.where(ContentSchedule.scheduled_for <= end)
    items = db.scalars(stmt.order_by(ContentSchedule.scheduled_for.asc())).all()
    prefs = db.scalar(select(CreatorPreference).where(CreatorPreference.user_id == current_user.id))
    return {
        "items": [ScheduleResponse.model_validate(i) for i in items],
        "recommended_posting_frequency": prefs.posting_frequency if prefs else "3x per week",
        "external_publishing_connected": False,
        "external_publishing_note": (
            "Scheduling in CreatorOS manages your internal plan ('planned' / 'scheduled_internal'). "
            "External social platform OAuth publishing is not connected."
        ),
    }


@router.post("", response_model=ScheduleResponse, status_code=201)
def create_schedule_entry(
    payload: CreateScheduleRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.lifecycle_status in ("submitted_external", "published_verified"):
        raise HTTPException(
            status_code=400,
            detail=(
                "External social publishing is not connected. Use 'planned' or 'scheduled_internal' "
                "until a verified external platform integration is configured."
            ),
        )
    if payload.content_item_id is not None:
        content = db.scalar(
            select(ContentItem).where(
                ContentItem.id == payload.content_item_id,
                ContentItem.user_id == current_user.id,
            )
        )
        if not content:
            raise HTTPException(status_code=404, detail="Referenced content item not found.")

    entry = ContentSchedule(
        user_id=current_user.id,
        content_item_id=payload.content_item_id,
        title=payload.title,
        platform=payload.platform,
        scheduled_for=payload.scheduled_for,
        lifecycle_status=payload.lifecycle_status,
        notes=payload.notes,
        is_demo=False,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return ScheduleResponse.model_validate(entry)


@router.patch("/{schedule_id}", response_model=ScheduleResponse)
def update_schedule_entry(
    schedule_id: int,
    payload: UpdateScheduleRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    entry = db.scalar(
        select(ContentSchedule).where(
            ContentSchedule.id == schedule_id, ContentSchedule.user_id == current_user.id
        )
    )
    if not entry:
        raise HTTPException(status_code=404, detail="Calendar entry not found.")

    if payload.lifecycle_status in ("submitted_external", "published_verified"):
        raise HTTPException(
            status_code=400,
            detail="Cannot mark external publication without a verified platform API response.",
        )

    if payload.title is not None:
        entry.title = payload.title
    if payload.platform is not None:
        entry.platform = payload.platform
    if payload.scheduled_for is not None:
        entry.scheduled_for = payload.scheduled_for
    if payload.lifecycle_status is not None:
        entry.lifecycle_status = payload.lifecycle_status
    if payload.notes is not None:
        entry.notes = payload.notes

    db.commit()
    db.refresh(entry)
    return ScheduleResponse.model_validate(entry)


@router.delete("/{schedule_id}")
def delete_schedule_entry(
    schedule_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    entry = db.scalar(
        select(ContentSchedule).where(
            ContentSchedule.id == schedule_id, ContentSchedule.user_id == current_user.id
        )
    )
    if not entry:
        raise HTTPException(status_code=404, detail="Calendar entry not found.")
    db.delete(entry)
    db.commit()
    return {"deleted": True, "id": schedule_id}
