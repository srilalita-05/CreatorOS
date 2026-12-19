import asyncio
from datetime import datetime, timezone
import logging
from pathlib import Path
from typing import Any, Dict, List
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import selectinload, sessionmaker

from app.agents.base import AgentExecutionContext
from app.agents.event_director import EventDirectorAgent
from app.agents.scene_understanding import SceneUnderstandingAgent
from app.llm.groq_client import GroqServiceError, groq_service
from app.memory.hindsight_service import hindsight_service
from app.models.agent_memory import AgentMessage, AgentRun
from app.models.analytics import UsageRecord
from app.models.creator import CreatorPreference, CreatorProfile
from app.models.event_video import (
    EventJob,
    EventProject,
    ProjectDetectedScene,
    ProjectMediaAsset,
)
from app.models.media_production import GeneratedAudio
from app.models.user import User
from app.services.audio_mix_service import PreparedAudioMixPlan, resolve_bundled_music_path
from app.services.event_renderer_service import render_event_reel
from app.services.job_runner import NonRetryableJobError
from app.services.media_ingest_service import safe_unlink_within
from app.services.scene_extractor_service import extract_video_scenes_and_transcript
from app.services.tts_service import TTSServiceError, tts_service
from app.services.video_assembly_service import VideoAssemblyError
from app.services.video_service import probe_duration_seconds
from app.core.config import settings

logger = logging.getLogger("creatoros.event_pipeline")

_scene_agent = SceneUnderstandingAgent()
_director_agent = EventDirectorAgent()


def _update_project_job_state(
    session_factory: sessionmaker,
    *,
    job_id: int,
    project_id: int,
    status: str,
    progress_percent: int,
    stage: str,
    message: str,
) -> None:
    with session_factory() as s:
        proj = s.get(EventProject, project_id)
        if proj:
            proj.status = status
            proj.progress_percent = max(0, min(100, progress_percent))
            proj.progress_stage = stage
            proj.progress_message = message[:500]
            if status not in ("failed",):
                proj.error_message = ""
        job = s.get(EventJob, job_id)
        if job:
            job.progress_percent = max(0, min(100, progress_percent))
            job.stage = stage
            job.message = message[:500]
        s.commit()


