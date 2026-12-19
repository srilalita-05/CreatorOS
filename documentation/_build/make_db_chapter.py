"""Generate the database chapter from facts.json plus manually reviewed notes."""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
facts = json.loads((BASE / "facts.json").read_text(encoding="utf-8"))
tables = {t["name"]: t for t in facts["tables"]}

GROUP_ORDER = [
    ("Identity, account, and workspace", ["users", "revoked_tokens", "subscription_plans", "creator_profiles", "creator_preferences", "social_accounts"]),
    ("Content, versions, feedback, and planning", ["content_ideas", "content_items", "content_versions", "content_feedback", "content_schedules"]),
    ("Video, audio narration, and assembled-video pipeline", ["uploaded_videos", "video_transcripts", "video_clips", "generated_audio", "video_projects"]),
    ("Agents, analytics, usage, and memory audit", ["agent_runs", "agent_messages", "analytics_records", "usage_records", "memory_events"]),
    ("Event Reel video pipeline", ["event_projects", "project_media_assets", "project_detected_scenes", "event_jobs"]),
]

META = {
    "revoked_tokens": {
        "purpose": "Stores the unique ID (`jti`) of each logged-out JWT so `get_current_user()` can reject it before natural expiry. It is not linked to `users` by a foreign key, so token rows remain when a user is deleted by demo reset and are pruned separately when expired rows are removed during logout.",
        "owner": "Authentication state; checked on every protected request that carries a `jti` claim.",
        "notes": {
            "jti": "JWT ID (UUID string) copied from the token claim. Unique index. Tokens issued before the revocation feature have no `jti` and cannot be revoked here.",
            "expires_at": "Token expiry copied from the JWT. Used to delete expired revocation rows during logout.",
            "revoked_at": "Time the logout revocation row was written (UTC default function).",
        },
        "extra": "Added by Alembic migration `9c1f2a7b3d4e` (revision after the initial schema). The live metadata now has 25 mapped tables after `b4d2e8a1c7f0` added `generated_audio` and `video_projects` and `c8f1d2e3a4b5` added the four Event Reel tables; older documentation that says 18 models does not count these later tables.",
    },
    "subscription_plans": {
        "purpose": "Reference table of creator plans seeded at startup by `ensure_default_plans()`: `free` (USD 0, 150 runs, 60 video minutes), `creator_pro` (USD 29, 1,500 runs, 600 minutes), and `studio` (USD 79, 5,000 runs, 1,800 minutes).",
        "owner": "Shared reference data; users and usage records point to a plan with `ON DELETE SET NULL`.",
        "notes": {
            "slug": "Stable plan identifier (`free`, `creator_pro`, `studio`). Unique.",
            "monthly_ai_runs_limit": "Displayed on the dashboard for the user's plan. It is not enforced by any route, and the dashboard count is all-time, not per month.",
            "monthly_price_usd": "Informational price. CreatorOS has no payment or billing flow.",
            "features_json": "JSON dictionary intended for plan features. No plan-management or billing UI exists.",
        },
        "extra": "There is no API to change a user's plan; all users created by registration or demo seeding are assigned the Free plan.",
    },
    "users": {
        "purpose": "Core account table. Holds one row per creator, the bcrypt password hash, active/demo/onboarding flags, and the optional plan link. Almost every domain table has `user_id` referencing this table with cascade delete.",
        "owner": "One row per registered or demo account. Ownership checks use `users.id` from the JWT `sub` claim.",
        "notes": {
            "email": "Normalized lowercase, trimmed, unique, indexed. Login and registration look up by email.",
            "hashed_password": "bcrypt hash with 12 rounds. The plain password is never stored. Demo account uses the publicly documented demo password.",
            "is_active": "Inactive users are rejected at login (`403`) and by `get_current_user` (`401`); no UI or API changes this flag.",
            "is_demo": "Marks the seeded demo account. Enables `POST /demo/reset` and the Reset Demo button. Demo credentials are intentionally public.",
            "onboarding_completed": "Set true by a successful onboarding save. Login and registration route the browser to onboarding while false.",
            "plan_id": "FK to `subscription_plans.id` (`SET NULL`). New users get the Free plan.",
        },
        "extra": "No self-service account deletion endpoint exists. The only user deletion path is demo reset, which deletes and recreates the demo row.",
    },
    "creator_profiles": {
        "purpose": "Stores identity and audience information collected in onboarding: creator/channel name, niche, sub-niches, target audience, age range, experience level, and bio summary.",
        "owner": "One row per user; `user_id` is unique.",
        "notes": {
            "user_id": "Unique FK to `users.id` with cascade delete. Enables one-to-one profile lookup for agents and dashboard.",
            "creator_name": "Display name used in prompts and onboarding facts.",
            "niche": "Primary niche; required for an onboarded creator. The orchestrator treats a missing profile as onboarding incomplete for its brief-request gate.",
            "sub_niches": "JSON list of secondary topics supplied in onboarding.",
            "target_audience": "Required text describing the intended viewer.",
            "experience_level": "Creator experience label such as beginner/intermediate/advanced; defaults to `intermediate` in the schema.",
        },
        "extra": "Onboarding upserts this row in place. There is no separate delete endpoint; it is removed only with the user or demo reset.",
    },
    "creator_preferences": {
        "purpose": "Stores voice and planning preferences: preferred and secondary languages, tone, preferred formats, main platforms, posting frequency, growth goals, topics to avoid, inspiration accounts, and preferred video length.",
        "owner": "One row per user; `user_id` is unique.",
        "notes": {
            "user_id": "Unique FK to `users.id` with cascade delete.",
            "preferred_language": "Included in prompts and memory facts. The Before/After proof endpoint can overwrite it to `Telugu-English` when the submitted feedback contains `telugu`.",
            "secondary_languages": "JSON list; passed to agents with language preferences.",
            "main_platforms": "JSON list of selected platforms; also represented as rows in `social_accounts`.",
            "topics_to_avoid": "JSON list included in local fallback memory facts and prompts.",
            "inspiration_accounts": "JSON list collected in onboarding but not directly used by agent prompts in the current code.",
            "posting_frequency": "Shown on the Smart Calendar as the recommended cadence.",
            "extra_directives": "Reserved JSON dictionary; onboarding does not populate it and current routes do not read it.",
        },
        "extra": "Updated by onboarding. Local recall uses language/tone/avoided topics from this row when Hindsight is unavailable.",
    },
    "social_accounts": {
        "purpose": "Stores planned social platform handles for the creator from onboarding. Rows are internal planning records and are not connected OAuth accounts.",
        "owner": "Per user; one or more rows per selected platform in practice, though the table has no unique constraint on `(user_id, platform)`.",
        "notes": {
            "platform": "Platform name such as Instagram, YouTube, or LinkedIn.",
            "handle": "Public handle text. The onboarding service updates the handle when a matching platform row exists.",
            "connection_status": "Defaults to `planned_only`. No route connects an account or stores OAuth tokens.",
            "is_primary": "True for the primary platform. The onboarding service marks the first matching platform as primary; no database constraint enforces a single primary row.",
            "metadata_json": "Reserved JSON dictionary; not populated by current onboarding.",
        },
        "extra": "Onboarding updates matching platforms and inserts new ones, but does not delete rows for platforms removed from `main_platforms`; stale rows can remain.",
    },
    "content_ideas": {
        "purpose": "Stores AI-suggested or seeded content ideas for the pipeline, with relevance, platform, format, memory explanation, and accept/reject/converted status.",
        "owner": "Per user.",
        "notes": {
            "user_id": "FK to `users.id` with cascade delete.",
            "status": "`suggested`, `accepted`, `rejected`, or `converted`. The idea PATCH route accepts all four; `converted` is set when `/content/generate` receives an owned `idea_id`. The Studio UI's Accept & Use does not send `idea_id`, so UI-created content leaves the idea `accepted`.",
            "title": "Idea title. Rejected idea titles are read directly by the orchestrator as anti-repetition context; accepted/rejected decisions are also sent to Hindsight.",
            "source_label": "Origin label; generated ideas use `ai_generated_suggestions` by default. It does not by itself prove whether preview fallback was used; inspect the run trace for that.",
            "memory_used_summary": "Snapshot of the memory summary from the generating run.",
            "is_demo": "Marks seeded demo ideas.",
        },
        "extra": "No delete endpoint exists for ideas. `content_items.idea_id` is set to null if an idea is ever removed by other means (for example, cascade delete of the user).",
    },
    "content_items": {
        "purpose": "Stores each content draft or package item: title, topic, platform, format, language, tone, hook, body, CTA, hashtags, status, contributing agents, memory summary, and generation source. It is the central entity for versions, feedback, schedules, and analytics links.",
        "owner": "Per user.",
        "notes": {
            "idea_id": "Optional FK to `content_ideas.id` (`SET NULL`). Set by `/content/generate` when a caller supplies an idea ID.",
            "agent_run_id": "Optional FK to `agent_runs.id` (`SET NULL`). Links the item to its generating run; direct/manual creation can leave it null.",
            "status": "Comment lists `draft`, `approved`, `archived`, `published_verified`. Public create and AI generation produce `draft`; PATCH accepts only `draft`, `approved`, and `archived`. No route sets `published_verified`.",
            "content_type": "Stored format label such as `reel_script`; script generation lowercases and underscores the requested format, adaptation packages use the package format.",
            "hashtags": "JSON list. Section regeneration parses model text into a list by comma/whitespace.",
            "generation_source": "Origin label. Route defaults/comments are legacy: DB default is `groq_llm`, but `/content/generate` explicitly writes `gemini_llm` or `offline_structural_preview`; manual POST writes `manual`; demo seeding uses seeded labels. The API exposes this value so the UI can show an Offline preview badge.",
            "contributing_agents": "JSON list of agent names from the run, or `[\"manual\"]` for manual creation.",
            "memory_used_summary": "Memory explanation copied from the generating run.",
            "is_demo": "Marks seeded demo content.",
        },
        "extra": "Delete cascades `content_versions` and `content_feedback`; `content_schedules.content_item_id` and `analytics_records.content_item_id` become null.",
    },
    "content_versions": {
        "purpose": "Immutable snapshots of a content item's title, hook, body, CTA, change summary, and author. Every AI creation, manual save, status change, or section regeneration appends a new version.",
        "owner": "Per user and per content item.",
        "notes": {
            "content_item_id": "FK to `content_items.id` with cascade delete.",
            "version_number": "Computed in application code as the highest existing version for the item plus one. There is no unique constraint on `(content_item_id, version_number)`.",
            "change_summary": "Human or agent description (for example `Saved edit` or `Initial manual draft`, regeneration summary, or the PATCH request value).",
            "created_by_agent": "Author label: `user`, `ScriptWriterAgent`, `PlatformAdaptationAgent`, or `user` for manual creation and PATCH.",
            "body": "Snapshot of the item body at this version. Hashtags are not part of the version snapshot columns.",
        },
        "extra": "Versions are presented newest first in Library detail and can be returned by `GET /content/{id}`.",
    },
    "content_feedback": {
        "purpose": "Stores creator judgement on content: rating, verdict, what worked, what to improve, directive, derived lesson, and whether the lesson was retained in Hindsight.",
        "owner": "Per user; optionally linked to a content item.",
        "notes": {
            "content_item_id": "Nullable FK to `content_items.id` with cascade delete. The content feedback route always supplies an item; the Before/After proof creates a feedback row with no item link.",
            "rating": "Integer validated by the API as 1–5. No database check constraint.",
            "verdict": "`accepted`, `edited`, or `rejected` by API validation.",
            "learned_lesson": "Derived text sent to Hindsight and used by local fallback recall.",
            "retained_in_memory": "True only when the Hindsight retain result reported sync. Local fallback recall does not require this flag.",
            "memory_status_note": "Bank ID on sync or the Hindsight error text on failure, as returned to the creator.",
        },
        "extra": "The local fallback uses the latest four feedback rows for the user, ordered by creation time. Feedback cascades when its linked content item is deleted; feedback without an item remains until user deletion.",
    },
    "content_schedules": {
        "purpose": "Internal editorial calendar entries. Tracks planned or internal-scheduled posts, optional link to a content item, and timestamps.",
        "owner": "Per user.",
        "notes": {
            "content_item_id": "Optional FK to `content_items.id` (`SET NULL`). Set when scheduling from the Library; manual calendar entries leave it null.",
            "scheduled_for": "Posting date/time; indexed. The API returns entries ordered by this column. The page hides entries before the current time.",
            "lifecycle_status": "Comment lists `planned`, `scheduled_internal`, `submitted_external`, `published_verified`. Create/update reject the two external statuses with `400`; no route attempts external publishing.",
            "external_post_id": "Reserved for external post IDs; stays empty because publishing is not implemented.",
            "is_demo": "Marks demo-seeded internal entries; entries created through the API are explicitly marked false.",
        },
        "extra": "No scheduled job processes calendar entries. They are purely planning records.",
    },
    "uploaded_videos": {
        "purpose": "Stores metadata for uploaded media sessions and transcript-only sessions: title, original and safe filenames, file path, MIME type, size, duration, processing status, and pipeline notes.",
        "owner": "Per user.",
        "notes": {
            "file_path": "Filesystem path of the stored upload. Empty for transcript-only imports (no media file). It is never returned to clients; export and download use it server-side.",
            "original_filename": "Client filename reduced with `Path(...).name`; `transcript_import.json` for imported transcripts.",
            "safe_filename": "Generated UUID filename with a validated extension, or `transcript_import.json` for imports.",
            "processing_status": "Observed values include `uploaded`, `transcript_ready`, `analyzed`, `unavailable_ffmpeg`, and `failed`. It is a free-form string, not a DB enum.",
            "duration_seconds": "Probed with ffprobe when available, 0.0 if unavailable, or max segment end for transcript import. Used as the upper bound check for clip edits when greater than zero.",
            "pipeline_notes": "Human-readable record of pipeline outcomes and failures shown on the video card.",
        },
        "extra": "Media files live on disk under `UPLOAD_DIR` (or the Compose volume `/app/uploads`). There is no delete endpoint for videos; metadata and files remain until manual cleanup or infrastructure removal.",
    },
    "video_transcripts": {
        "purpose": "Stores one transcript per video session: language, full text, timestamped JSON segments, and transcription source (Groq Whisper or user-provided).",
        "owner": "Per user and per video.",
        "notes": {
            "video_id": "Unique FK to `uploaded_videos.id` with cascade delete. Enforces at most one transcript per session in the schema.",
            "segments_json": "JSON list of `{start, end, text}` objects consumed by clip analysis and excerpt building; start/end are seconds.",
            "full_text": "Joined segment text, or the Whisper text if segments were synthesized into one entry.",
            "transcription_source": "`groq_whisper` for automatic transcription or `user_provided_transcript` for imported transcripts.",
            "language": "ISO-style language code from the request (default `en`).",
        },
        "extra": "Segments are sent to Gemini as untrusted transcript data during clip analysis. Time bounds from this JSON are used to clamp model output.",
    },
    "video_clips": {
        "purpose": "Stores suggested repurposing clips: title, start/end times, transcript excerpt, selection reason, hook, caption, target platform, export status, and exported file path.",
        "owner": "Per user and per video.",
        "notes": {
            "video_id": "FK to `uploaded_videos.id` with cascade delete. Re-analysis deletes old clip rows for the video and inserts new ones.",
            "start_seconds": "Clip start in seconds, rounded to two decimals on edit; clamped to the transcript range on analysis.",
            "end_seconds": "Clip end in seconds; edit requires `end > start` and rejects values above `duration_seconds + 0.5` when duration is known.",
            "transcript_excerpt": "Server-built from overlapping transcript segments, not taken from the model's excerpt.",
            "export_status": "Observed values: `suggested`, `ready_for_download`, `ffmpeg_unavailable`, `failed`. Bounds edits reset it to `suggested` and clear the path.",
            "clip_file_path": "Path of the exported MP4 on disk under `CLIP_EXPORT_DIR`; empty until a successful export.",
            "platform": "Target platform label such as `Instagram Reels`.",
        },
        "extra": "`download_ready` is derived at serialization time: status is `ready_for_download`, a file path exists, and the file exists on disk. There is no API to return the path directly.",
    },
    "agent_runs": {
        "purpose": "One row per orchestrator execution, including manual Control Center runs and runs launched by content, idea, video, and analytics routes. Stores workflow, request, status, selected agents, summaries, memory operations, duration, error message, final outputs, and completion time.",
        "owner": "Per user.",
        "notes": {
            "workflow_type": "Workflow key such as `idea_discovery`, `script_generation`, `cross_platform_campaign`, `full_autonomous_pipeline`, `video_repurposing`, or `performance_learning`.",
            "status": "`pending`, `running`, `completed`, `failed`, or `needs_review`.",
            "selected_agents": "JSON list of agent names chosen from `WORKFLOW_PIPELINES`.",
            "memory_operations": "JSON list of recall/reflect/retain entries with bank ID, sync status, counts, and summaries.",
            "final_output_json": "JSON object keyed by agent name containing each successful agent's structured output. Absent for agents that did not run or failed.",
            "error_message": "Failure text or missing-information gate message; empty on success.",
        },
        "extra": "`error_status_code` is not a column; it is derived during serialization and used by routes to choose an HTTP error response. Failed runs are kept in history. Token/run usage is recorded in `usage_records`.",
    },
    "agent_messages": {
        "purpose": "Ordered per-agent trace for each run: step order, agent, task ID, status, input/output summaries, structured output, evidence/memory references, validation warnings, recommended next action, model used, tokens, duration, and error.",
        "owner": "Per user and per agent run.",
        "notes": {
            "agent_run_id": "FK to `agent_runs.id` with cascade delete. One message per executed step.",
            "step_order": "1-based position in the workflow. Messages are committed as each agent finishes.",
            "structured_output": "JSON output validated by the agent's Pydantic schema.",
            "model_used": "Actual model identifier, or `offline_structural_preview` when the agent used fallback.",
            "validation_warnings": "JSON list of warnings, including preview-fallback or schema-repair notices.",
            "tokens_used": "Token count reported for this step; zero for preview fallback.",
            "evidence_refs": "JSON list of memory/evidence references returned by the agent.",
        },
        "extra": "Used by Agent Control Center and embedded in route responses that return `agent_run` (content generation, idea generation, video analysis, performance learning).",
    },
    "analytics_records": {
        "purpose": "Manually logged or demo-seeded performance metrics per platform and format: views, likes, comments, shares, saves, watch time, CTR, recorded date, sample flag, and notes.",
        "owner": "Per user; optionally linked to a content item.",
        "notes": {
            "content_item_id": "Optional FK to `content_items.id` (`SET NULL`). The UI logging form does not set it; API callers may.",
            "is_sample_demo": "Database default is `True`, so sample seeding and some tests rely on it; `POST /analytics/records` explicitly writes `False`. Always read this flag when presenting totals.",
            "recorded_date": "Time of the metric entry. Overview uses it for ordering and trend points.",
            "views / likes / saves / shares / comments": "Non-negative integer counts validated by the API. Totals in the overview include both real and sample records.",
        },
        "extra": "No external analytics sync exists. There is no update or delete endpoint for individual records.",
    },
    "usage_records": {
        "purpose": "Append-only usage ledger for run counts, token counts, and uploaded video processing events.",
        "owner": "Per user; plan ID is optional and nulled if a plan is deleted.",
        "notes": {
            "action_type": "Recorded values include `agent_run` (units 1 per executed or failed run loop), `llm_tokens` (total tokens from agent handoffs when above zero), and `video_process` (units 1 per upload). Comments also mention legacy Groq/Hindsight types; dashboard sums `llm_tokens` and `groq_tokens` units.",
            "units": "Run count, token count, or video count depending on `action_type`.",
            "plan_id": "Snapshot link to the user's current plan (`SET NULL`).",
            "metadata_json": "Context such as the workflow type.",
            "model_name": "Model name column with empty default; not populated by the observed inserts.",
        },
        "extra": "Token usage from direct section regeneration is not recorded here. Usage counts are never aggregated by calendar month in the current code, despite the `monthly_*` naming on plans and dashboard fields.",
    },
    "generated_audio": {
        "purpose": "Stores Edge TTS narration records created from Studio scripts or free text: title, source text, voice, language, rate, pitch, output file path, size, duration, status, and error message.",
        "owner": "Per user; optionally linked to a `content_items` row.",
        "notes": {
            "content_item_id": "Optional FK to `content_items.id` (`SET NULL`). Set when narration is generated from a saved content item; direct text narration leaves it null.",
            "source_text": "Full narration script sent to Edge TTS; capped by `EDGE_TTS_MAX_CHARS` (15,000).",
            "voice": "Selected Edge TTS short name (for example `en-US-AriaNeural`).",
            "language": "Human-readable language label derived from cached Edge TTS voice metadata (for example `English (United States)`), or a locale fragment such as `en-US` when voice metadata is unavailable; not strictly a locale code.",
            "rate / pitch": "Speech rate (`+0%` style, -50% to +100%) and pitch (`+0Hz` style, -50Hz to +50Hz). The UI currently exposes rate only and sends `+0Hz` pitch.",
            "file_path": "Server-side MP3 path under `AUDIO_EXPORT_DIR` (`processed_clips/audio` by default). Never returned directly; file streaming uses `/audio/{id}/file`.",
            "status": "`ready` after successful synthesis; the model comment also allows `failed`, but failures generally raise before a row is created or updated.",
            "duration_seconds": "Probed with ffprobe when available; otherwise the Edge TTS word/sentence boundary estimate or 0.0.",
        },
        "extra": "Deleting audio via `DELETE /audio/{id}` removes the MP3 from disk and sets any linked `video_projects.audio_id` to null. Regenerating replaces the file and deletes the old MP3. A project deletion never deletes audio; an audio deletion does not delete the project.",
    },
    "video_projects": {
        "purpose": "Stores AI Video Producer projects: selected content/audio links, script text, aspect ratio, transition style, selected Coverr clip metadata, render progress, attribution summary, and final assembled MP4 metadata.",
        "owner": "Per user; optionally linked to a content item and narration audio row.",
        "notes": {
            "content_item_id": "Optional FK to `content_items.id` (`SET NULL`); source script for the video.",
            "audio_id": "Optional FK to `generated_audio.id` (`SET NULL`). Required for rendering; the route checks the attached audio is ready and its file exists.",
            "selected_clips_json": "JSON list of stock clip objects supplied by the client and validated against the active provider's HTTPS host allowlist (Coverr initial hosts: `coverr.co`, `cdn.coverr.co`, `storage.coverr.co`; only provider `coverr` is enabled). Each entry includes provider, external ID, title, thumbnail/preview/download URLs, duration, width/height, aspect ratio, available_resolutions[], author, source URL, attribution text, and optional scene_label. Up to 15 clips.",
            "status": "`draft`, `queued`, `downloading_clips`, `rendering`, `completed`, or `failed`. Project edits, render, and delete are blocked with `409` while a render is active.",
            "progress_percent / progress_message": "Updated by the background assembly task as it downloads clips (15–50%), renders (60%), and completes (100%).",
            "output_file_path": "Server-side final MP4 path under `VIDEO_EXPORT_DIR` (`processed_clips/assembled`). Empty until completion; never returned in JSON. Output files are named `project_{uuid4hex}.mp4`; `output_safe_filename` stores that name.",
            "attribution_summary": "Deduplicated credits built from selected clips as `attribution_text (source_url)` entries joined by ` | `. Coverr search clips carry `Videos by Coverr` and a Coverr source/attribution URL.",
            "aspect_ratio / transition_style": "Output dimensions from `9:16`, `16:9`, `1:1`; transitions `crossfade` or `none`.",
        },
        "extra": "Rendering runs as an in-process asyncio background task using a separate DB session factory; progress is stored in the row and polled by the frontend every 1.2 s. A successful render records a `usage_records` row (`video_assembly`, units 1, metadata project_id, clips_count, duration_seconds) and deletes any previous output file if the path changed. `output_ready` is derived at serialization time from completed status and file existence. Stock clips are downloaded to a temporary directory and removed after assembly; only the final MP4 is kept. If the backend restarts during a render, the task is lost and the row may remain in an active status.",
    },
    "memory_events": {
        "purpose": "Local audit trail of persistent-memory operations shown on the Memory page: bank ID, operation, status, sync flag, memory kind, external ID, query/context, summary, and metadata.",
        "owner": "Per user. Rows also cascade-delete with the user (except any old demo user rows removed by reset).",
        "notes": {
            "bank_id": "Hindsight bank identifier used for the operation, indexed for lookup.",
            "operation": "Observed values include `retain`, `recall`, `reflect`, `curate`, and `delete`.",
            "status": "Free-form success/unavailable/failure label. Both operation and status are strings, not database enums.",
            "hindsight_synced": "True only if the remote Hindsight operation actually succeeded.",
            "memory_kind": "Examples: `stored_fact`, `feedback_lesson`, AI inference/observation for reflected memories.",
            "external_memory_id": "Optional remote memory identifier returned by Hindsight.",
            "summary": "Short text displayed in the Memory page audit trail; no secrets should be placed here by design.",
        },
        "extra": "The audit table is not a mirror of Hindsight state. Some operations (for example reflecting while Hindsight is unconfigured) do not write an event, and remote memory invalidation does not add an event through the curate route.",
    },
    "event_projects": {
        "purpose": "Stores one Event Reel project: event brief, target duration, aspect ratio, style, audio/narration settings, brand color, storyboard EDL JSON, pipeline status/progress, and output/agent-run fields.",
        "owner": "Per user (`user_id` FK cascade); child rows are `project_media_assets`, `project_detected_scenes`, and `event_jobs`.",
        "notes": {
            "event_name": "Required display name (2-255 characters); also used for sanitized output filenames.",
            "target_duration_seconds": "10-300 seconds, default 60; passed to the Event Director prompt and timeline budget.",
            "aspect_ratio": "`9:16`, `16:9`, or `1:1`; mapped to FFmpeg dimensions via `ASPECT_DIMENSIONS`.",
            "audio_mode": "`narration_only`, `music_only`, `narration_and_music`, or `silent`; controls TTS, music mixing, clip audio, and audio stream presence.",
            "narration_source": "`auto`, `uploaded_voiceover`, `edge_tts`, or `none`; `auto` becomes `uploaded_voiceover` when a voiceover asset is uploaded.",
            "voiceover_asset_id / music_asset_id / logo_asset_id": "Logical links (plain integers, no FK) to `project_media_assets.id`; updated through project PATCH and asset upload/delete routes.",
            "tts_audio_id": "Optional FK to `generated_audio.id` (`SET NULL`) set after render creates a TTS row.",
            "storyboard_edl_json": "JSON storyboard: title/outro card text, narration script, and ordered `timeline_clips` slots with asset IDs, trims, transitions, framing, captions, and clip-audio flags.",
            "status": "One of `draft`, `queued`, `extracting_scenes`, `analyzing_footage`, `planning_storyboard`, `storyboard_ready`, `preparing_audio`, `rendering`, `finalizing`, `completed`, `failed`.",
            "progress_percent / progress_stage / progress_message": "UI polling state maintained by pipeline workers; active statuses prevent edits with `409`.",
            "output_file_path / output_safe_filename": "Rendered MP4 under `EVENT_VIDEO_EXPORT_DIR` (`processed_clips/event_reels`) and sanitized filename.",
            "subtitle_file_path": "SRT sidecar path; `subtitle_ready` in responses is derived from file existence.",
            "output_metadata_json": "Probe/assembly summary: dimensions, fps, codecs, audio mode/source, music track, captions flag, cue count, clips rendered.",
            "agent_run_id": "Optional FK to `agent_runs.id` (`SET NULL`) for the latest Event Director run.",
            "created_at / updated_at": "UTC timestamps; updated_at changes on edits and progress updates.",
        },
        "extra": "Added by migration `c8f1d2e3a4b5`. Deleting a project cascades assets, scenes, and jobs, and the delete route removes stored media, keyframes, output, and SRT files. Interrupted active projects/jobs are recovered on startup.",
    },
    "project_media_assets": {
        "purpose": "Stores uploaded Event Reel media by kind (`video`, `voiceover`, `music`, `logo`): names, hashes, MIME/size, probed metadata, thumbnail path, validation/analysis state, transcript, and analysis JSON.",
        "owner": "Per user and per `event_projects` row (both cascade).",
        "notes": {
            "asset_kind": "`video`, `voiceover`, `music`, or `logo`; upload policy and limits depend on this value.",
            "original_filename / safe_filename": "Original client name retained for display and a sanitized stored name; files live under `EVENT_MEDIA_DIR/project_{project_id}`.",
            "file_path / thumbnail_path": "Server-side paths; videos get a generated JPEG thumbnail; logos use the uploaded file as thumbnail.",
            "file_hash": "SHA-256 content hash computed while streaming the upload.",
            "duration_seconds / width / height / fps": "Probed with ffprobe when available; used for validation and storyboard clip clamping.",
            "has_video_stream / has_audio_stream": "Stream flags from probing; validate upload type and drive transcript extraction.",
            "analysis_status": "`pending`, `extracting`, `transcribing`, `analyzing`, `analyzed`, or `failed` for videos; non-video assets are marked `ready`.",
            "validation_status": "`valid`, `corrupted`, or `unsupported`; invalid uploads are rejected before row creation.",
            "transcript_text / transcript_segments_json": "Groq Whisper transcript and timestamped segments for event videos (empty when transcription is unavailable or silent).",
            "analysis_json": "Structured scene analysis and overall summary from `SceneUnderstandingAgent`, cached by content hash/keyframe hash.",
            "sort_order": "Upload order within the project.",
            "created_at / updated_at": "UTC timestamps.",
        },
        "extra": "Child scenes cascade on delete; the asset-delete route also cleans the asset file, thumbnail, and keyframe files. Voiceover/music/logo assets are single-file uploads; videos allow up to 12 per project.",
    },
    "project_detected_scenes": {
        "purpose": "Stores detected candidate scenes per uploaded event video: start/end times, activity type, visual description, transcript excerpt, relevance score, speech flag, crop recommendation, keyframe paths, and suggested caption.",
        "owner": "Per user, project, and media asset (all cascade).",
        "notes": {
            "scene_index": "Order of the scene within its source asset.",
            "start_seconds / end_seconds": "Scene boundaries from FFmpeg scene/black detection and candidate interval building, clamped within the asset duration.",
            "activity_type": "Label such as general event activity or presentation/demo/coding categories used for narrative roles.",
            "visual_description / transcript_excerpt": "Text from multimodal frame analysis and Whisper transcript excerpt.",
            "relevance_score": "Score used in storyboard selection (UI displays it on a 1-10 style scale).",
            "has_audible_speech": "Whether speech was detected in the scene.",
            "recommended_crop_mode": "`crop` or `fit_blur`; screen/demo content often recommends fit_blur.",
            "keyframe_paths": "JSON list of extracted JPEG keyframe paths under `KEYFRAME_DIR`; removed with asset/project cleanup.",
            "suggested_caption": "AI-proposed caption for the scene.",
        },
        "extra": "Rows are rebuilt on re-analysis and used by `EventDirectorAgent` to plan the storyboard timeline. Scene IDs can be referenced from storyboard slots.",
    },
    "event_jobs": {
        "purpose": "Persistent background job record for Event Reel work (`analyze`, `storyboard`, `render`, or `full_pipeline`) with status, progress, stage, attempts, payload, and timestamps.",
        "owner": "Per user and per event project (both cascade).",
        "notes": {
            "job_type": "`analyze`, `storyboard`, `render`, or `full_pipeline` (payload/stage drive the worker).",
            "status": "`queued`, `running`, `completed`, `failed`, or `interrupted`; startup recovery resets interrupted active jobs/projects.",
            "progress_percent / stage / message": "Current progress state mirrored to project fields and returned in `latest_job` and job listings.",
            "attempts / max_attempts": "Retry counters; default max_attempts is 2. Non-retryable validation errors stop immediately.",
            "payload_json": "Job options such as `force_reanalyze`, `allow_preview_fallback`, and `auto_generate_pipeline`.",
            "error_message": "Last failure text shown in the UI and used by the Retry button.",
            "started_at / completed_at": "Job timing timestamps.",
        },
        "extra": "Added by migration `c8f1d2e3a4b5`. Jobs run in the backend process through `job_runner` with per-project locks, analysis/render semaphores, max attempts, and restart recovery; no external queue is configured by default (`REDIS_URL` is present but unused).",
    },
}

