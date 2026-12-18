from difflib import SequenceMatcher
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.core.database import get_db
from app.core.rate_limit import rate_limit_dependency
from app.core.security import get_current_user
from app.llm.gemini_client import GeminiServiceError, gemini_service
from app.memory.hindsight_service import hindsight_service
from app.models.content import ContentFeedback, ContentIdea, ContentItem, ContentVersion
from app.models.user import User
from app.schemas.content import (
    ContentDetailResponse,
    ContentFeedbackRequest,
    ContentFeedbackResponse,
    ContentIdeaResponse,
    ContentItemResponse,
    ContentVersionResponse,
    CreateContentRequest,
    GenerateContentRequest,
    GenerateIdeasRequest,
    RegenerateSectionRequest,
    UpdateContentRequest,
    UpdateIdeaRequest,
)
from app.workflows.orchestrator import orchestrator

router = APIRouter(prefix="/content", tags=["Content Studio & Library"])

_ai_limit = rate_limit_dependency("ai_content", lambda: settings.RATE_LIMIT_AI_PER_MINUTE)


class _SectionRegenOut(BaseModel):
    revised_text: str = Field(..., min_length=1)
    rationale: str = ""


def _serialize_item(
    item: ContentItem,
    all_titles: Optional[List[tuple[int, str]]] = None,
) -> ContentItemResponse:
    dup_warning = None
    if all_titles:
        lower_title = item.title.lower()
        for other_id, other_title in all_titles:
            if other_id != item.id and SequenceMatcher(None, lower_title, other_title.lower()).ratio() >= 0.78:
                dup_warning = f"Similar topic exists in library: '{other_title}'"
                break

    reuse_suggestion = None
    if item.platform.lower() in ("youtube", "instagram") and item.status in ("draft", "approved"):
        reuse_suggestion = (
            f"Can be repurposed into LinkedIn carousel or X thread from '{item.title[:45]}'."
        )

    return ContentItemResponse(
        id=item.id,
        idea_id=item.idea_id,
        agent_run_id=item.agent_run_id,
        title=item.title,
        topic=item.topic,
        platform=item.platform,
        content_type=item.content_type,
        language=item.language,
        tone=item.tone,
        hook=item.hook,
        body=item.body,
        cta=item.cta,
        hashtags=item.hashtags or [],
        status=item.status,
        contributing_agents=item.contributing_agents or [],
        memory_used_summary=item.memory_used_summary,
        generation_source=item.generation_source,
        is_demo=item.is_demo,
        created_at=item.created_at,
        updated_at=item.updated_at,
        duplicate_warning=dup_warning,
        reuse_suggestion=reuse_suggestion,
    )


