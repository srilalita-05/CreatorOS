from datetime import datetime, timezone
import time
from typing import Any, Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agents.base import AgentExecutionContext, BaseAgent
from app.agents.brand_voice import BrandVoiceAgent
from app.agents.content_strategy import ContentStrategyAgent
from app.agents.creator_intelligence import CreatorIntelligenceAgent
from app.agents.event_director import EventDirectorAgent
from app.agents.performance_learning import PerformanceLearningAgent
from app.agents.platform_adaptation import PlatformAdaptationAgent
from app.agents.research_trend import ResearchTrendAgent
from app.agents.scene_understanding import SceneUnderstandingAgent
from app.agents.script_writer import ScriptWriterAgent
from app.agents.video_intelligence import VideoIntelligenceAgent
from app.memory.hindsight_service import hindsight_service
from app.models.agent_memory import AgentMessage, AgentRun
from app.models.analytics import AnalyticsRecord, UsageRecord
from app.models.content import ContentFeedback, ContentIdea, ContentItem
from app.models.creator import CreatorPreference, CreatorProfile
from app.models.user import User
from app.schemas.agent import AgentHandoff, AgentMessageResponse, AgentRunResponse


AGENT_REGISTRY: Dict[str, BaseAgent] = {
    "CreatorIntelligenceAgent": CreatorIntelligenceAgent(),
    "ResearchTrendAgent": ResearchTrendAgent(),
    "ContentStrategyAgent": ContentStrategyAgent(),
    "ScriptWriterAgent": ScriptWriterAgent(),
    "PlatformAdaptationAgent": PlatformAdaptationAgent(),
    "BrandVoiceAgent": BrandVoiceAgent(),
    "VideoIntelligenceAgent": VideoIntelligenceAgent(),
    "SceneUnderstandingAgent": SceneUnderstandingAgent(),
    "EventDirectorAgent": EventDirectorAgent(),
    "PerformanceLearningAgent": PerformanceLearningAgent(),
}

WORKFLOW_PIPELINES: Dict[str, List[str]] = {
    "idea_discovery": [
        "CreatorIntelligenceAgent",
        "ResearchTrendAgent",
        "ContentStrategyAgent",
    ],
    "script_generation": [
        "CreatorIntelligenceAgent",
        "ScriptWriterAgent",
        "BrandVoiceAgent",
    ],
    "cross_platform_campaign": [
        "CreatorIntelligenceAgent",
        "ScriptWriterAgent",
        "PlatformAdaptationAgent",
        "BrandVoiceAgent",
    ],
    "full_autonomous_pipeline": [
        "CreatorIntelligenceAgent",
        "ResearchTrendAgent",
        "ContentStrategyAgent",
        "ScriptWriterAgent",
        "PlatformAdaptationAgent",
        "BrandVoiceAgent",
    ],
    "video_repurposing": [
        "CreatorIntelligenceAgent",
        "VideoIntelligenceAgent",
        "BrandVoiceAgent",
    ],
    "performance_learning": [
        "PerformanceLearningAgent",
        "ContentStrategyAgent",
    ],
}


def serialize_agent_run(run: AgentRun, error_status_code: int = 0) -> AgentRunResponse:
    return AgentRunResponse(
        id=run.id,
        workflow_type=run.workflow_type,
        request_text=run.request_text,
        status=run.status,
        selected_agents=run.selected_agents or [],
        input_summary=run.input_summary,
        output_summary=run.output_summary,
        memory_operations=run.memory_operations or [],
        memory_used_summary=run.memory_used_summary,
        total_duration_ms=run.total_duration_ms,
        error_message=run.error_message,
        error_status_code=error_status_code,
        final_output_json=run.final_output_json or {},
        created_at=run.created_at,
        completed_at=run.completed_at,
        messages=[
            AgentMessageResponse(
                id=m.id,
                step_order=m.step_order,
                agent_name=m.agent_name,
                task_id=m.task_id,
                status=m.status,
                input_summary=m.input_summary,
                output_summary=m.output_summary,
                structured_output=m.structured_output or {},
                evidence_refs=m.evidence_refs or [],
                validation_warnings=m.validation_warnings or [],
                next_recommended_action=m.next_recommended_action,
                model_used=m.model_used,
                tokens_used=m.tokens_used,
                duration_ms=m.duration_ms,
                error_message=m.error_message,
                created_at=m.created_at,
            )
            for m in run.messages
        ],
    )