KEY_ORDER = [n for _, names in GROUP_ORDER for n in names]
assert set(KEY_ORDER) == set(tables), (set(tables) - set(KEY_ORDER), set(KEY_ORDER) - set(tables))


def fmt_default(col):
    d = col.get("default")
    if d is None:
        return "—"
    s = str(d)
    if s.startswith("<function"):
        name = s.split()[1]
        if name == "list":
            return "`[]`"
        if name == "dict":
            return "`{}`"
        return f"`{name}()`"
    if s == "":
        return "empty string"
    return f"`{s}`"


def fmt_type(t):
    return f"`{t}`"


def key_cell(col, notes):
    parts = []
    if col["primary_key"]:
        parts.append("PK")
    if col["foreign_keys"]:
        for fk in col["foreign_keys"]:
            parts.append(f"FK → `{fk['target']}` ({fk['ondelete']})")
    if col.get("unique"):
        parts.append("UNIQUE")
    if col["name"] in notes:
        parts.append("noted below")
    return "; ".join(parts) if parts else "—"


lines = []
a = lines.append
a("# 8. Database Documentation\n")
a("This chapter documents the relational schema created by the SQLAlchemy models and Alembic migrations. The column lists are generated directly from the live SQLAlchemy metadata in `facts.json`; the purpose text and key-column notes come from a manual review of the models, routes, and services. No application table is omitted.\n")
a("**Summary.** 25 mapped application tables plus Alembic's `alembic_version` table (26 tables in the inspected SQLite file). SQLite enables `PRAGMA foreign_keys=ON` on every connection, so the declared cascade and nulling rules apply in both SQLite and PostgreSQL. CreatorOS uses application-level ownership checks (`user_id` filters), not database row-level security.\n")
a("![Core workspace ER diagram](diagrams/d08_er_core.png)\n")
a("*Figure 8-1. Core identity, workspace, content, and planning entities. Diagram source: Appendix A, D08.*\n")
a("![Operations ER diagram](diagrams/d09_er_ops.png)\n")
a("*Figure 8-2. Agent, analytics, usage, video, and memory-audit entities. Diagram source: Appendix A, D09.*\n")