@router.post("/ideas/generate", dependencies=[Depends(_ai_limit)])
async def generate_ideas(
    payload: GenerateIdeasRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    run = await orchestrator.execute_workflow(
        db=db,
        user=current_user,
        workflow_type="idea_discovery",
        request_text=payload.topic_focus,
        target_platforms=payload.platforms,
        allow_preview_fallback=payload.allow_preview_fallback,
    )
    if run.status == "failed":
        raise HTTPException(
            status_code=run.error_status_code or (503 if "GEMINI_API_KEY" in run.error_message else 502),
            detail=run.error_message,
        )

    research_out = run.final_output_json.get("ResearchTrendAgent", {})
    opps = research_out.get("topic_opportunities", [])
    created_ideas: List[ContentIdeaResponse] = []
    for opp in opps:
        idea = ContentIdea(
            user_id=current_user.id,
            title=str(opp.get("title", "Untitled Idea"))[:255],
            angle=str(opp.get("angle", "")),
            platform=str(opp.get("target_platform", payload.platforms[0] if payload.platforms else "Instagram"))[:40],
            suggested_format=str(opp.get("suggested_format", "Short Video / Reel"))[:80],
            relevance_explanation=str(opp.get("relevance_explanation", "")),
            source_label=str(opp.get("source_type", "ai_generated_suggestions"))[:64],
            memory_used_summary=run.memory_used_summary,
            status="suggested",
        )
        db.add(idea)
        db.flush()
        created_ideas.append(ContentIdeaResponse.model_validate(idea))
    db.commit()
    return {
        "ideas": created_ideas,
        "agent_run": run,
    }


@router.get("/ideas", response_model=List[ContentIdeaResponse])
def list_ideas(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ideas = db.scalars(
        select(ContentIdea)
        .where(ContentIdea.user_id == current_user.id)
        .order_by(ContentIdea.created_at.desc())
        .limit(40)
    ).all()
    return [ContentIdeaResponse.model_validate(i) for i in ideas]


@router.patch("/ideas/{idea_id}", response_model=ContentIdeaResponse)
async def update_idea_status(
    idea_id: int,
    payload: UpdateIdeaRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    idea = db.scalar(
        select(ContentIdea).where(ContentIdea.id == idea_id, ContentIdea.user_id == current_user.id)
    )
    if not idea:
        raise HTTPException(status_code=404, detail="Idea not found.")
    idea.status = payload.status
    db.commit()
    db.refresh(idea)

    if payload.status in ("accepted", "rejected"):
        reason_part = f" Reason: {payload.rejection_reason}" if payload.rejection_reason else ""
        await hindsight_service.retain_memory(
            db=db,
            user_id=current_user.id,
            content=f"Creator {payload.status} content idea '{idea.title}' for {idea.platform}.{reason_part}",
            context=f"idea_{payload.status}",
            tags=["idea_decision", payload.status, idea.platform.lower()],
            memory_kind="feedback_lesson" if payload.status == "rejected" else "stored_fact",
            creator_name=current_user.full_name,
        )

    return ContentIdeaResponse.model_validate(idea)


@router.post("/generate", dependencies=[Depends(_ai_limit)])
async def generate_content_package(
    payload: GenerateContentRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    workflow = (
        "cross_platform_campaign"
        if payload.include_platform_adaptation and len(payload.platforms) > 1
        else "script_generation"
    )
    run = await orchestrator.execute_workflow(
        db=db,
        user=current_user,
        workflow_type=workflow,
        request_text=payload.topic,
        target_platforms=payload.platforms,
        content_format=payload.content_format,
        language_override=payload.language,
        tone_override=payload.tone,
        allow_preview_fallback=payload.allow_preview_fallback,
    )
    if run.status == "failed":
        raise HTTPException(
            status_code=run.error_status_code or (503 if "GEMINI_API_KEY" in run.error_message else 502),
            detail=run.error_message,
        )

    used_preview = any(
        msg.model_used == "offline_structural_preview" for msg in run.messages
    )
    gen_source = "offline_structural_preview" if used_preview else "gemini_llm"

    script_out = run.final_output_json.get("ScriptWriterAgent", {})
    adapt_out = run.final_output_json.get("PlatformAdaptationAgent", {})
    brand_out = run.final_output_json.get("BrandVoiceAgent", {})

    saved_items: List[ContentItem] = []

    if script_out:
        primary_plat = payload.platforms[0] if payload.platforms else "Instagram"
        script_item = ContentItem(
            user_id=current_user.id,
            idea_id=payload.idea_id,
            agent_run_id=run.id,
            title=str(script_out.get("title", payload.topic))[:255],
            topic=payload.topic[:255],
            platform=primary_plat,
            content_type=payload.content_format.lower().replace(" ", "_"),
            language=str(script_out.get("language_used", payload.language or "English")),
            tone=payload.tone or "Creator Brand Voice",
            hook=str(script_out.get("opening_hook", "")),
            body=str(script_out.get("main_script", "")),
            cta=str(script_out.get("call_to_action", "")),
            hashtags=[],
            status="draft",
            contributing_agents=run.selected_agents,
            memory_used_summary=run.memory_used_summary,
            generation_source=gen_source,
        )
        db.add(script_item)
        db.flush()
        db.add(
            ContentVersion(
                user_id=current_user.id,
                content_item_id=script_item.id,
                version_number=1,
                title=script_item.title,
                hook=script_item.hook,
                body=script_item.body,
                cta=script_item.cta,
                change_summary="Initial autonomous multi-agent generation",
                created_by_agent="ScriptWriterAgent",
            )
        )
        saved_items.append(script_item)

    for pkg in adapt_out.get("packages", []):
        plat = str(pkg.get("platform", "Social"))[:40]
        item = ContentItem(
            user_id=current_user.id,
            idea_id=payload.idea_id,
            agent_run_id=run.id,
            title=f"{payload.topic[:70]} — {plat} ({pkg.get('format', 'Post')})"[:255],
            topic=payload.topic[:255],
            platform=plat,
            content_type=str(pkg.get("format", "platform_post"))[:64],
            language=payload.language or str(script_out.get("language_used", "English")),
            tone=payload.tone or "Platform-Native",
            hook=str(pkg.get("hook", "")),
            body=str(pkg.get("caption_or_post", "")),
            cta=str(pkg.get("cta", "")),
            hashtags=[str(h) for h in pkg.get("hashtags", [])],
            status="draft",
            contributing_agents=run.selected_agents,
            memory_used_summary=run.memory_used_summary,
            generation_source=gen_source,
        )
        db.add(item)
        db.flush()
        db.add(
            ContentVersion(
                user_id=current_user.id,
                content_item_id=item.id,
                version_number=1,
                title=item.title,
                hook=item.hook,
                body=item.body,
                cta=item.cta,
                change_summary=f"Adapted for {plat}",
                created_by_agent="PlatformAdaptationAgent",
            )
        )
        saved_items.append(item)

    if payload.idea_id:
        idea = db.scalar(
            select(ContentIdea).where(
                ContentIdea.id == payload.idea_id, ContentIdea.user_id == current_user.id
            )
        )
        if idea:
            idea.status = "converted"

    db.commit()
    for it in saved_items:
        db.refresh(it)

    return {
        "items": [_serialize_item(it) for it in saved_items],
        "brand_voice": brand_out,
        "agent_run": run,
    }


@router.post("/{item_id}/regenerate-section", response_model=ContentItemResponse, dependencies=[Depends(_ai_limit)])
async def regenerate_content_section(
    item_id: int,
    payload: RegenerateSectionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = db.scalar(
        select(ContentItem).where(ContentItem.id == item_id, ContentItem.user_id == current_user.id)
    )
    if not item:
        raise HTTPException(status_code=404, detail="Content item not found.")

    recall_res = await hindsight_service.recall_memories(
        db=db,
        user_id=current_user.id,
        query=f"Style & language for regenerating {payload.section} on {item.platform}: {item.topic}",
        budget="low",
    )
    mems = [m.text for m in (recall_res.hindsight_memories or recall_res.relational_fallback_facts)]

    if not gemini_service.is_configured:
        if not payload.allow_preview_fallback:
            raise HTTPException(
                status_code=503,
                detail="GEMINI_API_KEY is not configured for section regeneration.",
            )
        revised = f"[{item.language} Revised {payload.section.upper()}] {getattr(item, payload.section) if payload.section != 'hashtags' else ' '.join(item.hashtags)} — tailored per: {payload.instruction}"
    else:
        try:
            current_val = (
                ", ".join(item.hashtags)
                if payload.section == "hashtags"
                else getattr(item, payload.section)
            )
            res = await gemini_service.generate_structured(
                system_prompt=(
                    f"You are revising ONLY the '{payload.section}' section of a {item.platform} post in '{item.language}' ({item.tone}). "
                    "Respect all recalled creator memories."
                ),
                user_prompt=(
                    f"Recalled Memories:\n{chr(10).join(mems)}\n\n"
                    f"Title: {item.title}\nCurrent {payload.section}: {current_val}\n"
                    f"Creator Instruction: {payload.instruction}"
                ),
                response_model=_SectionRegenOut,
                temperature=0.5,
            )
            revised = res.data.revised_text
        except GeminiServiceError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc

    if payload.section == "hashtags":
        item.hashtags = [t.strip() for t in revised.replace(",", " ").split() if t.strip()]
    else:
        setattr(item, payload.section, revised)

    latest_ver = (
        db.scalars(
            select(ContentVersion.version_number)
            .where(ContentVersion.content_item_id == item.id)
            .order_by(ContentVersion.version_number.desc())
            .limit(1)
        ).first()
        or 0
    )
    db.add(
        ContentVersion(
            user_id=current_user.id,
            content_item_id=item.id,
            version_number=latest_ver + 1,
            title=item.title,
            hook=item.hook,
            body=item.body,
            cta=item.cta,
            change_summary=f"Regenerated {payload.section}: {payload.instruction[:120]}",
            created_by_agent="ScriptWriterAgent",
        )
    )
    db.commit()
    db.refresh(item)
    return _serialize_item(item)


@router.get("", response_model=List[ContentItemResponse])
def list_content_library(
    q: Optional[str] = Query(default=None),
    platform: Optional[str] = Query(default=None),
    status: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    stmt = select(ContentItem).where(ContentItem.user_id == current_user.id)
    if platform:
        stmt = stmt.where(ContentItem.platform.ilike(f"%{platform}%"))
    if status:
        stmt = stmt.where(ContentItem.status == status)
    if q:
        like_q = f"%{q}%"
        stmt = stmt.where(
            ContentItem.title.ilike(like_q)
            | ContentItem.body.ilike(like_q)
            | ContentItem.topic.ilike(like_q)
        )
    items = db.scalars(stmt.order_by(ContentItem.updated_at.desc()).limit(100)).all()
    all_titles = [(i.id, i.title) for i in items]
    return [_serialize_item(i, all_titles) for i in items]


@router.get("/learning/history", response_model=List[ContentFeedbackResponse])
def get_learning_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    entries = db.scalars(
        select(ContentFeedback)
        .where(ContentFeedback.user_id == current_user.id)
        .order_by(ContentFeedback.created_at.desc())
        .limit(50)
    ).all()
    return [ContentFeedbackResponse.model_validate(e) for e in entries]


@router.get("/{item_id}", response_model=ContentDetailResponse)
def get_content_detail(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = db.scalar(
        select(ContentItem)
        .options(selectinload(ContentItem.versions), selectinload(ContentItem.feedback_entries))
        .where(ContentItem.id == item_id, ContentItem.user_id == current_user.id)
    )
    if not item:
        raise HTTPException(status_code=404, detail="Content item not found.")
    base = _serialize_item(item)
    return ContentDetailResponse(
        **base.model_dump(),
        versions=[
            ContentVersionResponse.model_validate(v)
            for v in sorted(item.versions, key=lambda x: x.version_number, reverse=True)
        ],
        feedback_entries=[ContentFeedbackResponse.model_validate(f) for f in item.feedback_entries],
    )


@router.post("", response_model=ContentItemResponse, status_code=201)
def create_content_manual(
    payload: CreateContentRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = ContentItem(
        user_id=current_user.id,
        title=payload.title,
        topic=payload.topic or payload.title,
        platform=payload.platform,
        content_type=payload.content_type,
        language=payload.language,
        tone=payload.tone,
        hook=payload.hook,
        body=payload.body,
        cta=payload.cta,
        hashtags=payload.hashtags,
        status="draft",
        contributing_agents=["manual"],
        memory_used_summary="Created manually in Content Studio",
        generation_source="manual",
    )
    db.add(item)
    db.flush()
    db.add(
        ContentVersion(
            user_id=current_user.id,
            content_item_id=item.id,
            version_number=1,
            title=item.title,
            hook=item.hook,
            body=item.body,
            cta=item.cta,
            change_summary="Initial manual draft",
            created_by_agent="user",
        )
    )
    db.commit()
    db.refresh(item)
    return _serialize_item(item)


@router.patch("/{item_id}", response_model=ContentItemResponse)
def update_content_item(
    item_id: int,
    payload: UpdateContentRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = db.scalar(
        select(ContentItem).where(ContentItem.id == item_id, ContentItem.user_id == current_user.id)
    )
    if not item:
        raise HTTPException(status_code=404, detail="Content item not found.")

    if payload.title is not None:
        item.title = payload.title
    if payload.hook is not None:
        item.hook = payload.hook
    if payload.body is not None:
        item.body = payload.body
    if payload.cta is not None:
        item.cta = payload.cta
    if payload.hashtags is not None:
        item.hashtags = payload.hashtags
    if payload.status is not None:
        item.status = payload.status

    latest_ver = (
        db.scalars(
            select(ContentVersion.version_number)
            .where(ContentVersion.content_item_id == item.id)
            .order_by(ContentVersion.version_number.desc())
            .limit(1)
        ).first()
        or 0
    )
    db.add(
        ContentVersion(
            user_id=current_user.id,
            content_item_id=item.id,
            version_number=latest_ver + 1,
            title=item.title,
            hook=item.hook,
            body=item.body,
            cta=item.cta,
            change_summary=payload.change_summary,
            created_by_agent="user",
        )
    )
    db.commit()
    db.refresh(item)
    return _serialize_item(item)


@router.delete("/{item_id}")
def delete_content_item(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = db.scalar(
        select(ContentItem).where(ContentItem.id == item_id, ContentItem.user_id == current_user.id)
    )
    if not item:
        raise HTTPException(status_code=404, detail="Content item not found.")
    db.delete(item)
    db.commit()
    return {"deleted": True, "id": item_id}


@router.post("/{item_id}/feedback", response_model=ContentFeedbackResponse)
async def submit_content_feedback(
    item_id: int,
    payload: ContentFeedbackRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = db.scalar(
        select(ContentItem).where(ContentItem.id == item_id, ContentItem.user_id == current_user.id)
    )
    if not item:
        raise HTTPException(status_code=404, detail="Content item not found.")

    lesson_parts = []
    if payload.directive_text.strip():
        lesson_parts.append(payload.directive_text.strip())
    if payload.what_to_improve.strip():
        lesson_parts.append(f"Avoid/Improve: {payload.what_to_improve.strip()}")
    if payload.what_worked.strip():
        lesson_parts.append(f"Keep doing: {payload.what_worked.strip()}")

    learned_lesson = (
        f"For {item.platform} ({item.content_type}): " + " | ".join(lesson_parts)
        if lesson_parts
        else f"Creator rated '{item.title}' {payload.rating}/5 ({payload.verdict})."
    )

    fb = ContentFeedback(
        user_id=current_user.id,
        content_item_id=item.id,
        rating=payload.rating,
        verdict=payload.verdict,
        what_worked=payload.what_worked.strip(),
        what_to_improve=payload.what_to_improve.strip(),
        directive_text=payload.directive_text.strip(),
        learned_lesson=learned_lesson,
    )
    db.add(fb)
    db.commit()
    db.refresh(fb)

    retain_res = await hindsight_service.retain_memory(
        db=db,
        user_id=current_user.id,
        content=learned_lesson,
        context=f"content_feedback_{payload.verdict}",
        tags=["feedback", payload.verdict, item.platform.lower()],
        memory_kind="feedback_lesson",
        creator_name=current_user.full_name,
    )
    fb.retained_in_memory = retain_res.hindsight_synced
    fb.memory_status_note = (
        f"Retained in Hindsight bank {retain_res.bank_id}"
        if retain_res.hindsight_synced
        else retain_res.error_message
    )
    db.commit()
    db.refresh(fb)
    return ContentFeedbackResponse.model_validate(fb)