class CreatorOrchestrator:
    """State-machine orchestrator coordinating Hindsight memory + specialized Gemini agents."""

    async def execute_workflow(
        self,
        db: Session,
        user: User,
        workflow_type: str,
        request_text: str,
        target_platforms: Optional[List[str]] = None,
        content_format: str = "Reel Script",
        language_override: Optional[str] = None,
        tone_override: Optional[str] = None,
        extra_inputs: Optional[Dict[str, Any]] = None,
        allow_preview_fallback: bool = False,
    ) -> AgentRunResponse:
        selected_agent_names = WORKFLOW_PIPELINES.get(
            workflow_type, WORKFLOW_PIPELINES["full_autonomous_pipeline"]
        )
        platforms = target_platforms or ["Instagram", "YouTube", "LinkedIn", "X"]
        workflow_start = time.perf_counter()

        run = AgentRun(
            user_id=user.id,
            workflow_type=workflow_type,
            request_text=request_text,
            status="pending",
            selected_agents=selected_agent_names,
            input_summary=f"Workflow={workflow_type}; Platforms={', '.join(platforms)}; Format={content_format}",
        )
        db.add(run)
        db.commit()
        db.refresh(run)

        profile = db.scalar(select(CreatorProfile).where(CreatorProfile.user_id == user.id))
        prefs = db.scalar(select(CreatorPreference).where(CreatorPreference.user_id == user.id))

        profile_dict: Dict[str, Any] = (
            {
                "creator_name": profile.creator_name,
                "niche": profile.niche,
                "sub_niches": profile.sub_niches,
                "target_audience": profile.target_audience,
                "audience_age_range": profile.audience_age_range,
                "experience_level": profile.experience_level,
            }
            if profile
            else {
                "creator_name": user.full_name,
                "niche": "General Digital Creator",
                "target_audience": "General audience",
                "audience_age_range": "18-35",
            }
        )
        prefs_dict: Dict[str, Any] = (
            {
                "preferred_language": prefs.preferred_language,
                "secondary_languages": prefs.secondary_languages,
                "content_tone": prefs.content_tone,
                "preferred_formats": prefs.preferred_formats,
                "main_platforms": prefs.main_platforms,
                "posting_frequency": prefs.posting_frequency,
                "growth_goals": prefs.growth_goals,
                "topics_to_avoid": prefs.topics_to_avoid,
                "preferred_video_length": prefs.preferred_video_length,
            }
            if prefs
            else {
                "preferred_language": "English",
                "content_tone": "Practical & engaging",
                "main_platforms": platforms,
                "topics_to_avoid": [],
            }
        )

        # Missing info detection gate
        if not profile and len(request_text.strip()) < 10:
            run.status = "needs_review"
            run.error_message = (
                "Creator onboarding is incomplete and the request is too brief. Complete onboarding or describe your topic & audience."
            )
            run.completed_at = datetime.now(timezone.utc)
            db.commit()
            db.refresh(run)
            return serialize_agent_run(run)

        run.status = "running"
        db.commit()

        memory_ops: List[Dict[str, Any]] = []

        # Step A: Hindsight Recall
        recall_res = await hindsight_service.recall_memories(
            db=db,
            user_id=user.id,
            query=f"{workflow_type}: {request_text} | language, tone, audience, avoided topics, feedback",
            budget="mid",
        )
        recalled_items = recall_res.hindsight_memories or recall_res.relational_fallback_facts
        memory_ops.append(
            {
                "operation": "recall",
                "bank_id": recall_res.bank_id,
                "hindsight_connected": recall_res.hindsight_connected,
                "retrieved_count": len(recalled_items),
                "summary": recall_res.memory_used_summary,
            }
        )

        # Step B: Optional Hindsight Reflect for synthesis-heavy workflows
        reflection_summary = ""
        if workflow_type in ("idea_discovery", "performance_learning", "full_autonomous_pipeline"):
            reflect_res = await hindsight_service.reflect_memories(
                db=db,
                user_id=user.id,
                query="What content style, language, hooks, and topics does this creator prefer vs reject?",
                budget="low",
            )
            if reflect_res.hindsight_synced and reflect_res.synthesis_text:
                reflection_summary = reflect_res.synthesis_text
            memory_ops.append(
                {
                    "operation": "reflect",
                    "bank_id": reflect_res.bank_id,
                    "hindsight_synced": reflect_res.hindsight_synced,
                    "summary": reflect_res.synthesis_text[:280] if reflect_res.synthesis_text else reflect_res.error_message,
                }
            )

        # Gather anti-repetition titles & learning context
        existing_titles = list(
            db.scalars(
                select(ContentItem.title)
                .where(ContentItem.user_id == user.id)
                .order_by(ContentItem.created_at.desc())
                .limit(12)
            ).all()
        )
        rejected_titles = list(
            db.scalars(
                select(ContentIdea.title)
                .where(ContentIdea.user_id == user.id, ContentIdea.status == "rejected")
                .limit(10)
            ).all()
        )
        merged_extra: Dict[str, Any] = dict(extra_inputs or {})
        merged_extra.setdefault("existing_titles", existing_titles + rejected_titles)

        if workflow_type == "performance_learning":
            feedback_rows = db.scalars(
                select(ContentFeedback)
                .where(ContentFeedback.user_id == user.id)
                .order_by(ContentFeedback.created_at.desc())
                .limit(10)
            ).all()
            analytics_rows = db.scalars(
                select(AnalyticsRecord)
                .where(AnalyticsRecord.user_id == user.id)
                .order_by(AnalyticsRecord.recorded_date.desc())
                .limit(15)
            ).all()
            merged_extra["feedback_items"] = [
                {
                    "rating": f.rating,
                    "verdict": f.verdict,
                    "what_worked": f.what_worked,
                    "what_to_improve": f.what_to_improve,
                    "directive_text": f.directive_text,
                }
                for f in feedback_rows
            ]
            merged_extra["analytics_items"] = [
                {
                    "platform": a.platform,
                    "format": a.content_format,
                    "views": a.views,
                    "likes": a.likes,
                    "saves": a.saves,
                    "shares": a.shares,
                    "is_sample_demo": a.is_sample_demo,
                }
                for a in analytics_rows
            ]

        handoffs: Dict[str, AgentHandoff] = {}
        total_tokens = 0
        failed_agent_err = ""
        failed_status_code = 0
        needs_review = False

        for idx, agent_name in enumerate(selected_agent_names, start=1):
            agent = AGENT_REGISTRY[agent_name]
            ctx = AgentExecutionContext(
                user_id=user.id,
                run_id=run.id,
                step_order=idx,
                request_text=request_text,
                workflow_type=workflow_type,
                creator_profile=profile_dict,
                creator_preferences=prefs_dict,
                recalled_memories=recalled_items,
                reflection_summary=reflection_summary,
                prior_handoffs=handoffs,
                target_platforms=platforms,
                content_format=content_format,
                language_override=language_override,
                tone_override=tone_override,
                extra_inputs=merged_extra,
                allow_preview_fallback=allow_preview_fallback,
            )
            handoff = await agent.execute(ctx)
            handoffs[agent_name] = handoff
            total_tokens += handoff.tokens_used

            msg = AgentMessage(
                user_id=user.id,
                agent_run_id=run.id,
                step_order=idx,
                agent_name=handoff.agent_name,
                task_id=handoff.task_id,
                status=handoff.status,
                input_summary=f"Step {idx}: {agent.role_summary}",
                output_summary=(
                    f"Completed in {handoff.duration_ms}ms ({handoff.model_used})"
                    if handoff.status == "completed"
                    else handoff.error_message
                ),
                structured_output=handoff.structured_output,
                evidence_refs=handoff.evidence_or_memory_refs,
                validation_warnings=handoff.validation_warnings,
                next_recommended_action=handoff.next_recommended_action,
                model_used=handoff.model_used,
                tokens_used=handoff.tokens_used,
                duration_ms=handoff.duration_ms,
                error_message=handoff.error_message,
            )
            db.add(msg)
            db.commit()

            if handoff.status == "failed":
                failed_agent_err = f"{agent_name} failed: {handoff.error_message}"
                failed_status_code = handoff.error_status_code or 502
                break
            if handoff.status == "needs_review":
                needs_review = True
            if agent_name == "BrandVoiceAgent" and not handoff.structured_output.get("approved", True):
                needs_review = True

        # Retain durable lesson or activity summary in Hindsight if pipeline succeeded
        final_outputs = {name: ho.structured_output for name, ho in handoffs.items()}
        if not failed_agent_err:
            lesson_to_retain = ""
            mem_kind = "stored_fact"
            if "PerformanceLearningAgent" in handoffs:
                lesson_to_retain = handoffs["PerformanceLearningAgent"].structured_output.get(
                    "durable_memory_lesson", ""
                )
                mem_kind = "feedback_lesson"
            elif "ScriptWriterAgent" in handoffs:
                title = handoffs["ScriptWriterAgent"].structured_output.get("title", request_text[:80])
                lesson_to_retain = f"Creator worked on {workflow_type} topic '{title}' for {', '.join(platforms)}."
            elif "ResearchTrendAgent" in handoffs:
                opps = handoffs["ResearchTrendAgent"].structured_output.get("topic_opportunities", [])
                titles = [o.get("title", "") for o in opps[:2]]
                lesson_to_retain = f"Recommended ideas for '{request_text[:60]}': {', '.join(titles)}."

            if lesson_to_retain:
                ret_res = await hindsight_service.retain_memory(
                    db=db,
                    user_id=user.id,
                    content=lesson_to_retain,
                    context=f"orchestrator_{workflow_type}",
                    tags=["orchestrator", workflow_type],
                    memory_kind=mem_kind,
                    creator_name=profile_dict.get("creator_name", user.full_name),
                )
                memory_ops.append(
                    {
                        "operation": "retain",
                        "bank_id": ret_res.bank_id,
                        "hindsight_synced": ret_res.hindsight_synced,
                        "summary": lesson_to_retain,
                    }
                )

        # Record usage metrics
        db.add(
            UsageRecord(
                user_id=user.id,
                plan_id=user.plan_id,
                action_type="agent_run",
                units=1,
                metadata_json={"workflow_type": workflow_type},
            )
        )
        if total_tokens > 0:
            db.add(
                UsageRecord(
                    user_id=user.id,
                    plan_id=user.plan_id,
                    action_type="llm_tokens",
                    units=total_tokens,
                    metadata_json={"workflow_type": workflow_type},
                )
            )

        total_duration_ms = int((time.perf_counter() - workflow_start) * 1000)
        run.total_duration_ms = total_duration_ms
        run.memory_operations = memory_ops
        run.memory_used_summary = recall_res.memory_used_summary
        run.final_output_json = final_outputs
        run.completed_at = datetime.now(timezone.utc)

        if failed_agent_err:
            run.status = "failed"
            run.error_message = failed_agent_err
            run.output_summary = failed_agent_err
        elif needs_review:
            run.status = "needs_review"
            run.output_summary = "Completed with brand-voice validation warnings requiring creator review."
        else:
            run.status = "completed"
            run.output_summary = f"Executed {len(handoffs)} specialized agents in {total_duration_ms}ms."

        db.commit()
        db.refresh(run)
        return serialize_agent_run(run, error_status_code=failed_status_code)


orchestrator = CreatorOrchestrator()
