import json
from typing import Any, Dict, List

from app.agents.base import AgentExecutionContext, BaseAgent
from app.schemas.agent import (
    AgentHandoff,
    DirectorTimelineClip,
    EventDirectorOutput,
)


def _trim_slots_to_budget(
    slots: List[Dict[str, Any]],
    asset_durations: Dict[int, float],
    target_footage_seconds: float,
) -> List[Dict[str, Any]]:
    """
    Deterministically fit timeline slot durations to the requested target video duration
    accounting for crossfade overlaps and source clip bounds.
    """
    if not slots:
        return slots

    # Clamp each slot against actual source asset bounds first
    clamped: List[Dict[str, Any]] = []
    for sl in slots:
        aid = int(sl["asset_id"])
        max_dur = max(1.0, float(asset_durations.get(aid, 5.0)))
        s = max(0.0, min(float(sl.get("start_seconds", 0.0)), max(0.0, max_dur - 0.6)))
        e = max(s + 0.6, min(float(sl.get("end_seconds", max_dur)), max_dur))
        sl_copy = dict(sl)
        sl_copy["start_seconds"] = round(s, 2)
        sl_copy["end_seconds"] = round(e, 2)
        clamped.append(sl_copy)

    fade_overlap = sum(
        0.4 for idx in range(1, len(clamped)) if clamped[idx].get("transition", "crossfade") == "crossfade"
    )
    desired_sum = max(3.0, target_footage_seconds + fade_overlap)
    current_sum = sum(sl["end_seconds"] - sl["start_seconds"] for sl in clamped)

    if current_sum <= 0.1:
        return clamped

    # If clips exceed target budget, trim proportionally down (minimum 1.4s per clip when feasible)
    if current_sum > desired_sum * 1.05:
        scale = desired_sum / current_sum
        min_seg = min(1.4, desired_sum / max(1, len(clamped)))
        for sl in clamped:
            orig_len = sl["end_seconds"] - sl["start_seconds"]
            new_len = max(min_seg, orig_len * scale)
            new_len = min(orig_len, new_len)
            sl["end_seconds"] = round(sl["start_seconds"] + new_len, 2)
    elif current_sum < desired_sum * 0.88:
        # Try expanding intervals cleanly within their source asset bounds before looping
        deficit = desired_sum - current_sum
        for sl in clamped:
            if deficit <= 0.2:
                break
            aid = int(sl["asset_id"])
            max_dur = float(asset_durations.get(aid, sl["end_seconds"]))
            headroom_end = max(0.0, max_dur - sl["end_seconds"])
            headroom_start = max(0.0, sl["start_seconds"])
            take_end = min(headroom_end, deficit * 0.7)
            sl["end_seconds"] = round(sl["end_seconds"] + take_end, 2)
            deficit -= take_end
            if deficit > 0.2 and headroom_start > 0:
                take_start = min(headroom_start, deficit)
                sl["start_seconds"] = round(sl["start_seconds"] - take_start, 2)
                deficit -= take_start

        # If total unique source duration across all assets is still shorter than target duration, loop top slots
        cur_after_expand = sum(sl["end_seconds"] - sl["start_seconds"] for sl in clamped)
        base_count = len(clamped)
        idx = 0
        while cur_after_expand < desired_sum * 0.94 and len(clamped) < 28 and base_count > 0:
            src = dict(clamped[idx % base_count])
            src_len = src["end_seconds"] - src["start_seconds"]
            needed = max(1.2, desired_sum - cur_after_expand)
            if needed < src_len:
                src["end_seconds"] = round(src["start_seconds"] + needed, 2)
            src["narrative_role"] = src.get("narrative_role", "highlight")
            clamped.append(src)
            cur_after_expand += src["end_seconds"] - src["start_seconds"]
            idx += 1

    # Re-index slots cleanly
    for i, sl in enumerate(clamped):
        sl["slot_index"] = i
        if i == 0:
            sl["transition"] = "none"
    return clamped


