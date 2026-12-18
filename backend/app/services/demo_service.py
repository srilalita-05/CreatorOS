from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password
from app.memory.hindsight_service import hindsight_service
from app.models.agent_memory import AgentMessage, AgentRun, MemoryEvent
from app.models.analytics import AnalyticsRecord, ContentSchedule, UsageRecord
from app.models.content import ContentFeedback, ContentIdea, ContentItem, ContentVersion
from app.models.creator import CreatorPreference, CreatorProfile, SocialAccount
from app.models.user import User
from app.models.video import UploadedVideo, VideoClip, VideoTranscript
from app.schemas.auth import TokenResponse
from app.services.auth_service import to_user_response
from app.services.plan_seed import ensure_default_plans

DEMO_EMAIL = "demo@creatoros.ai"
DEMO_PASSWORD = "DemoCreator123!"


async def seed_or_reset_demo_user(db: Session, reset_existing: bool = False) -> User:
    free_plan = ensure_default_plans(db)
    existing = db.scalar(select(User).where(User.email == DEMO_EMAIL))

    if existing and reset_existing:
        await hindsight_service.clear_user_memories(db, existing.id)
        # Clear dependent rows safely via cascading user deletion & recreation
        db.delete(existing)
        db.commit()
        existing = None

    if existing:
        return existing

    demo_user = User(
        email=DEMO_EMAIL,
        full_name="Kiran Rao (Demo Creator)",
        hashed_password=hash_password(DEMO_PASSWORD),
        is_active=True,
        is_demo=True,
        onboarding_completed=True,
        plan_id=free_plan.id,
    )
    db.add(demo_user)
    db.flush()

    db.add(
        CreatorProfile(
            user_id=demo_user.id,
            creator_name="TechWithKiran",
            niche="AI Tools & Student Productivity",
            sub_niches=["College Study Workflows", "Coding Shortcuts", "Practical AI"],
            target_audience="Indian college students & early-career developers",
            audience_age_range="18-24",
            experience_level="intermediate",
            bio_summary="Practical AI creator breaking down real workflows in conversational Telugu-English.",
        )
    )
    db.add(
        CreatorPreference(
            user_id=demo_user.id,
            preferred_language="Telugu-English",
            secondary_languages=["English", "Telugu"],
            content_tone="Energetic, relatable, zero-jargon, practical",
            preferred_formats=["Short Reels / Shorts", "YouTube Tutorials", "LinkedIn Carousels & Posts"],
            main_platforms=["Instagram", "YouTube", "LinkedIn", "X"],
            posting_frequency="4x per week",
            growth_goals=["Grow to 50k student followers", "Increase Reel saves & shares"],
            topics_to_avoid=["Crypto speculation", "Overly theoretical academic jargon"],
            inspiration_accounts=["@fireship", "@aliabdaal"],
            preferred_video_length="45-60 seconds",
        )
    )
    db.add_all(
        [
            SocialAccount(
                user_id=demo_user.id,
                platform="Instagram",
                handle="@techwithkiran",
                connection_status="planned_only",
                is_primary=True,
            ),
            SocialAccount(
                user_id=demo_user.id,
                platform="YouTube",
                handle="TechWithKiran",
                connection_status="planned_only",
                is_primary=False,
            ),
            SocialAccount(
                user_id=demo_user.id,
                platform="LinkedIn",
                handle="kiran-rao-ai",
                connection_status="planned_only",
                is_primary=False,
            ),
        ]
    )

    idea1 = ContentIdea(
        user_id=demo_user.id,
        title="3 Free AI Prompts for BTech Lab Viva & Exam Prep (Telugu-English)",
        angle="Live campus workflow instead of generic theory",
        platform="Instagram",
        suggested_format="45s Reel",
        relevance_explanation="Matches creator's Telugu-English style and student exam-season focus.",
        source_label="ai_generated_suggestions",
        memory_used_summary="Adapted from prior preference for Telugu-English practical student examples.",
        status="accepted",
        is_demo=True,
    )
    idea2 = ContentIdea(
        user_id=demo_user.id,
        title="How to Turn a 40-Minute Lecture Video into Flashcards in 2 Minutes",
        angle="Step-by-step screen recording demo",
        platform="YouTube",
        suggested_format="YouTube Short + Outline",
        relevance_explanation="High save-rate utility content for 18-24 college learners.",
        source_label="ai_generated_suggestions",
        memory_used_summary="Avoids heavy transformer jargon per prior feedback.",
        status="suggested",
        is_demo=True,
    )
    db.add_all([idea1, idea2])
    db.flush()

    item1 = ContentItem(
        user_id=demo_user.id,
        idea_id=idea1.id,
        title="3 Free AI Prompts for Lab Viva Prep (Telugu-English)",
        topic="AI Prompts for College Students",
        platform="Instagram",
        content_type="reel_script",
        language="Telugu-English",
        tone="Energetic & practical",
        hook="Bro, repu lab viva undi kani 60 pages record chadavaleda? Ee 3 AI prompts 10 mins lo ready chestayi!",
        body=(
            "[0:00-0:05 Hook] Relatable campus panic moment — zero tech jargon.\n"
            "[0:05-0:25 Demo 1] Upload your lab manual PDF -> Ask: 'Generate 10 likely viva questions with 2-line simple answers.'\n"
            "[0:25-0:42 Demo 2] Ask for tricky follow-up questions professors ask.\n"
            "[0:42-0:55 Outro] Quick confidence check."
        ),
        cta="Save this Reel before exams & comment 'VIVA' for the prompt doc!",
        hashtags=["#TeluguTech", "#BTechStudents", "#AIProductivity"],
        status="approved",
        contributing_agents=["CreatorIntelligenceAgent", "ScriptWriterAgent", "BrandVoiceAgent"],
        memory_used_summary="Demo sample seeded with Telugu-English student preference",
        generation_source="manual",
        is_demo=True,
    )
    item2 = ContentItem(
        user_id=demo_user.id,
        title="Why College Students Should Build 1 Real Automation Instead of Watching 20 Tutorials",
        topic="Practical AI Learning",
        platform="LinkedIn",
        content_type="linkedin_post",
        language="English",
        tone="Clear & actionable",
        hook="Most students get stuck in tutorial loops. Building one tiny workflow teaches 10x more.",
        body=(
            "1. Pick one weekly annoyance (organizing lecture notes).\n"
            "2. Timebox a 45-minute prototype.\n"
            "3. Document what broke and share the lesson publicly."
        ),
        cta="What workflow are you automating this week?",
        hashtags=["#StudentBuilders", "#AppliedAI"],
        status="draft",
        contributing_agents=["PlatformAdaptationAgent", "BrandVoiceAgent"],
        memory_used_summary="Demo sample tailored for LinkedIn audience",
        generation_source="manual",
        is_demo=True,
    )
    db.add_all([item1, item2])
    db.flush()

    db.add_all(
        [
            ContentVersion(
                user_id=demo_user.id,
                content_item_id=item1.id,
                version_number=1,
                title=item1.title,
                hook=item1.hook,
                body=item1.body,
                cta=item1.cta,
                change_summary="Initial demo seed draft",
                created_by_agent="ScriptWriterAgent",
            ),
            ContentVersion(
                user_id=demo_user.id,
                content_item_id=item2.id,
                version_number=1,
                title=item2.title,
                hook=item2.hook,
                body=item2.body,
                cta=item2.cta,
                change_summary="Initial LinkedIn adaptation",
                created_by_agent="PlatformAdaptationAgent",
            ),
        ]
    )

    db.add(
        ContentFeedback(
            user_id=demo_user.id,
            content_item_id=item1.id,
            rating=5,
            verdict="accepted",
            what_worked="Natural Telugu-English opening hook and concrete campus exam scenario.",
            what_to_improve="",
            directive_text="Always keep hooks under 5 seconds and use college student examples.",
            learned_lesson="Keep hooks under 5s in Telugu-English with practical college-student examples.",
            retained_in_memory=False,
            memory_status_note="Seeded demo feedback (syncs to Hindsight when server is running)",
        )
    )

    now = datetime.now(timezone.utc)
    db.add_all(
        [
            ContentSchedule(
                user_id=demo_user.id,
                content_item_id=item1.id,
                title=item1.title,
                platform="Instagram",
                scheduled_for=now + timedelta(days=1),
                lifecycle_status="scheduled_internal",
                notes="Demo scheduled Reel (internal plan only)",
                is_demo=True,
            ),
            ContentSchedule(
                user_id=demo_user.id,
                content_item_id=item2.id,
                title=item2.title,
                platform="LinkedIn",
                scheduled_for=now + timedelta(days=3),
                lifecycle_status="planned",
                notes="Demo planned LinkedIn post",
                is_demo=True,
            ),
        ]
    )

    # Clearly labeled sample demo analytics
    for day_offset, views, likes, saves, shares, plat, fmt in [
        (-12, 4200, 310, 195, 48, "Instagram", "Reel"),
        (-8, 6900, 520, 410, 92, "Instagram", "Reel"),
        (-4, 2100, 140, 88, 25, "LinkedIn", "Post"),
        (-1, 8800, 740, 620, 145, "YouTube", "Shorts"),
    ]:
        db.add(
            AnalyticsRecord(
                user_id=demo_user.id,
                content_item_id=item1.id,
                platform=plat,
                content_format=fmt,
                views=views,
                likes=likes,
                comments=int(likes * 0.12),
                shares=shares,
                saves=saves,
                watch_time_seconds=38.5,
                ctr_percent=4.8,
                recorded_date=now + timedelta(days=day_offset),
                is_sample_demo=True,
                notes="Sample demo metric for hackathon presentation",
            )
        )

    # Sample Video Transcript & Grounded Clips
    demo_video = UploadedVideo(
        user_id=demo_user.id,
        title="Campus AI Productivity Workshop (Sample Timestamped Transcript)",
        original_filename="demo_workshop_transcript.json",
        safe_filename="demo_workshop_transcript.json",
        file_path="",
        mime_type="application/json",
        size_bytes=840,
        duration_seconds=95.0,
        processing_status="analyzed",
        pipeline_notes="Demo transcript with verified timestamps for Video Intelligence showcase.",
    )
    db.add(demo_video)
    db.flush()
    demo_segments = [
        {"start": 0.0, "end": 18.5, "text": "Most college students spend three hours rereading slides before internals."},
        {"start": 18.5, "end": 44.0, "text": "Instead, split each chapter into five active-recall questions using a structured prompt."},
        {"start": 44.0, "end": 72.0, "text": "Always ask for one real-world analogy and one common exam trap per concept."},
        {"start": 72.0, "end": 95.0, "text": "In 15 minutes you have a clean revision sheet you can quiz yourself on with friends."},
    ]
    db.add(
        VideoTranscript(
            user_id=demo_user.id,
            video_id=demo_video.id,
            language="en",
            full_text=" ".join(s["text"] for s in demo_segments),
            segments_json=demo_segments,
            transcription_source="user_provided_transcript",
        )
    )
    db.add(
        VideoClip(
            user_id=demo_user.id,
            video_id=demo_video.id,
            title="Active-Recall Exam Hack (18.5s - 72.0s)",
            start_seconds=18.5,
            end_seconds=72.0,
            transcript_excerpt="Instead, split each chapter into five active-recall questions... one common exam trap per concept.",
            reason_selected="Clear problem-solution arc with high save potential for students.",
            hook="Stop rereading slides for 3 hours — try this 15-minute AI active-recall method!",
            caption="Save this exam workflow and tag a classmate. #StudyTips #AIForStudents",
            platform="Instagram Reels",
            export_status="suggested",
        )
    )

    demo_run = AgentRun(
        user_id=demo_user.id,
        workflow_type="idea_discovery",
        request_text="Recommend student-friendly Telugu-English Reel topics",
        status="completed",
        selected_agents=["CreatorIntelligenceAgent", "ResearchTrendAgent", "ContentStrategyAgent"],
        input_summary="Demo seeded orchestration run",
        output_summary="Generated 2 student productivity ideas aligned with creator preferences.",
        memory_operations=[{"operation": "recall", "summary": "Demo profile preferences"}],
        memory_used_summary="Grounded from TechWithKiran onboarding profile & feedback.",
        total_duration_ms=420,
        final_output_json={"note": "Sample seeded agent run"},
        completed_at=now,
    )
    db.add(demo_run)
    db.flush()
    db.add(
        AgentMessage(
            user_id=demo_user.id,
            agent_run_id=demo_run.id,
            step_order=1,
            agent_name="CreatorIntelligenceAgent",
            task_id=f"run_{demo_run.id}_step_1",
            status="completed",
            input_summary="Analyze demo creator profile",
            output_summary="Confirmed Telugu-English student productivity niche",
            structured_output={"content_style": "Conversational Telugu-English"},
            evidence_refs=["demo_profile"],
            validation_warnings=[],
            next_recommended_action="Pass to ResearchTrendAgent",
            model_used="demo_seed",
            tokens_used=0,
            duration_ms=140,
        )
    )

    db.commit()
    db.refresh(demo_user)

    # Retain initial demo memories into Hindsight if available
    await hindsight_service.retain_memory(
        db=db,
        user_id=demo_user.id,
        content=(
            "Demo Creator TechWithKiran creates practical AI & student productivity videos in Telugu-English "
            "for college students aged 18-24. Avoid overly technical intros and crypto speculation; "
            "prefer 45-60s Reels with concrete student examples."
        ),
        context="demo_creator_onboarding",
        tags=["demo", "onboarding", "telugu-english"],
        memory_kind="stored_fact",
        creator_name="TechWithKiran",
    )

    return demo_user


async def demo_login_token(db: Session) -> TokenResponse:
    user = await seed_or_reset_demo_user(db, reset_existing=False)
    token = create_access_token(subject=user.id, extra_claims={"email": user.email, "is_demo": True})
    return TokenResponse(access_token=token, user=to_user_response(user))
