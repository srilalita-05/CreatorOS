from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import SubscriptionPlan


DEFAULT_PLANS = [
    {
        "slug": "free",
        "name": "Creator Free",
        "monthly_price_usd": 0,
        "monthly_ai_runs_limit": 150,
        "monthly_video_minutes_limit": 45,
        "features_json": {
            "hindsight_memory": True,
            "multi_agent_studio": True,
            "video_intelligence": True,
        },
    },
    {
        "slug": "creator_pro",
        "name": "Creator Pro",
        "monthly_price_usd": 29,
        "monthly_ai_runs_limit": 1500,
        "monthly_video_minutes_limit": 300,
        "features_json": {
            "hindsight_memory": True,
            "multi_agent_studio": True,
            "video_intelligence": True,
            "priority_models": True,
        },
    },
    {
        "slug": "studio",
        "name": "Creator Studio Team",
        "monthly_price_usd": 79,
        "monthly_ai_runs_limit": 5000,
        "monthly_video_minutes_limit": 1200,
        "features_json": {
            "hindsight_memory": True,
            "multi_agent_studio": True,
            "video_intelligence": True,
            "team_collaboration": True,
        },
    },
]


def ensure_default_plans(db: Session) -> SubscriptionPlan:
    existing = db.scalars(select(SubscriptionPlan)).all()
    by_slug = {p.slug: p for p in existing}
    created_any = False
    for spec in DEFAULT_PLANS:
        if spec["slug"] not in by_slug:
            plan = SubscriptionPlan(**spec)
            db.add(plan)
            created_any = True
    if created_any:
        db.commit()
    free_plan = db.scalar(select(SubscriptionPlan).where(SubscriptionPlan.slug == "free"))
    assert free_plan is not None
    return free_plan
