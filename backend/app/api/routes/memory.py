from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.rate_limit import rate_limit_dependency
from app.core.security import get_current_user
from app.llm.gemini_client import GeminiServiceError, gemini_service
from app.llm.groq_client import groq_service
from app.memory.hindsight_service import hindsight_service
from app.models.content import ContentFeedback
from app.models.creator import CreatorPreference
from app.models.user import User
from app.schemas.memory import (
    BeforeAfterDemoRequest,
    BeforeAfterDemoResponse,
    BeforeAfterSessionOutput,
    MemoryCurateRequest,
    MemoryRecallRequest,
    MemoryReflectRequest,
    MemoryRetainRequest,
)

router = APIRouter(prefix="/memory", tags=["Hindsight Memory & Gemini"])

_ai_limit = rate_limit_dependency("ai_memory", lambda: settings.RATE_LIMIT_AI_PER_MINUTE)


class _ReelIdeaStructured(BaseModel):
    title: str = Field(..., min_length=3)
    hook: str = Field(..., min_length=5)
    outline: List[str] = Field(..., min_length=2)
    language_style: str
    target_fit_reason: str


@router.get("/status")
async def memory_status(current_user: User = Depends(get_current_user)):
    health = await hindsight_service.check_health()
    return {
        "bank_id": hindsight_service.get_bank_id(current_user.id),
        "configured": health.configured,
        "connected": health.connected,
        "api_url": health.api_url,
        "message": health.message,
    }


@router.get("/gemini-status")
async def gemini_status(_current_user: User = Depends(get_current_user)):
    return await gemini_service.validate_configured_model()


@router.get("/groq-status")
async def groq_status(_current_user: User = Depends(get_current_user)):
    return await groq_service.validate_configured_model()


