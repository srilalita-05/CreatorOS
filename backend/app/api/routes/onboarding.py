from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.memory.hindsight_service import hindsight_service
from app.models.user import User
from app.schemas.onboarding import OnboardingResponse, OnboardingUpsertRequest
from app.services.onboarding_service import get_onboarding, upsert_onboarding

router = APIRouter(prefix="/onboarding", tags=["Onboarding"])


@router.get("", response_model=OnboardingResponse)
def fetch_onboarding(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    result = get_onboarding(db, current_user)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Creator onboarding has not been completed yet.",
        )
    return result


@router.put("", response_model=OnboardingResponse)
async def save_onboarding(
    payload: OnboardingUpsertRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile_fact = (
        f"Creator '{payload.creator_name}' creates content in niche '{payload.niche}' "
        f"(sub-niches: {', '.join(payload.sub_niches) or 'general'}) for '{payload.target_audience}' "
        f"(ages {payload.audience_age_range}). Preferred language: {payload.preferred_language}; "
        f"secondary: {', '.join(payload.secondary_languages) or 'none'}. Tone: {payload.content_tone}. "
        f"Platforms: {', '.join(payload.main_platforms)} at {payload.posting_frequency}. "
        f"Formats: {', '.join(payload.preferred_formats)}. Preferred length: {payload.preferred_video_length}. "
        f"Goals: {', '.join(payload.growth_goals)}. Avoid: {', '.join(payload.topics_to_avoid) or 'none specified'}."
    )
    retain_res = await hindsight_service.retain_memory(
        db=db,
        user_id=current_user.id,
        content=profile_fact,
        context="creator_onboarding_profile",
        tags=["onboarding", "creator_profile", "preferences"],
        memory_kind="stored_fact",
        creator_name=payload.creator_name,
    )
    sync_note = (
        f"Synced to Hindsight bank {retain_res.bank_id}"
        if retain_res.hindsight_synced
        else f"Saved in DB (Hindsight {retain_res.status})"
    )
    return upsert_onboarding(db, current_user, payload, memory_sync_note=sync_note)
