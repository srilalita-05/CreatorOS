from pathlib import Path
p = Path('documentation/_build/make_db_chapter.py')
s = p.read_text(encoding='utf-8')
s = s.replace(
    '    ("Agents, analytics, usage, and memory audit", ["agent_runs", "agent_messages", "analytics_records", "usage_records", "memory_events"]),\n]',
    '    ("Agents, analytics, usage, and memory audit", ["agent_runs", "agent_messages", "analytics_records", "usage_records", "memory_events"]),\n    ("Event Reel video pipeline", ["event_projects", "project_media_assets", "project_detected_scenes", "event_jobs"]),\n]',
)
s = s.replace(
    'The live metadata now has 21 mapped tables after `b4d2e8a1c7f0` added `generated_audio` and `video_projects`; older documentation that says 18 models does not count these later tables.',
    'The live metadata now has 25 mapped tables after `b4d2e8a1c7f0` added `generated_audio` and `video_projects` and `c8f1d2e3a4b5` added the four Event Reel tables; older documentation that says 18 models does not count these later tables.',
)
s = s.replace(
    "**Summary.** 21 mapped application tables plus Alembic's `alembic_version` table (22 tables in the inspected SQLite file).",
    "**Summary.** 25 mapped application tables plus Alembic's `alembic_version` table (26 tables in the inspected SQLite file).",
)
s = s.replace(
    'The applied SQLite file contains `alembic_version` plus the 21 application tables.',
    'The applied SQLite file contains `alembic_version` plus the 25 application tables.',
)
s = s.replace("CreatorOS's 21 application tables", "CreatorOS's 25 application tables")
s = s.replace(
    'live metadata now contains 21 mapped tables because `revoked_tokens` was added by `9c1f2a7b3d4e` and `generated_audio`/`video_projects` by `b4d2e8a1c7f0`. This document uses the code-verified count of 21 application tables (22 SQLite tables with `alembic_version`).',
    'live metadata now contains 25 mapped tables because `revoked_tokens` was added by `9c1f2a7b3d4e`, `generated_audio`/`video_projects` by `b4d2e8a1c7f0`, and the four Event Reel tables by `c8f1d2e3a4b5`. This document uses the code-verified count of 25 application tables (26 SQLite tables with `alembic_version`).',
)
old_mig = 'a("| `b4d2e8a1c7f0` | Add `generated_audio` and `video_projects` (`backend/alembic/versions/b4d2e8a1c7f0_add_audio_and_video_projects.py`) | Revises `9c1f2a7b3d4e`; uses batch mode for SQLite alterations |")'
new_mig = old_mig + '\na("| `c8f1d2e3a4b5` | Add Event Reel tables `event_projects`, `project_media_assets`, `project_detected_scenes`, `event_jobs` (`backend/alembic/versions/c8f1d2e3a4b5_add_event_reel_models.py`) | Revises `b4d2e8a1c7f0`; downgrade drops the four tables |")'
s = s.replace(old_mig, new_mig)

entries = '''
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
'''
fi = s.index('def fmt_default')
idx = s.rfind('}', 0, fi)
s = s[:idx] + ',' + entries + s[idx:]
p.write_text(s, encoding='utf-8')
print('db generator patched')
