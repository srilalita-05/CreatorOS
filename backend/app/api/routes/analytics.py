from collections import Counter
from typing import Dict, List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.rate_limit import rate_limit_dependency
from app.core.security import get_current_user
from app.models.analytics import AnalyticsRecord, ContentSchedule
from app.models.content import ContentFeedback, ContentItem
from app.models.user import User
from app.schemas.calendar_analytics import (
    AnalyticsRecordResponse,
    CreateAnalyticsRecordRequest,
    LearningTriggerRequest,
)
from app.workflows.orchestrator import orchestrator

router = APIRouter(prefix="/analytics", tags=["Analytics & Learning"])

_ai_limit = rate_limit_dependency("ai_analytics", lambda: settings.RATE_LIMIT_AI_PER_MINUTE)


@router.get("/overview")
def analytics_overview(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    content_items = db.scalars(
        select(ContentItem).where(ContentItem.user_id == current_user.id)
    ).all()
    schedules = db.scalars(
        select(ContentSchedule).where(ContentSchedule.user_id == current_user.id)
    ).all()
    records = db.scalars(
        select(AnalyticsRecord)
        .where(AnalyticsRecord.user_id == current_user.id)
        .order_by(AnalyticsRecord.recorded_date.asc())
    ).all()
    feedbacks = db.scalars(
        select(ContentFeedback)
        .where(ContentFeedback.user_id == current_user.id)
        .order_by(ContentFeedback.created_at.asc())
    ).all()

    real_records = [r for r in records if not r.is_sample_demo]
    sample_records = [r for r in records if r.is_sample_demo]

    platform_counts = Counter(c.platform for c in content_items)
    format_counts = Counter(c.content_type for c in content_items)
    published_verified_count = sum(
        1 for c in content_items if c.status == "published_verified"
    )

    total_views = sum(r.views for r in records)
    total_likes = sum(r.likes for r in records)
    total_saves = sum(r.saves for r in records)
    total_shares = sum(r.shares for r in records)

    if real_records and not sample_records:
        data_label = "Real Creator Metrics (DB)"
    elif real_records and sample_records:
        data_label = "Mixed: Real Creator Metrics + Labeled Sample Demo Data"
    elif sample_records:
        data_label = "Sample Demo Analytics (For Presentation Only — Not Live Social API Data)"
    else:
        data_label = "No Performance Metrics Logged Yet"

    return {
        "counts": {
            "content_created": len(content_items),
            "content_approved": sum(1 for c in content_items if c.status == "approved"),
            "content_scheduled": len(schedules),
            "published_verified": published_verified_count,
        },
        "engagement_totals": {
            "views": total_views,
            "likes": total_likes,
            "saves": total_saves,
            "shares": total_shares,
        },
        "data_integrity": {
            "data_source_label": data_label,
            "has_sample_demo_data": len(sample_records) > 0,
            "real_records_count": len(real_records),
            "sample_demo_records_count": len(sample_records),
        },
        "platform_distribution": [
            {"name": k, "count": v} for k, v in platform_counts.items()
        ],
        "format_distribution": [
            {"name": k, "count": v} for k, v in format_counts.items()
        ],
        "performance_trends": [
            {
                "id": r.id,
                "date": r.recorded_date.strftime("%Y-%m-%d"),
                "platform": r.platform,
                "format": r.content_format,
                "views": r.views,
                "likes": r.likes,
                "saves": r.saves,
                "shares": r.shares,
                "is_sample_demo": r.is_sample_demo,
            }
            for r in records
        ],
        "feedback_patterns": [
            {
                "id": f.id,
                "rating": f.rating,
                "verdict": f.verdict,
                "lesson": f.learned_lesson,
                "retained_in_memory": f.retained_in_memory,
                "created_at": f.created_at.isoformat(),
            }
            for f in feedbacks
        ],
        "records": [AnalyticsRecordResponse.model_validate(r) for r in records],
    }


@router.post("/records", response_model=AnalyticsRecordResponse, status_code=201)
def add_real_analytics_record(
    payload: CreateAnalyticsRecordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.content_item_id is not None:
        item = db.scalar(
            select(ContentItem).where(
                ContentItem.id == payload.content_item_id,
                ContentItem.user_id == current_user.id,
            )
        )
        if not item:
            raise HTTPException(status_code=404, detail="Content item not found.")

    rec = AnalyticsRecord(
        user_id=current_user.id,
        content_item_id=payload.content_item_id,
        platform=payload.platform,
        content_format=payload.content_format,
        views=payload.views,
        likes=payload.likes,
        comments=payload.comments,
        shares=payload.shares,
        saves=payload.saves,
        watch_time_seconds=payload.watch_time_seconds,
        ctr_percent=payload.ctr_percent,
        is_sample_demo=False,
        notes=payload.notes,
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return AnalyticsRecordResponse.model_validate(rec)


@router.post("/learn", dependencies=[Depends(_ai_limit)])
async def run_performance_learning(
    payload: LearningTriggerRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    run = await orchestrator.execute_workflow(
        db=db,
        user=current_user,
        workflow_type="performance_learning",
        request_text=payload.question,
        allow_preview_fallback=payload.allow_preview_fallback,
    )
    if run.status == "failed":
        raise HTTPException(
            status_code=run.error_status_code or (503 if "GEMINI_API_KEY" in run.error_message else 502),
            detail=run.error_message,
        )
    return {
        "learning_insights": run.final_output_json.get("PerformanceLearningAgent", {}),
        "updated_strategy": run.final_output_json.get("ContentStrategyAgent", {}),
        "agent_run": run,
    }