a("## 8.1 Table inventory by domain\n")
a("| Domain | Table | Purpose | Owner / scope |\n|---|---|---|---|")
for group, names in GROUP_ORDER:
    for n in names:
        m = META[n]
        brief = m["purpose"].split(".")[0].strip() + "."
        a(f"| {group} | `{n}` | {brief} | {m['owner']} |")
a("")

a("## 8.2 Ownership, keys, and referential rules\n")
a("| Rule | Tables | Behavior |\n|---|---|---|")
a("| User ownership | Every table except `users`, `subscription_plans`, and `revoked_tokens` has `user_id` | Routes filter by authenticated user; most ownership misses return `404`. Demo reset deletes the user and cascades these rows. |")
a("| One-to-one user rows | `creator_profiles`, `creator_preferences` | `user_id` is unique; onboarding upserts one row each. |")
a("| Child cascade | `content_versions`, `content_feedback` (when linked), `video_transcripts`, `video_clips`, `agent_messages` | Deleted automatically when the parent content item, video, or agent run is deleted. |")
a("| Parent keep, link null | `users.plan_id`, `usage_records.plan_id`, `content_items.idea_id`, `content_items.agent_run_id`, `content_schedules.content_item_id`, `analytics_records.content_item_id` | Link is optional or set to `NULL` when the parent is deleted. Schedule and metric rows survive content deletion without a link. |")
a("| Unlinked auth table | `revoked_tokens` | No FK to `users`; rows persist across demo user deletion until pruned. |")
a("| Uniqueness enforced | `users.email`, `subscription_plans.slug`, `revoked_tokens.jti`, `creator_profiles.user_id`, `creator_preferences.user_id`, `video_transcripts.video_id` | Other duplicates (for example same title, same platform, same version number per item) are not prevented by the schema. |")
a("| Application checks | Status/verdict/rating values and non-negative metrics | Validated in Pydantic/route code, not by database CHECK constraints or enums. Direct SQL can store other values. |")
a("")