@router.get("/inspect")
async def inspect_memories(
    limit: int = Query(default=50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return await hindsight_service.list_bank_memories(db=db, user_id=current_user.id, limit=limit)


@router.post("/retain")
async def retain_memory(
    payload: MemoryRetainRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    res = await hindsight_service.retain_memory(
        db=db,
        user_id=current_user.id,
        content=payload.content,
        context=payload.context,
        tags=payload.tags,
        memory_kind=payload.memory_kind,
        creator_name=current_user.full_name,
    )
    return {
        "bank_id": res.bank_id,
        "hindsight_synced": res.hindsight_synced,
        "status": res.status,
        "items_count": res.items_count,
        "operation_id": res.operation_id,
        "error_message": res.error_message,
        "event_id": res.event_id,
    }


@router.post("/recall")
async def recall_memory(
    payload: MemoryRecallRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    res = await hindsight_service.recall_memories(
        db=db,
        user_id=current_user.id,
        query=payload.query,
        budget=payload.budget,
        tags=payload.tags,
    )
    return {
        "bank_id": res.bank_id,
        "hindsight_connected": res.hindsight_connected,
        "memory_used_summary": res.memory_used_summary,
        "error_message": res.error_message,
        "hindsight_memories": [m.__dict__ for m in res.hindsight_memories],
        "relational_fallback_facts": [m.__dict__ for m in res.relational_fallback_facts],
    }


@router.post("/reflect")
async def reflect_memory(
    payload: MemoryReflectRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    res = await hindsight_service.reflect_memories(
        db=db,
        user_id=current_user.id,
        query=payload.query,
        budget=payload.budget,
        context=payload.context,
    )
    return {
        "bank_id": res.bank_id,
        "hindsight_synced": res.hindsight_synced,
        "synthesis_text": res.synthesis_text,
        "based_on_facts": res.based_on_facts,
        "error_message": res.error_message,
    }


@router.patch("/{memory_id}")
async def curate_memory(
    memory_id: str,
    payload: MemoryCurateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return await hindsight_service.curate_memory(
        db=db,
        user_id=current_user.id,
        memory_id=memory_id,
        new_text=payload.new_text,
        invalidate=payload.invalidate,
        reason=payload.reason,
    )


@router.delete("/bank")
async def clear_bank(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return await hindsight_service.clear_user_memories(db=db, user_id=current_user.id)


@router.post("/before-after-demo", response_model=BeforeAfterDemoResponse, dependencies=[Depends(_ai_limit)])
async def run_before_after_memory_demo(
    payload: BeforeAfterDemoRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Demonstrates Session 1 (no feedback memory) -> Retain feedback -> Session 2 (memory-adapted)."""
    use_gemini = gemini_service.is_configured

    if not use_gemini and not payload.allow_preview_fallback:
        raise HTTPException(
            status_code=503,
            detail="GEMINI_API_KEY is not configured. Add GEMINI_API_KEY in .env or pass allow_preview_fallback=true to inspect structural preview.",
        )

    # 1. Session 1 — Stateless Baseline (intentionally ignores prior feedback)
    if use_gemini:
        try:
            s1_res = await gemini_service.generate_structured(
                system_prompt=(
                    "You are a generic social media assistant with NO creator memory. "
                    "Generate a standard English Instagram Reel concept."
                ),
                user_prompt=f"Request: {payload.topic_prompt}",
                response_model=_ReelIdeaStructured,
                temperature=0.5,
            )
            session_1 = BeforeAfterSessionOutput(
                **s1_res.data.model_dump(),
                generation_source=f"gemini:{s1_res.model_used}",
            )
        except GeminiServiceError as exc:
            if not payload.allow_preview_fallback:
                raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
            use_gemini = False

    if not use_gemini:
        session_1 = BeforeAfterSessionOutput(
            title="Top 5 AI Productivity Frameworks for Modern Professionals",
            hook="Large language models utilize transformer attention mechanisms to optimize your daily enterprise workflow.",
            outline=[
                "Define prompt engineering and context windows",
                "Walk through 5 generic productivity apps",
                "Generic CTA: Follow for more tech updates",
            ],
            language_style="Formal Standard English",
            target_fit_reason="Generic stateless response without creator language, audience, or tone memory.",
            generation_source="offline_structural_preview (GEMINI_API_KEY unavailable)",
        )

    # 2. Retain Creator Feedback into DB + Hindsight
    fb = ContentFeedback(
        user_id=current_user.id,
        rating=2,
        verdict="rejected",
        what_worked="",
        what_to_improve=payload.feedback_text,
        directive_text=payload.feedback_text,
        learned_lesson=f"Creator directive: {payload.feedback_text}",
    )
    db.add(fb)
    prefs = db.query(CreatorPreference).filter(CreatorPreference.user_id == current_user.id).first()
    if prefs and "telugu" in payload.feedback_text.lower():
        prefs.preferred_language = "Telugu-English"
    db.commit()
    db.refresh(fb)

    retain_res = await hindsight_service.retain_memory(
        db=db,
        user_id=current_user.id,
        content=f"Creator feedback on Reel ideas: {payload.feedback_text}",
        context="before_after_feedback_demo",
        tags=["feedback", "style_preference", "reel"],
        memory_kind="feedback_lesson",
        creator_name=current_user.full_name,
    )
    fb.retained_in_memory = retain_res.hindsight_synced
    fb.memory_status_note = (
        f"Synced to Hindsight bank {retain_res.bank_id}"
        if retain_res.hindsight_synced
        else retain_res.error_message
    )
    db.commit()

    # 3. Session 2 — Fresh Session Recalling Memories
    recall_res = await hindsight_service.recall_memories(
        db=db,
        user_id=current_user.id,
        query=f"Creator preferences, language, audience, and feedback for: {payload.topic_prompt}",
        budget="mid",
    )
    active_memories = recall_res.hindsight_memories or recall_res.relational_fallback_facts
    memory_texts = [m.text for m in active_memories]
    if payload.feedback_text not in " ".join(memory_texts):
        memory_texts.insert(0, f"Creator directive: {payload.feedback_text}")

    memory_block = "\n".join(f"- {m}" for m in memory_texts)

    if use_gemini:
        try:
            s2_res = await gemini_service.generate_structured(
                system_prompt=(
                    "You are CreatorOS AI with persistent Hindsight creator memory. "
                    "Strictly apply every recalled preference and feedback directive below."
                ),
                user_prompt=(
                    f"Recalled Creator Memories:\n{memory_block}\n\n"
                    f"New Session Request: {payload.topic_prompt}"
                ),
                response_model=_ReelIdeaStructured,
                temperature=0.45,
            )
            session_2 = BeforeAfterSessionOutput(
                **s2_res.data.model_dump(),
                generation_source=f"gemini:{s2_res.model_used}",
            )
        except GeminiServiceError as exc:
            if not payload.allow_preview_fallback:
                raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
            use_gemini = False

    if not use_gemini:
        session_2 = BeforeAfterSessionOutput(
            title="College Exam & Assignment Survival: 3 Free AI Tricks (Telugu-English)",
            hook="Bro, 50-page PDF notes chadavadaniki night-out enduku? Ee 3 AI tools 10 minutes lo summary chestayi!",
            outline=[
                "Hook directly in relatable Telugu-English campus tone (zero technical jargon)",
                "Practical demo: Upload lecture PDF -> generate Telugu-English viva prep questions",
                "Actionable student CTA: Comment 'NOTES' for the exact prompt template",
            ],
            language_style="Conversational Telugu-English",
            target_fit_reason="Adapted directly from recalled feedback: Telugu-English tone, practical college-student examples, no heavy tech intro.",
            generation_source="offline_structural_preview (GEMINI_API_KEY unavailable)",
        )

    hindsight_note = (
        f"Live Hindsight retain & recall succeeded on bank '{retain_res.bank_id}'."
        if (retain_res.hindsight_synced and recall_res.hindsight_connected)
        else "Hindsight server unavailable — feedback stored in CreatorOS relational feedback store (not Hindsight vector/graph store). Start Hindsight via docker-compose to sync live semantic memory."
    )

    return BeforeAfterDemoResponse(
        session_1_baseline=session_1,
        feedback_stored=payload.feedback_text,
        hindsight_retain_synced=retain_res.hindsight_synced,
        hindsight_recall_synced=recall_res.hindsight_connected,
        recalled_memories=memory_texts,
        memory_used_summary=recall_res.memory_used_summary,
        session_2_adapted=session_2,
        what_changed_and_why=(
            "Session 1 produced generic formal English because it had zero creator memory. "
            "After storing your directive, Session 2 recalled your language, audience, and tone constraints "
            "to generate a practical, relatable concept tailored specifically for your audience."
        ),
        hindsight_status_note=hindsight_note,
    )