async def run_event_analysis_worker(
    job_id: int,
    project_id: int,
    user_id: int,
    session_factory: sessionmaker,
    *,
    force_reanalyze: bool = False,
    allow_preview_fallback: bool = False,
) -> None:
    """
    Phase B worker: for each uploaded video asset in the EventProject:
    1. Run FFmpeg scene detection + keyframe extraction + resilient Groq Whisper transcription.
    2. Run multimodal Gemini SceneUnderstandingAgent using keyframes, timestamps, transcripts & event brief.
    3. Persist ProjectDetectedScene rows & AgentRun / AgentMessage audit logs cleanly.
    """
    def _load_snapshot() -> Dict[str, Any]:
        with session_factory() as s:
            proj = s.scalar(
                select(EventProject)
                .options(
                    selectinload(EventProject.assets).selectinload(ProjectMediaAsset.scenes)
                )
                .where(EventProject.id == project_id, EventProject.user_id == user_id)
            )
            if not proj:
                raise NonRetryableJobError("Event project not found.")

            videos = [a for a in proj.assets if a.asset_kind == "video"]
            if not videos:
                raise NonRetryableJobError("Upload at least one event video clip before running analysis.")

            user = s.get(User, user_id)
            profile = s.scalar(select(CreatorProfile).where(CreatorProfile.user_id == user_id))
            prefs = s.scalar(select(CreatorPreference).where(CreatorPreference.user_id == user_id))

            run = AgentRun(
                user_id=user_id,
                workflow_type="event_video_analysis",
                request_text=proj.custom_instructions or f"Analyze {len(videos)} videos for {proj.event_name}",
                status="running",
                selected_agents=["SceneUnderstandingAgent"],
                input_summary=f"Event='{proj.event_name}'; Videos={len(videos)}; Aspect={proj.aspect_ratio}",
            )
            s.add(run)
            s.commit()
            s.refresh(run)

            return {
                "run_id": run.id,
                "user_name": user.full_name if user else "Organizer",
                "plan_id": user.plan_id if user else None,
                "event_brief": {
                    "event_name": proj.event_name,
                    "event_description": proj.event_description,
                    "event_date": proj.event_date,
                    "event_location": proj.event_location,
                    "organizer": proj.organizer,
                    "highlights": list(proj.highlights or []),
                    "target_duration_seconds": proj.target_duration_seconds,
                    "aspect_ratio": proj.aspect_ratio,
                    "style_preset": proj.style_preset,
                    "custom_instructions": proj.custom_instructions,
                    "audio_mode": proj.audio_mode,
                },
                "custom_instructions": proj.custom_instructions or proj.event_description or proj.event_name,
                "profile": {
                    "creator_name": profile.creator_name if profile else (user.full_name if user else "Organizer"),
                    "niche": profile.niche if profile else "Event & Technology",
                    "target_audience": profile.target_audience if profile else "Event attendees",
                },
                "prefs": {
                    "preferred_language": prefs.preferred_language if prefs else "English",
                    "content_tone": prefs.content_tone if prefs else proj.style_preset,
                },
                "videos": [
                    {
                        "id": v.id,
                        "original_filename": v.original_filename,
                        "file_path": v.file_path,
                        "file_hash": v.file_hash,
                        "duration_seconds": v.duration_seconds,
                        "width": v.width,
                        "height": v.height,
                        "has_audio_stream": v.has_audio_stream,
                        "analysis_status": v.analysis_status,
                        "analysis_hash": str((v.analysis_json or {}).get("analyzed_hash") or ""),
                        "scenes_count": len(v.scenes or []),
                    }
                    for v in videos
                ],
            }

    snap = await asyncio.to_thread(_load_snapshot)
    run_id = snap["run_id"]
    videos = snap["videos"]
    total = len(videos)

    # Recall creator/organizer preferences from Hindsight cleanly
    with session_factory() as mem_db:
        recall_res = await hindsight_service.recall_memories(
            db=mem_db,
            user_id=user_id,
            query=f"Event reel style and branding for {snap['event_brief']['event_name']}",
            budget="low",
        )
    recalled_items = recall_res.hindsight_memories or recall_res.relational_fallback_facts

    total_tokens = 0
    total_scenes_persisted = 0
    step_order = 0
    asset_summaries: List[Dict[str, Any]] = []

    for idx, vid in enumerate(videos):
        asset_id = vid["id"]
        fname = vid["original_filename"]
        base_pct = 8 + int((idx / max(1, total)) * 75)

        # Cost-control cache check: reuse already analyzed video if file hash unchanged
        if (
            not force_reanalyze
            and vid["analysis_status"] == "analyzed"
            and vid["scenes_count"] > 0
            and vid["file_hash"]
            and vid["analysis_hash"] == vid["file_hash"]
        ):
            logger.info("Reusing cached multimodal analysis for unchanged asset %s (%s)", asset_id, fname)
            total_scenes_persisted += vid["scenes_count"]
            continue

        await asyncio.to_thread(
            _update_project_job_state,
            session_factory,
            job_id=job_id,
            project_id=project_id,
            status="extracting_scenes",
            progress_percent=base_pct,
            stage="extracting_scenes",
            message=f"Extracting visual scenes & keyframes from video {idx + 1}/{total}: {fname}",
        )

        def _set_asset_status(st: str) -> None:
            with session_factory() as s:
                a = s.get(ProjectMediaAsset, asset_id)
                if a:
                    a.analysis_status = st
                    a.error_message = ""
                    s.commit()

        await asyncio.to_thread(_set_asset_status, "extracting")

        extraction = await extract_video_scenes_and_transcript(
            video_path=Path(vid["file_path"]),
            project_id=project_id,
            asset_id=asset_id,
            duration_seconds=vid["duration_seconds"],
            has_audio_stream=vid["has_audio_stream"],
        )

        await asyncio.to_thread(
            _update_project_job_state,
            session_factory,
            job_id=job_id,
            project_id=project_id,
            status="analyzing_footage",
            progress_percent=min(88, base_pct + int(75 / max(1, total) * 0.55)),
            stage="analyzing_footage",
            message=f"Analyzing footage {idx + 1}/{total} with multimodal AI: {fname}",
        )
        await asyncio.to_thread(_set_asset_status, "analyzing")

        step_order += 1
        ctx = AgentExecutionContext(
            user_id=user_id,
            run_id=run_id,
            step_order=step_order,
            request_text=snap["custom_instructions"],
            workflow_type="event_video_analysis",
            creator_profile=snap["profile"],
            creator_preferences=snap["prefs"],
            recalled_memories=recalled_items,
            extra_inputs={
                "event_brief": snap["event_brief"],
                "asset_meta": vid,
                "candidate_scenes": [
                    {
                        "scene_index": sc.scene_index,
                        "start_seconds": sc.start_seconds,
                        "end_seconds": sc.end_seconds,
                        "keyframe_paths": sc.keyframe_paths,
                        "transcript_excerpt": sc.transcript_excerpt,
                        "has_audible_speech": sc.has_audible_speech,
                    }
                    for sc in extraction.candidate_scenes
                ],
            },
            allow_preview_fallback=allow_preview_fallback,
        )

        handoff = await _scene_agent.execute(ctx)
        total_tokens += handoff.tokens_used

        def _persist_asset_result() -> int:
            with session_factory() as s:
                s.add(
                    AgentMessage(
                        user_id=user_id,
                        agent_run_id=run_id,
                        step_order=step_order,
                        agent_name=handoff.agent_name,
                        task_id=handoff.task_id or f"scene_asset_{asset_id}_{uuid4().hex[:6]}",
                        status=handoff.status,
                        input_summary=f"Asset #{asset_id} ({fname}): {len(extraction.candidate_scenes)} candidate scenes",
                        output_summary=(
                            handoff.structured_output.get("overall_video_summary", "")[:500]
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
                )

                asset = s.scalar(
                    select(ProjectMediaAsset)
                    .options(selectinload(ProjectMediaAsset.scenes))
                    .where(ProjectMediaAsset.id == asset_id)
                )
                if not asset:
                    s.commit()
                    return 0

                if handoff.status == "failed":
                    asset.analysis_status = "failed"
                    asset.error_message = handoff.error_message
                    s.commit()
                    return 0

                for old_sc in list(asset.scenes):
                    s.delete(old_sc)
                s.flush()

                asset.transcript_text = extraction.transcript_text
                asset.transcript_segments_json = extraction.transcript_segments
                asset.analysis_status = "analyzed"
                asset.error_message = ""
                asset.analysis_json = {
                    "analyzed_hash": asset.file_hash,
                    "overall_summary": handoff.structured_output.get("overall_video_summary", ""),
                    "transcription_status": extraction.transcription_status,
                    "transcription_note": extraction.transcription_note,
                    "model_used": handoff.model_used,
                }

                count = 0
                for sc_data in handoff.structured_output.get("scenes", []):
                    s.add(
                        ProjectDetectedScene(
                            user_id=user_id,
                            event_project_id=project_id,
                            media_asset_id=asset.id,
                            scene_index=int(sc_data.get("scene_index", count)),
                            start_seconds=float(sc_data.get("start_seconds", 0.0)),
                            end_seconds=float(sc_data.get("end_seconds", max(0.5, asset.duration_seconds))),
                            activity_type=str(sc_data.get("activity_type", "general_event"))[:80],
                            visual_description=str(sc_data.get("visual_description", "")),
                            transcript_excerpt=str(sc_data.get("transcript_excerpt", "")),
                            relevance_score=float(sc_data.get("event_relevance_score", 5.0)),
                            has_audible_speech=bool(sc_data.get("has_audible_speech", False)),
                            recommended_crop_mode=str(sc_data.get("recommended_crop_mode", "crop"))[:20],
                            keyframe_paths=list(sc_data.get("keyframe_paths", [])),
                            suggested_caption=str(sc_data.get("suggested_caption", "")),
                        )
                    )
                    count += 1
                s.commit()
                return count

        saved_count = await asyncio.to_thread(_persist_asset_result)
        if handoff.status == "failed":
            def _fail_run() -> None:
                with session_factory() as s:
                    run = s.get(AgentRun, run_id)
                    if run:
                        run.status = "failed"
                        run.error_message = handoff.error_message
                        run.completed_at = datetime.now(timezone.utc)
                        s.commit()

            await asyncio.to_thread(_fail_run)
            if handoff.error_status_code in (400, 401, 404, 503):
                raise NonRetryableJobError(handoff.error_message, status_code=handoff.error_status_code)
            raise RuntimeError(handoff.error_message)

        total_scenes_persisted += saved_count
        asset_summaries.append({"asset_id": asset_id, "scenes": saved_count})

    # Finalize AgentRun + UsageRecord + EventProject status cleanly
    def _finish_run() -> None:
        with session_factory() as s:
            run = s.get(AgentRun, run_id)
            if run:
                run.status = "completed"
                run.output_summary = f"Analyzed {total} video(s) into {total_scenes_persisted} scenes."
                run.memory_used_summary = recall_res.memory_used_summary
                run.final_output_json = {"assets": asset_summaries, "total_scenes": total_scenes_persisted}
                run.completed_at = datetime.now(timezone.utc)

            if total_tokens > 0:
                s.add(
                    UsageRecord(
                        user_id=user_id,
                        plan_id=snap["plan_id"],
                        action_type="llm_tokens",
                        units=total_tokens,
                        metadata_json={"workflow_type": "event_video_analysis", "project_id": project_id},
                    )
                )

            proj = s.get(EventProject, project_id)
            if proj:
                proj.agent_run_id = run_id
                proj.status = "analyzed"
                proj.progress_percent = 100
                proj.progress_stage = "analyzed"
                proj.progress_message = (
                    f"Analyzed {total} video(s) and detected {total_scenes_persisted} meaningful scenes."
                )
            s.commit()

    await asyncio.to_thread(_finish_run)


async def run_event_storyboard_worker(
    job_id: int,
    project_id: int,
    user_id: int,
    session_factory: sessionmaker,
    *,
    allow_preview_fallback: bool = False,
    auto_analyze_if_needed: bool = False,
) -> None:
    """Phase C1 worker: run EventDirectorAgent across all analyzed scenes and save validated EDL."""
    if auto_analyze_if_needed:
        def _needs_analysis() -> bool:
            with session_factory() as s:
                proj = s.scalar(
                    select(EventProject)
                    .options(selectinload(EventProject.assets).selectinload(ProjectMediaAsset.scenes))
                    .where(EventProject.id == project_id, EventProject.user_id == user_id)
                )
                if not proj:
                    raise NonRetryableJobError("Event project not found.")
                vids = [a for a in proj.assets if a.asset_kind == "video"]
                if not vids:
                    raise NonRetryableJobError("Upload at least one event video first.")
                return any(a.analysis_status != "analyzed" or not a.scenes for a in vids)

        if await asyncio.to_thread(_needs_analysis):
            await run_event_analysis_worker(
                job_id,
                project_id,
                user_id,
                session_factory,
                force_reanalyze=False,
                allow_preview_fallback=allow_preview_fallback,
            )

    await asyncio.to_thread(
        _update_project_job_state,
        session_factory,
        job_id=job_id,
        project_id=project_id,
        status="planning_storyboard",
        progress_percent=52,
        stage="planning_storyboard",
        message="Planning narrative sequence, captions, and pacing with EventDirectorAgent…",
    )

    def _load_director_inputs() -> Dict[str, Any]:
        with session_factory() as s:
            proj = s.scalar(
                select(EventProject)
                .options(selectinload(EventProject.assets).selectinload(ProjectMediaAsset.scenes))
                .where(EventProject.id == project_id, EventProject.user_id == user_id)
            )
            if not proj:
                raise NonRetryableJobError("Event project not found.")

            videos = [a for a in proj.assets if a.asset_kind == "video"]
            if not videos:
                raise NonRetryableJobError("No uploaded event videos available for storyboard generation.")

            voice_asset = next((a for a in proj.assets if a.id == proj.voiceover_asset_id), None)
            all_scenes = []
            for v in videos:
                for sc in v.scenes:
                    all_scenes.append(
                        {
                            "id": sc.id,
                            "asset_id": v.id,
                            "filename": v.original_filename,
                            "start_seconds": sc.start_seconds,
                            "end_seconds": sc.end_seconds,
                            "activity_type": sc.activity_type,
                            "visual_description": sc.visual_description,
                            "transcript_excerpt": sc.transcript_excerpt,
                            "relevance_score": sc.relevance_score,
                            "recommended_crop_mode": sc.recommended_crop_mode,
                            "suggested_caption": sc.suggested_caption,
                        }
                    )

            user = s.get(User, user_id)
            profile = s.scalar(select(CreatorProfile).where(CreatorProfile.user_id == user_id))
            prefs = s.scalar(select(CreatorPreference).where(CreatorPreference.user_id == user_id))

            run = AgentRun(
                user_id=user_id,
                workflow_type="event_storyboard_generation",
                request_text=proj.custom_instructions or f"Direct highlight reel for {proj.event_name}",
                status="running",
                selected_agents=["EventDirectorAgent"],
                input_summary=f"Event='{proj.event_name}'; Scenes={len(all_scenes)}; Target={proj.target_duration_seconds}s",
            )
            s.add(run)
            s.commit()
            s.refresh(run)

            return {
                "run_id": run.id,
                "plan_id": user.plan_id if user else None,
                "custom_instructions": proj.custom_instructions or proj.event_description or proj.event_name,
                "event_brief": {
                    "event_name": proj.event_name,
                    "event_description": proj.event_description,
                    "event_date": proj.event_date,
                    "event_location": proj.event_location,
                    "organizer": proj.organizer,
                    "highlights": list(proj.highlights or []),
                    "target_duration_seconds": proj.target_duration_seconds,
                    "aspect_ratio": proj.aspect_ratio,
                    "style_preset": proj.style_preset,
                    "audio_mode": proj.audio_mode,
                    "narration_source": proj.narration_source,
                    "has_uploaded_voiceover": voice_asset is not None,
                    "voiceover_duration": voice_asset.duration_seconds if voice_asset else 0.0,
                    "include_title_cards": proj.include_title_cards,
                    "include_original_audio": proj.include_original_audio,
                },
                "assets_info": [
                    {
                        "id": v.id,
                        "filename": v.original_filename,
                        "duration_seconds": v.duration_seconds,
                        "width": v.width,
                        "height": v.height,
                        "has_audio_stream": v.has_audio_stream,
                        "summary": (v.analysis_json or {}).get("overall_summary", ""),
                    }
                    for v in videos
                ],
                "scenes_pool": all_scenes,
                "profile": {
                    "creator_name": profile.creator_name if profile else (user.full_name if user else "Organizer"),
                    "niche": profile.niche if profile else "Events",
                    "target_audience": profile.target_audience if profile else "Attendees",
                },
                "prefs": {
                    "preferred_language": prefs.preferred_language if prefs else "English",
                    "content_tone": prefs.content_tone if prefs else proj.style_preset,
                },
            }

    inputs = await asyncio.to_thread(_load_director_inputs)
    with session_factory() as mem_db:
        recall_res = await hindsight_service.recall_memories(
            db=mem_db,
            user_id=user_id,
            query=f"Storyboarding preferences for {inputs['event_brief']['event_name']}",
            budget="low",
        )
    recalled = recall_res.hindsight_memories or recall_res.relational_fallback_facts

    ctx = AgentExecutionContext(
        user_id=user_id,
        run_id=inputs["run_id"],
        step_order=1,
        request_text=inputs["custom_instructions"],
        workflow_type="event_storyboard_generation",
        creator_profile=inputs["profile"],
        creator_preferences=inputs["prefs"],
        recalled_memories=recalled,
        extra_inputs={
            "event_brief": inputs["event_brief"],
            "assets_info": inputs["assets_info"],
            "scenes_pool": inputs["scenes_pool"],
        },
        allow_preview_fallback=allow_preview_fallback,
    )
    handoff = await _director_agent.execute(ctx)

    def _save_edl() -> None:
        with session_factory() as s:
            s.add(
                AgentMessage(
                    user_id=user_id,
                    agent_run_id=inputs["run_id"],
                    step_order=1,
                    agent_name=handoff.agent_name,
                    task_id=handoff.task_id,
                    status=handoff.status,
                    input_summary=f"Directed {len(inputs['scenes_pool'])} scenes across {len(inputs['assets_info'])} clips",
                    output_summary=(
                        handoff.structured_output.get("storyboard_theme", "")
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
            )
            run = s.get(AgentRun, inputs["run_id"])
            if run:
                run.status = "completed" if handoff.status == "completed" else "failed"
                run.error_message = handoff.error_message
                run.output_summary = handoff.structured_output.get("storyboard_theme", "")
                run.final_output_json = handoff.structured_output
                run.completed_at = datetime.now(timezone.utc)

            if handoff.tokens_used > 0:
                s.add(
                    UsageRecord(
                        user_id=user_id,
                        plan_id=inputs["plan_id"],
                        action_type="llm_tokens",
                        units=handoff.tokens_used,
                        metadata_json={"workflow_type": "event_storyboard_generation", "project_id": project_id},
                    )
                )

            proj = s.get(EventProject, project_id)
            if proj and handoff.status == "completed":
                proj.agent_run_id = inputs["run_id"]
                proj.storyboard_edl_json = handoff.structured_output
                proj.status = "storyboard_ready"
                proj.progress_percent = 100
                proj.progress_stage = "storyboard_ready"
                proj.progress_message = (
                    f"AI Storyboard ready ({len(handoff.structured_output.get('timeline_clips', []))} scenes selected)."
                )
            s.commit()

    await asyncio.to_thread(_save_edl)
    if handoff.status == "failed":
        if handoff.error_status_code in (400, 401, 404, 503):
            raise NonRetryableJobError(handoff.error_message, status_code=handoff.error_status_code)
        raise RuntimeError(handoff.error_message)


async def run_event_render_worker(
    job_id: int,
    project_id: int,
    user_id: int,
    session_factory: sessionmaker,
    *,
    allow_preview_fallback: bool = False,
    auto_generate_pipeline: bool = True,
) -> None:
    """
    Phase C2-C4 full rendering worker:
    Ensures scenes + storyboard exist (if auto_generate_pipeline), prepares audio strictly per audio_mode,
    renders branded H.264/AAC (or silent -an) MP4 with captions, and preserves uploaded assets on any error.
    """
    if auto_generate_pipeline:
        def _needs_storyboard() -> bool:
            with session_factory() as s:
                proj = s.get(EventProject, project_id)
                if not proj or proj.user_id != user_id:
                    raise NonRetryableJobError("Event project not found.")
                edl = proj.storyboard_edl_json or {}
                return not bool(isinstance(edl, dict) and edl.get("timeline_clips"))

        if await asyncio.to_thread(_needs_storyboard):
            await run_event_storyboard_worker(
                job_id,
                project_id,
                user_id,
                session_factory,
                allow_preview_fallback=allow_preview_fallback,
                auto_analyze_if_needed=True,
            )

    await asyncio.to_thread(
        _update_project_job_state,
        session_factory,
        job_id=job_id,
        project_id=project_id,
        status="preparing_audio",
        progress_percent=56,
        stage="preparing_audio",
        message="Preparing narration, music mix, and subtitle timings…",
    )

    def _load_render_data() -> Dict[str, Any]:
        with session_factory() as s:
            proj = s.scalar(
                select(EventProject)
                .options(selectinload(EventProject.assets))
                .where(EventProject.id == project_id, EventProject.user_id == user_id)
            )
            if not proj:
                raise NonRetryableJobError("Event project not found.")
            edl = dict(proj.storyboard_edl_json or {})
            if not edl.get("timeline_clips"):
                raise NonRetryableJobError("No storyboard clips available to render. Generate storyboard first.")

            assets_by_id = {
                a.id: {
                    "id": a.id,
                    "asset_kind": a.asset_kind,
                    "file_path": a.file_path,
                    "duration_seconds": a.duration_seconds,
                    "has_audio_stream": a.has_audio_stream,
                    "transcript_segments_json": list(a.transcript_segments_json or []),
                }
                for a in proj.assets
            }
            user = s.get(User, user_id)
            return {
                "plan_id": user.plan_id if user else None,
                "event_name": proj.event_name,
                "event_date": proj.event_date,
                "event_location": proj.event_location,
                "organizer": proj.organizer,
                "brand_color": proj.brand_color,
                "aspect_ratio": proj.aspect_ratio,
                "audio_mode": proj.audio_mode,
                "narration_source": proj.narration_source,
                "voiceover_asset_id": proj.voiceover_asset_id,
                "music_asset_id": proj.music_asset_id,
                "music_track_key": proj.music_track_key,
                "logo_asset_id": proj.logo_asset_id,
                "tts_voice": proj.tts_voice,
                "captions_enabled": proj.captions_enabled,
                "include_title_cards": proj.include_title_cards,
                "use_event_logo": proj.use_event_logo,
                "storyboard_edl": edl,
                "assets_by_id": assets_by_id,
                "old_output": proj.output_file_path,
                "old_subtitle": proj.subtitle_file_path,
            }

    rdata = await asyncio.to_thread(_load_render_data)
    assets_by_id = rdata["assets_by_id"]
    edl = rdata["storyboard_edl"]
    audio_mode = rdata["audio_mode"]

    audio_plan = PreparedAudioMixPlan(audio_mode=audio_mode)
    voiceover_segments: List[Dict[str, Any]] = []
    created_tts_id: Optional[int] = None

    # Enforce strict audio mode policies (NEVER synthesize narration for music_only or silent!)
    if audio_mode in ("narration_only", "narration_and_music"):
        vo_asset = assets_by_id.get(rdata["voiceover_asset_id"]) if rdata["voiceover_asset_id"] else None
        if vo_asset and Path(vo_asset["file_path"]).exists():
            audio_plan.narration_path = Path(vo_asset["file_path"])
            audio_plan.narration_source = "uploaded_voiceover"
            audio_plan.narration_duration = float(vo_asset["duration_seconds"] or 0.0)
            voiceover_segments = list(vo_asset.get("transcript_segments_json") or [])
            if not voiceover_segments and groq_service.is_configured:
                try:
                    tr = await groq_service.transcribe_audio(audio_plan.narration_path)
                    voiceover_segments = [
                        {"start": s.start, "end": s.end, "text": s.text} for s in tr.segments
                    ]
                except GroqServiceError:
                    pass
        else:
            narr_text = str(edl.get("narration_script") or "").strip()
            if narr_text and rdata["narration_source"] != "none":
                try:
                    synth = await tts_service.synthesize_to_mp3(
                        text=narr_text,
                        voice=rdata["tts_voice"] or settings.EDGE_TTS_DEFAULT_VOICE,
                    )
                    dur = await probe_duration_seconds(synth.file_path)
                    final_tts_dur = round(dur, 2) if dur > 0 else synth.duration_seconds
                    audio_plan.narration_path = synth.file_path
                    audio_plan.narration_source = "edge_tts"
                    audio_plan.narration_duration = final_tts_dur
                    audio_plan.tts_boundaries = synth.boundaries

                    def _save_tts_row() -> int:
                        with session_factory() as s:
                            rec = GeneratedAudio(
                                user_id=user_id,
                                title=f"{rdata['event_name']} Narration",
                                source_text=narr_text,
                                voice=synth.voice,
                                language=synth.language[:80],
                                rate="+0%",
                                pitch="+0Hz",
                                file_path=str(synth.file_path),
                                safe_filename=synth.safe_filename,
                                mime_type="audio/mpeg",
                                size_bytes=synth.size_bytes,
                                duration_seconds=final_tts_dur,
                                status="ready",
                                error_message="",
                            )
                            s.add(rec)
                            s.commit()
                            s.refresh(rec)
                            return rec.id

                    created_tts_id = await asyncio.to_thread(_save_tts_row)
                except TTSServiceError as exc:
                    logger.warning("Edge TTS narration failed cleanly during event render: %s", exc.message)
                    if audio_mode == "narration_only" and not allow_preview_fallback:
                        raise NonRetryableJobError(f"TTS narration failed: {exc.message}", status_code=exc.status_code)

    if audio_mode in ("music_only", "narration_and_music"):
        m_asset = assets_by_id.get(rdata["music_asset_id"]) if rdata["music_asset_id"] else None
        if m_asset and Path(m_asset["file_path"]).exists():
            audio_plan.music_path = Path(m_asset["file_path"])
            audio_plan.music_track_used = "uploaded_music"
        else:
            bundled = await resolve_bundled_music_path(rdata["music_track_key"])
            if bundled and bundled.exists():
                audio_plan.music_path = bundled
                audio_plan.music_track_used = bundled.stem

    logo_asset = assets_by_id.get(rdata["logo_asset_id"]) if rdata["logo_asset_id"] else None
    logo_path = Path(logo_asset["file_path"]) if (logo_asset and Path(logo_asset["file_path"]).exists()) else None

    async def _progress_cb(stage_val: str, pct_val: int, msg_val: str) -> None:
        await asyncio.to_thread(
            _update_project_job_state,
            session_factory,
            job_id=job_id,
            project_id=project_id,
            status=stage_val,
            progress_percent=pct_val,
            stage=stage_val,
            message=msg_val,
        )

    try:
        out_path, safe_name, srt_path, out_dur, out_size, out_meta = await render_event_reel(
            project_id=project_id,
            event_name=rdata["event_name"],
            event_date=rdata["event_date"],
            event_location=rdata["event_location"],
            organizer=rdata["organizer"],
            brand_color=rdata["brand_color"],
            aspect_ratio=rdata["aspect_ratio"],
            include_title_cards=rdata["include_title_cards"],
            captions_enabled=rdata["captions_enabled"],
            use_event_logo=rdata["use_event_logo"],
            logo_path=logo_path,
            storyboard_edl=edl,
            assets_by_id=assets_by_id,
            audio_plan=audio_plan,
            voiceover_segments=voiceover_segments,
            progress_cb=_progress_cb,
        )
    except VideoAssemblyError as exc:
        if exc.status_code in (400, 422):
            raise NonRetryableJobError(exc.message, status_code=exc.status_code) from exc
        raise

    def _finalize() -> None:
        with session_factory() as s:
            proj = s.get(EventProject, project_id)
            if proj:
                proj.status = "completed"
                proj.progress_percent = 100
                proj.progress_stage = "completed"
                proj.progress_message = "Event highlight reel rendered and ready for preview & download."
                proj.output_file_path = str(out_path)
                proj.output_safe_filename = safe_name
                proj.subtitle_file_path = str(srt_path) if srt_path else ""
                proj.output_duration_seconds = out_dur
                proj.output_size_bytes = out_size
                proj.output_metadata_json = out_meta
                if created_tts_id is not None:
                    proj.tts_audio_id = created_tts_id
                proj.error_message = ""
                s.add(
                    UsageRecord(
                        user_id=user_id,
                        plan_id=rdata["plan_id"],
                        action_type="event_video_render",
                        units=1,
                        metadata_json={
                            "project_id": project_id,
                            "duration_seconds": out_dur,
                            "audio_mode": audio_mode,
                        },
                    )
                )
            s.commit()

    await asyncio.to_thread(_finalize)

    export_root = Path(settings.EVENT_VIDEO_EXPORT_DIR)
    if rdata["old_output"] and rdata["old_output"] != str(out_path):
        safe_unlink_within(rdata["old_output"], (export_root,))
    if rdata["old_subtitle"] and (not srt_path or rdata["old_subtitle"] != str(srt_path)):
        safe_unlink_within(rdata["old_subtitle"], (export_root,))