a("## 8.3 Detailed table reference\n")
sec = 0
for group, names in GROUP_ORDER:
    a(f"### {group}\n")
    for n in names:
        t = tables[n]
        m = META[n]
        sec += 1
        a(f"#### 8.3.{sec} `{n}`\n")
        a(f"**Purpose.** {m['purpose']}\n")
        a(f"**Owner and scope.** {m['owner']}\n")
        a("| Column | Type | Null | Default | Key / relationship |\n|---|---|---|---|---|")
        for c in t["columns"]:
            nullable = "YES" if c["nullable"] else "NO"
            a(f"| `{c['name']}` | {fmt_type(c['type'])} | {nullable} | {fmt_default(c)} | {key_cell(c, m['notes'])} |")
        a("")
        if m["notes"]:
            a("**Key column notes.**\n")
            for k, v in m["notes"].items():
                if k in {c["name"] for c in t["columns"]}:
                    a(f"- `{k}` — {v}")
            a("")
        idxs = t.get("indexes", [])
        if idxs:
            idx_text = "; ".join(f"`{i['name']}` on ({', '.join(i['columns'])})" + (" UNIQUE" if i.get("unique") else "") for i in idxs)
            a(f"**Indexes.** {idx_text}.\n")
        else:
            a("**Indexes.** None declared.\n")
        a(f"**Notes.** {m['extra']}\n")