class EventDirectorAgent(BaseAgent):
    """
    AI Video Director coordinating scene selection across multiple uploaded videos,
    narrative sequencing, target duration budgeting, audio-mode compliance, and captions.
    """

    name = "EventDirectorAgent"
    role_summary = "Plans cohesive highlight reel EDL storyboards across analyzed multi-video event scenes."

    async def execute(self, ctx: AgentExecutionContext) -> AgentHandoff:
        event_brief: Dict[str, Any] = dict(ctx.extra_inputs.get("event_brief") or {})
        assets_info: List[Dict[str, Any]] = list(ctx.extra_inputs.get("assets_info") or [])
        scenes_pool: List[Dict[str, Any]] = list(ctx.extra_inputs.get("scenes_pool") or [])

        target_duration = max(10, int(event_brief.get("target_duration_seconds") or 60))
        audio_mode = str(event_brief.get("audio_mode") or "narration_and_music")
        narration_source = str(event_brief.get("narration_source") or "auto")
        has_uploaded_voiceover = bool(event_brief.get("has_uploaded_voiceover"))
        voiceover_duration = float(event_brief.get("voiceover_duration") or 0.0)
        include_title_cards = bool(event_brief.get("include_title_cards", True))
        include_original_audio = bool(event_brief.get("include_original_audio", False))
        aspect_ratio = str(event_brief.get("aspect_ratio") or "9:16")
        style_preset = str(event_brief.get("style_preset") or "professional")

        if not assets_info or not scenes_pool:
            return AgentHandoff(
                agent_name=self.name,
                task_id=f"run_{ctx.run_id}_step_{ctx.step_order}",
                status="failed",
                structured_output={},
                validation_warnings=["Analyzed scenes are required before generating a storyboard."],
                next_recommended_action="Run video scene analysis first.",
                error_message="No analyzed video scenes found for EventDirectorAgent.",
                error_status_code=400,
            )

        wants_tts_script = (
            audio_mode in ("narration_only", "narration_and_music")
            and not has_uploaded_voiceover
            and narration_source != "none"
        )
        effective_target = (
            round(voiceover_duration)
            if (has_uploaded_voiceover and voiceover_duration >= 5.0 and audio_mode in ("narration_only", "narration_and_music"))
            else target_duration
        )
        card_overhead = 4.2 if include_title_cards else 0.0
        footage_budget = max(4.0, float(effective_target) - card_overhead)
        word_target = max(15, int(effective_target * 2.1))

        system_prompt = (
            "You are the Lead Event Video Director Agent in CreatorOS AI.\n"
            "Your job is to transform analyzed multi-video scenes and event details into a compelling, chronologically/narratively structured "
            "Edit Decision List (EDL) for a promotional highlight reel.\n"
            "DIRECTOR RULES:\n"
            "1. Select the BEST moments across ALL relevant uploaded videos (never concatenate boring/unselected filler, and avoid repeating the same scene unless footage is scarce).\n"
            "2. Interpret the user's custom instructions faithfully (e.g., if requested 'event intro -> participants working -> team discussions -> project demos -> event branding', sequence narrative_role in that order).\n"
            "3. Every timeline clip MUST reference a valid asset_id and scene_id from the supplied scene pool, with start_seconds and end_seconds strictly inside that asset's duration.\n"
            f"4. Aim total video footage duration around {footage_budget:.1f} seconds (final output with title cards = ~{effective_target}s).\n"
            f"5. Output aspect ratio is '{aspect_ratio}' and style preset is '{style_preset}'. Keep recommended crop_mode ('fit_blur' for coding/presentation screens, 'crop' for camera shots).\n"
            + (
                f"6. AUDIO MODE '{audio_mode}': Write an engaging narration_script (~{word_target} words) aligned with the storyboard arc.\n"
                if wants_tts_script
                else f"6. AUDIO MODE '{audio_mode}' / voiceover already supplied: Set narration_script to an EMPTY string \"\" — do NOT invent spoken narration.\n"
            )
            + "7. Write concise, vivid 3-8 word overlay captions for each selected clip."
        )

        user_prompt = (
            f"Event Brief: {json.dumps(event_brief, ensure_ascii=False)}\n"
            f"Organizer Memories: {ctx.memory_context_block()}\n"
            f"Custom User Instructions: {ctx.request_text}\n\n"
            f"Uploaded Videos Summary: {json.dumps(assets_info, ensure_ascii=False)}\n"
            f"Analyzed Candidate Scenes Pool ({len(scenes_pool)} scenes):\n{json.dumps(scenes_pool, ensure_ascii=False)}"
        )

        valid_asset_ids = {int(a["id"]): float(a["duration_seconds"] or 5.0) for a in assets_info}
        scenes_by_id = {int(sc["id"]): sc for sc in scenes_pool if sc.get("id") is not None}

        def _fallback() -> EventDirectorOutput:
            # Deterministic narrative role priority ordering
            role_order = {
                "event_intro_venue": 0,
                "crowd_atmosphere": 1,
                "participants_working": 2,
                "coding_development": 3,
                "team_discussion": 4,
                "project_demo": 5,
                "judging_evaluation": 6,
                "award_highlights": 7,
                "general_event": 8,
            }
            sorted_pool = sorted(
                scenes_pool,
                key=lambda x: (
                    role_order.get(str(x.get("activity_type", "general_event")), 8),
                    -float(x.get("relevance_score", 5.0)),
                ),
            )
            chosen: List[DirectorTimelineClip] = []
            used_assets = set()
            # First pass: take highest-scoring scene from every video for broad coverage
            for aid in valid_asset_ids:
                best_for_asset = [s for s in sorted_pool if int(s["asset_id"]) == aid]
                if best_for_asset:
                    sc = best_for_asset[0]
                    used_assets.add(aid)
                    chosen.append(
                        DirectorTimelineClip(
                            asset_id=int(sc["asset_id"]),
                            scene_id=sc.get("id"),
                            start_seconds=float(sc["start_seconds"]),
                            end_seconds=float(sc["end_seconds"]),
                            narrative_role=_map_activity_to_role(str(sc.get("activity_type", ""))),
                            transition="crossfade" if len(chosen) > 0 else "none",
                            crop_mode=str(sc.get("recommended_crop_mode", "crop")),
                            caption=str(sc.get("suggested_caption") or event_brief.get("event_name", "Highlight"))[:120],
                            visual_note=str(sc.get("visual_description") or "")[:180],
                            use_clip_audio=bool(include_original_audio and audio_mode != "silent"),
                        )
                    )
            # Second pass: add additional top scenes if budget permits
            for sc in sorted_pool:
                if len(chosen) >= 8:
                    break
                if any(c.scene_id == sc.get("id") for c in chosen):
                    continue
                chosen.append(
                    DirectorTimelineClip(
                        asset_id=int(sc["asset_id"]),
                        scene_id=sc.get("id"),
                        start_seconds=float(sc["start_seconds"]),
                        end_seconds=float(sc["end_seconds"]),
                        narrative_role=_map_activity_to_role(str(sc.get("activity_type", ""))),
                        transition="crossfade",
                        crop_mode=str(sc.get("recommended_crop_mode", "crop")),
                        caption=str(sc.get("suggested_caption") or event_brief.get("event_name", "Highlight"))[:120],
                        visual_note=str(sc.get("visual_description") or "")[:180],
                        use_clip_audio=bool(include_original_audio and audio_mode != "silent"),
                    )
                )

            ev_name = str(event_brief.get("event_name") or "Event Highlights")
            sub_parts = [str(event_brief.get("event_date") or "").strip(), str(event_brief.get("event_location") or "").strip()]
            subtitle = " · ".join(p for p in sub_parts if p) or str(event_brief.get("organizer") or "")
            narration = (
                f"Welcome to {ev_name}. Watch builders collaborate, write code, and demo live innovations."
                if wants_tts_script
                else ""
            )
            return EventDirectorOutput(
                storyboard_theme=f"{ev_name} — {style_preset.title()} Reel",
                title_card_text=ev_name,
                title_card_subtitle=subtitle,
                outro_card_text=ev_name,
                outro_card_subtitle=str(event_brief.get("organizer") or "Highlights Reel"),
                narration_script=narration,
                timeline_clips=chosen,
            )

        handoff = await self.run_structured(
            ctx=ctx,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_model=EventDirectorOutput,
            next_recommended_action="Render storyboard clips, captions, branding, and audio via FFmpeg.",
            fallback_builder=_fallback,
            temperature=0.35,
            max_tokens=3200,
        )

        # Deterministic post-validation: prevent hallucinated IDs, invalid timestamps, or unwanted narration!
        if handoff.status == "completed" and handoff.structured_output:
            out = handoff.structured_output
            if not wants_tts_script:
                out["narration_script"] = ""

            raw_clips = out.get("timeline_clips") or []
            filtered_clips: List[Dict[str, Any]] = []
            seen_windows = set()
            for sl in raw_clips:
                aid = sl.get("asset_id")
                if aid not in valid_asset_ids:
                    sc_ref = scenes_by_id.get(sl.get("scene_id") or -1)
                    if sc_ref:
                        aid = int(sc_ref["asset_id"])
                    else:
                        continue
                win_key = (int(aid), round(float(sl.get("start_seconds", 0)), 1), round(float(sl.get("end_seconds", 0)), 1))
                if win_key in seen_windows:
                    continue
                seen_windows.add(win_key)
                sl_norm = dict(sl)
                sl_norm["asset_id"] = int(aid)
                sl_norm["use_clip_audio"] = bool(
                    include_original_audio and audio_mode != "silent" and sl.get("use_clip_audio", include_original_audio)
                )
                filtered_clips.append(sl_norm)

            # Ensure multi-video coverage if >1 asset analyzed & director ignored assets
            used_aids = {c["asset_id"] for c in filtered_clips}
            for aid in valid_asset_ids:
                if aid not in used_aids:
                    cand = [s for s in scenes_pool if int(s["asset_id"]) == aid]
                    if cand:
                        sc = cand[0]
                        filtered_clips.append(
                            {
                                "asset_id": aid,
                                "scene_id": sc.get("id"),
                                "start_seconds": float(sc["start_seconds"]),
                                "end_seconds": float(sc["end_seconds"]),
                                "narrative_role": _map_activity_to_role(str(sc.get("activity_type", ""))),
                                "transition": "crossfade",
                                "crop_mode": str(sc.get("recommended_crop_mode", "crop")),
                                "caption": str(sc.get("suggested_caption") or "")[:120],
                                "visual_note": str(sc.get("visual_description") or "")[:180],
                                "use_clip_audio": bool(include_original_audio and audio_mode != "silent"),
                            }
                        )

            if not filtered_clips:
                fb = _fallback()
                filtered_clips = [c.model_dump() for c in fb.timeline_clips]

            out["timeline_clips"] = _trim_slots_to_budget(
                filtered_clips,
                valid_asset_ids,
                target_footage_seconds=footage_budget,
            )

        return handoff


def _map_activity_to_role(activity_type: str) -> str:
    mapping = {
        "event_intro_venue": "opening_venue",
        "participants_working": "participants_working",
        "coding_development": "participants_working",
        "team_discussion": "team_collaboration",
        "project_demo": "project_demo",
        "judging_evaluation": "judging_moments",
        "award_highlights": "awards_climax",
        "crowd_atmosphere": "opening_venue",
    }
    return mapping.get(activity_type, "highlight")
