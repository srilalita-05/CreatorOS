from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.creator import CreatorPreference, CreatorProfile, SocialAccount
from app.models.user import User
from app.schemas.onboarding import (
    OnboardingResponse,
    OnboardingUpsertRequest,
    SocialAccountResponse,
)


def get_onboarding(db: Session, user: User) -> Optional[OnboardingResponse]:
    profile = db.scalar(select(CreatorProfile).where(CreatorProfile.user_id == user.id))
    prefs = db.scalar(select(CreatorPreference).where(CreatorPreference.user_id == user.id))
    if not profile or not prefs:
        return None
    accounts = db.scalars(
        select(SocialAccount).where(SocialAccount.user_id == user.id)
    ).all()
    return OnboardingResponse(
        onboarding_completed=user.onboarding_completed,
        creator_name=profile.creator_name,
        niche=profile.niche,
        sub_niches=profile.sub_niches or [],
        target_audience=profile.target_audience,
        audience_age_range=profile.audience_age_range,
        preferred_language=prefs.preferred_language,
        secondary_languages=prefs.secondary_languages or [],
        content_tone=prefs.content_tone,
        preferred_formats=prefs.preferred_formats or [],
        main_platforms=prefs.main_platforms or [],
        posting_frequency=prefs.posting_frequency,
        growth_goals=prefs.growth_goals or [],
        experience_level=profile.experience_level,
        topics_to_avoid=prefs.topics_to_avoid or [],
        inspiration_accounts=prefs.inspiration_accounts or [],
        preferred_video_length=prefs.preferred_video_length,
        bio_summary=profile.bio_summary,
        social_accounts=[SocialAccountResponse.model_validate(a) for a in accounts],
        updated_at=prefs.updated_at,
    )


def upsert_onboarding(
    db: Session,
    user: User,
    payload: OnboardingUpsertRequest,
    memory_sync_note: Optional[str] = None,
) -> OnboardingResponse:
    profile = db.scalar(select(CreatorProfile).where(CreatorProfile.user_id == user.id))
    if not profile:
        profile = CreatorProfile(
            user_id=user.id,
            creator_name=payload.creator_name.strip(),
            niche=payload.niche.strip(),
            sub_niches=payload.sub_niches,
            target_audience=payload.target_audience.strip(),
            audience_age_range=payload.audience_age_range.strip(),
            experience_level=payload.experience_level.strip(),
            bio_summary=payload.bio_summary.strip(),
        )
        db.add(profile)
    else:
        profile.creator_name = payload.creator_name.strip()
        profile.niche = payload.niche.strip()
        profile.sub_niches = payload.sub_niches
        profile.target_audience = payload.target_audience.strip()
        profile.audience_age_range = payload.audience_age_range.strip()
        profile.experience_level = payload.experience_level.strip()
        profile.bio_summary = payload.bio_summary.strip()

    prefs = db.scalar(select(CreatorPreference).where(CreatorPreference.user_id == user.id))
    if not prefs:
        prefs = CreatorPreference(
            user_id=user.id,
            preferred_language=payload.preferred_language.strip(),
            secondary_languages=payload.secondary_languages,
            content_tone=payload.content_tone.strip(),
            preferred_formats=payload.preferred_formats,
            main_platforms=payload.main_platforms,
            posting_frequency=payload.posting_frequency.strip(),
            growth_goals=payload.growth_goals,
            topics_to_avoid=payload.topics_to_avoid,
            inspiration_accounts=payload.inspiration_accounts,
            preferred_video_length=payload.preferred_video_length.strip(),
        )
        db.add(prefs)
    else:
        prefs.preferred_language = payload.preferred_language.strip()
        prefs.secondary_languages = payload.secondary_languages
        prefs.content_tone = payload.content_tone.strip()
        prefs.preferred_formats = payload.preferred_formats
        prefs.main_platforms = payload.main_platforms
        prefs.posting_frequency = payload.posting_frequency.strip()
        prefs.growth_goals = payload.growth_goals
        prefs.topics_to_avoid = payload.topics_to_avoid
        prefs.inspiration_accounts = payload.inspiration_accounts
        prefs.preferred_video_length = payload.preferred_video_length.strip()

    # Sync SocialAccounts cleanly
    existing_accounts = db.scalars(
        select(SocialAccount).where(SocialAccount.user_id == user.id)
    ).all()
    by_platform = {acc.platform.lower(): acc for acc in existing_accounts}
    handle_map = {s.platform.lower(): s.handle.strip() for s in payload.social_handles}

    for idx, plat in enumerate(payload.main_platforms):
        key = plat.strip().lower()
        if not key:
            continue
        if key in by_platform:
            acc = by_platform[key]
            if key in handle_map:
                acc.handle = handle_map[key]
            acc.is_primary = idx == 0
        else:
            db.add(
                SocialAccount(
                    user_id=user.id,
                    platform=plat.strip(),
                    handle=handle_map.get(key, ""),
                    connection_status="planned_only",
                    is_primary=idx == 0,
                )
            )

    user.onboarding_completed = True
    db.commit()
    db.refresh(user)
    res = get_onboarding(db, user)
    assert res is not None
    res.memory_sync_status = memory_sync_note
    return res