a("## 8.4 Migration history and schema creation\n")
a("| Revision | Description | Relationship |\n|---|---|---|")
a("| `4fa6bb0bdfd2` | Initial schema (`backend/alembic/versions/4fa6bb0bdfd2_initial_schema.py`) | Base revision |")
a("| `9c1f2a7b3d4e` | Add `revoked_tokens` with unique `jti` index (`backend/alembic/versions/9c1f2a7b3d4e_add_revoked_tokens.py`) | Revises initial schema |")
a("| `b4d2e8a1c7f0` | Add `generated_audio` and `video_projects` (`backend/alembic/versions/b4d2e8a1c7f0_add_audio_and_video_projects.py`) | Revises `9c1f2a7b3d4e`; uses batch mode for SQLite alterations |")
a("| `c8f1d2e3a4b5` | Add Event Reel tables `event_projects`, `project_media_assets`, `project_detected_scenes`, `event_jobs` (`backend/alembic/versions/c8f1d2e3a4b5_add_event_reel_models.py`) | Revises `b4d2e8a1c7f0`; downgrade drops the four tables |")
a("")
a("- The applied SQLite file contains `alembic_version` plus the 25 application tables. Always inspect the current Alembic revision before a manual migration; this document did not run a migration.")
a("- FastAPI startup calls `Base.metadata.create_all(bind=engine)`, which creates missing tables for the current models. It does not alter existing tables to add new columns. The project README gives `alembic upgrade head` as the migration command.")
a("- On PostgreSQL in Docker Compose, the backend image command runs `alembic upgrade head` before Uvicorn starts, so migrations are applied inside the backend container; there is no separate migration service. The FastAPI lifespan then calls `create_all()` for any missing tables. Hindsight uses the same PostgreSQL instance with a separate `hindsight` schema, so its internal tables are separate from CreatorOS's 25 application tables (plus `alembic_version`) and are not documented here.")
a("- No database seed script is required for normal registration; subscription plans are seeded on every startup, and demo data is seeded on first demo login.\n")

a("## 8.5 Data conventions and legacy discrepancies\n")
a("- **Time.** Model timestamps default to `datetime.now(timezone.utc)`; the columns are declared timezone-aware. API requests accept ISO date/time strings. The UI uses the browser's local clock for new schedule defaults (for example, Library scheduling adds 24 hours).")
a("- **JSON fields.** Lists and objects are stored in SQLAlchemy `JSON` columns: agent outputs, transcript segments, memory operations, hashtags, platforms, and metadata. They are not queryable relationally without JSON operators.")
a("- **Soft deletes.** There is no soft-delete column on content, ideas, videos, or analytics. Deletes are hard deletes where endpoints exist. Account deletion is absent except for demo reset.")
a("- **Legacy naming.** `generation_source` still defaults/comments around `groq_llm` even though current text generation uses Gemini and records `gemini_llm`, `offline_structural_preview`, `manual`, or seeded labels. `usage_records.action_type` comments mention Groq/Hindsight counters, while current inserts use `agent_run`, `llm_tokens`, and `video_process`. `analytics_records.is_sample_demo` defaults to true in the model; the real-metric route explicitly overrides it to false.")
a("- **Model count discrepancy.** The README/presentation outline says 18 SQLAlchemy models; live metadata now contains 25 mapped tables because `revoked_tokens` was added by `9c1f2a7b3d4e`, `generated_audio`/`video_projects` by `b4d2e8a1c7f0`, and the four Event Reel tables by `c8f1d2e3a4b5`. This document uses the code-verified count of 25 application tables (26 SQLite tables with `alembic_version`).")
a("- **Missing indexes for common filters.** Several frequent filters (for example `content_items.platform`, `content_ideas.status`, `agent_runs.created_at`, `analytics_records.recorded_date`) rely on primary/user indexes rather than dedicated composite indexes. This is acceptable at demo scale but should be reviewed for production volumes.\n")

out = BASE / "src" / "07_database.md"
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"Wrote {out} with {sec} tables, {len(lines)} lines")
