from pathlib import Path
p = Path('documentation/_build/src/02_repo_map.md')
s = p.read_text(encoding='utf-8')
repls = [
    ('SQLAlchemy ORM models (21 tables, incl. media_production.py)', 'SQLAlchemy ORM models (25 tables, incl. media_production.py and event_video.py)'),
    ('Pydantic request/response and agent output contracts (incl. media_production.py)', 'Pydantic request/response and agent output contracts (incl. media_production.py and event_video.py)'),
    ('14 route modules (71 endpoints)', '15 route modules (89 endpoints)'),
    ('9 service modules: auth, onboarding, dashboard, demo, plan seeding,\n│   │   │                            video helpers, Edge TTS, Coverr stock video, FFmpeg assembly', '18 service modules: auth, onboarding, dashboard, demo, plan seeding, video helpers, Edge TTS,\n│   │   │                            Coverr stock, assembly, event job runner/pipeline, media ingest,\n│   │   │                            scene extractor, event renderer, audio mix, captions/branding'),
    ('BaseAgent + 8 specialized agents', 'BaseAgent + 10 specialized agents'),
    ('Pytest suite (29 tests across 8 phase files)', 'Pytest suite (40 tests across 12 phase files)'),
    ('Migration environment and three revisions', 'Migration environment and four revisions'),
    ('│   ├── uploads/                     Uploaded source files (runtime, gitignored)\n│   ├── processed_clips/             Exported clips, audio/ narration MP3s, assembled/ final MP4s (runtime)', '│   ├── uploads/                     Uploaded source files; event_projects/project_{id} event media (runtime)\n│   ├── assets/music/                3 bundled CC0 instrumental music stems (also stored in repo)\n│   ├── processed_clips/             Exported clips, audio/, assembled/, event_reels/, keyframes/ (runtime)'),
    ('AudioNarrationPanel, VideoProducerStudio', 'AudioNarrationPanel, VideoProducerStudio, EventReelStudio'),
    ('│   │   └── test/                    Vitest tests', '│   │   └── test/                    Vitest tests (4 files: CreatorOSPages, EventReelStudio, Phase1, VideoProducer)'),
    ('| `backend/app/main.py` | Creates `FastAPI`, configures logging redaction (including `COVERR_API_KEY`), lifespan startup, CORS, generic 500 handler, registers 14 routers under `/api/v1` | On startup: creates upload, clip, audio, and assembled-video folders, calls `Base.metadata.create_all`, seeds subscription plans. On request: routes to routers; unhandled exceptions become a generic 500 JSON | Settings, database, all routers, `plan_seed`, `logging_utils` | All API features; app startup; error safety |', '| `backend/app/main.py` | Creates `FastAPI`, configures logging redaction (including `COVERR_API_KEY`), lifespan startup, CORS, generic 500 handler, registers 15 routers under `/api/v1` | On startup: creates upload, clip, audio, assembled, event media, keyframe, event reel, music, and font folders, calls `Base.metadata.create_all`, seeds subscription plans, and runs `job_runner.recover_interrupted_jobs()`. On request: routes to routers; unhandled exceptions become a generic 500 JSON | Settings, database, all routers, `plan_seed`, `job_runner`, `logging_utils` | All API features; app startup; job recovery; error safety |'),
    ('includes upload/video/audio export paths, Edge TTS settings, Coverr key/base URL/timeout/cache, stock clip cap, and rate-limit buckets', 'includes upload/video/audio export paths, Event Reel media/keyframe/reel/music dirs, event limits (12 videos, 250 MB video, 50 MB audio, 10 MB logo, 12 keyframes, scene min 2s, analysis/render concurrency 2, FFmpeg render timeout 600s, media retention 168h), Edge TTS settings, Coverr settings, and rate-limit buckets'),
    ('16 limited routes: auth/demo, content/agents/memory/video/AI actions, audio generate/regenerate (`media_tts`, 60/min), stock search/extract (`media_stock`, 60/min), and video render (`media_render`, 30/min via AI limit)', '17 limited routes: auth/demo, content/agents/memory/video/AI actions, audio generate/regenerate (`media_tts`, 60/min), stock search/extract (`media_stock`, 60/min), video render (`media_render`, 30/min via AI limit), and Event Reel asset upload (`media_event`, 60/min via AI limit)'),
    ('| `api/routes/video_studio.py` | `/video-studio` | 8 | Capabilities, projects list/create/get/patch/delete, background render, final file preview/download | `video_projects`, `generated_audio`, `content_items`, `usage_records`; stock validation, FFmpeg assembly, in-process background task |', '| `api/routes/video_studio.py` | `/video-studio` | 8 | Capabilities, projects list/create/get/patch/delete, background render, final file preview/download | `video_projects`, `generated_audio`, `content_items`, `usage_records`; stock validation, FFmpeg assembly, in-process background task |\n| `api/routes/event_projects.py` | `/event-projects` | 18 | Event Reel project CRUD, multi-asset upload/thumbnail/file/delete, analyze, storyboard generate/edit, render, final MP4/SRT download, job list | `event_projects`, `project_media_assets`, `project_detected_scenes`, `event_jobs`, `usage_records`, `generated_audio`; `job_runner`, event pipeline, media ingest, scene extractor, audio mix, captions, FFmpeg |'),
    ('| ORM models | `models/user.py`, `creator.py`, `content.py`, `agent_memory.py`, `video.py`, `analytics.py`, `media_production.py`, `models/__init__.py` | Define 21 tables and relationships, including `generated_audio` and `video_projects`. `__init__.py` imports all models so metadata and Alembic see them. |', '| ORM models | `models/user.py`, `creator.py`, `content.py`, `agent_memory.py`, `video.py`, `analytics.py`, `media_production.py`, `event_video.py`, `models/__init__.py` | Define 25 tables and relationships, including `generated_audio`, `video_projects`, and the four Event Reel tables. `__init__.py` imports all models so metadata and Alembic see them. |'),
    ('`schemas/auth.py`, `onboarding.py`, `dashboard.py`, `memory.py`, `agent.py`, `content.py`, `video.py`, `calendar_analytics.py`, `media_production.py`', '`schemas/auth.py`, `onboarding.py`, `dashboard.py`, `memory.py`, `agent.py`, `content.py`, `video.py`, `calendar_analytics.py`, `media_production.py`, `event_video.py`'),
    ('| Tests | `app/tests/conftest.py` and eight phase test files (`test_phase1_auth_onboarding.py` through `test_phase8_video_assembly.py`) | Isolated SQLite per test, dependency override, mocked SDKs/services, covering auth/onboarding/memory/agents/content/video/calendar/analytics/demo plus audio TTS, Coverr stock search, and video assembly. |', '| Tests | `app/tests/conftest.py` and twelve phase test files (`test_phase1_auth_onboarding.py` through `test_phase9e_scenarios_and_security.py`) | Isolated SQLite per test, dependency override, mocked SDKs/services plus Event Reel infrastructure, video understanding, rendering, and scenario/security tests (40 tests by function count; see Chapter 10 for observed final run). |'),
    ('| `src/components/VideoProducerStudio.tsx` | AI Video Producer workspace: workspace load/prefill, script/audio/project controls, scene suggestions, Coverr search with preview modal and paging, selected clip list, project save/render, 1.2 s polling, final MP4 blob preview/download, Video Credits panel. |', '| `src/components/VideoProducerStudio.tsx` | AI Video Producer workspace: workspace load/prefill, script/audio/project controls, scene suggestions, Coverr search with preview modal and paging, selected clip list, project save/render, 1.2 s polling, final MP4 blob preview/download, Video Credits panel. |\n| `src/components/EventReelStudio.tsx` | Event Reel Agent workspace: event brief, multi-video/audio/logo upload with progress, style/audio settings, progress tracker + retry, detected scenes, editable AI storyboard, storyboard/MP4/SRT downloads, 1.2 s polling, thumbnail and final-video Bearer blobs. |'),
]
for a, b in repls:
    if a not in s:
        print('NOT FOUND:', a[:80])
    s = s.replace(a, b)
# Add Event Reel workflow to agent table
s = s.replace(
    '| `PerformanceLearningAgent` | What works, improvements, explanations, experiments, strategy changes, durable lesson, caveat | `performance_learning` only |',
    '| `PerformanceLearningAgent` | What works, improvements, explanations, experiments, strategy changes, durable lesson, caveat | `performance_learning` only |\n| `SceneUnderstandingAgent` | Per-video multimodal scene descriptions, activity type, relevance, crop recommendation, caption suggestions | Event Reel analysis worker (`event_pipeline_service`) and listed in `AGENT_REGISTRY`; not used by the six chat-style orchestrator pipelines |\n| `EventDirectorAgent` | Structured event storyboard/EDL, title/outro text, narration script, timeline clips with roles/transitions/captions | Event Reel storyboard worker |',
)
# Update VideoPage row and API-only list
old_video_row = '| `VideoPage` (`/video`) | Two tabs: **AI Video Producer** (default unless `?tab=repurpose`): script/audio, scene suggestions, Coverr search, clip selection, project save, render polling, final preview/download, Video Credits. **Repurpose Video** tab: upload media, import timestamped transcript, analyze, edit clip bounds, export, download | Producer tab: `GET /video-studio/capabilities`, `GET /content`, `GET /audio`, `GET /audio/voices`, `POST /audio/generate`, `POST /audio/{id}/regenerate`, `GET /audio/{id}/file` (blob), `GET /stock-videos/search`, `POST /stock-videos/extract-scenes`, `GET/POST /video-studio/projects`, `GET/PATCH /video-studio/projects/{id}`, `POST /video-studio/projects/{id}/render`, `GET /video-studio/projects/{id}/file` (blob). Repurpose tab: `GET /video/capabilities`, `GET /video`, `POST /video/upload`, `POST /video/transcript-import`, `POST /video/{id}/analyze`, `PATCH /video/clips/{id}`, `POST /video/clips/{id}/export`, `GET /video/clips/{id}/download` (authorized blob helper) |'
new_video_row = '| `VideoPage` (`/video`) | Three tabs: **AI Video Producer** (default unless `?tab=repurpose` or `?tab=event`), **Event Reel Agent** (multi-video AI event reel), and **Repurpose Video** (upload/transcript clips). | Producer tab: `GET /video-studio/capabilities`, `GET /content`, `GET /audio`, `GET /audio/voices`, `POST /audio/generate`, `POST /audio/{id}/regenerate`, `GET /audio/{id}/file` (blob), `GET /stock-videos/search`, `POST /stock-videos/extract-scenes`, `GET/POST /video-studio/projects`, `GET/PATCH /video-studio/projects/{id}`, `POST /video-studio/projects/{id}/render`, `GET /video-studio/projects/{id}/file` (blob). Event tab (`EventReelStudio`): `GET /event-projects/capabilities`, `GET /event-projects`, `GET /audio/voices`, `POST/PATCH /event-projects[/{id}]`, `POST/DELETE /event-projects/{id}/assets[/{assetId}]`, `GET /event-projects/{id}/assets/{assetId}/thumbnail|file` (blobs), `POST/PATCH /event-projects/{id}/storyboard`, `POST /event-projects/{id}/render`, `GET /event-projects/{id}/file` (blob) and `?download=true`, `GET /event-projects/{id}/subtitles.srt`. Repurpose tab: `GET /video/capabilities`, `GET /video`, `POST /video/upload`, `POST /video/transcript-import`, `POST /video/{id}/analyze`, `PATCH /video/clips/{id}`, `POST /video/clips/{id}/export`, `GET /video/clips/{id}/download` (authorized blob helper) |'
if old_video_row not in s:
    print('VideoPage row not found')
s = s.replace(old_video_row, new_video_row)
s = s.replace(
    '`GET /stock-videos/capabilities`, `DELETE /video-studio/projects/{id}`, and `POST /content`/manual create.',
    '`GET /stock-videos/capabilities`, `DELETE /video-studio/projects/{id}`, `/event-projects/music-tracks`, `/event-projects/{id}/analyze`, `/event-projects/{id}/jobs`, `DELETE /event-projects/{id}`, and `POST /content`/manual create.',
)
s = s.replace(
    'Includes `COVERR_API_KEY`, `AUDIO_EXPORT_DIR`, `VIDEO_EXPORT_DIR`, `FFPROBE_PATH`, `EDGE_TTS_DEFAULT_VOICE`, `EDGE_TTS_MAX_CHARS`, and `MAX_STOCK_CLIP_MB`.',
    'Includes `COVERR_API_KEY`, `AUDIO_EXPORT_DIR`, `VIDEO_EXPORT_DIR`, `FFPROBE_PATH`, `EDGE_TTS_DEFAULT_VOICE`, `EDGE_TTS_MAX_CHARS`, `MAX_STOCK_CLIP_MB`, `MAX_PROJECT_VIDEOS`, `MAX_KEYFRAMES_PER_VIDEO`, `EVENT_ANALYSIS_CONCURRENCY`, `EVENT_MEDIA_DIR`, `KEYFRAME_DIR`, `EVENT_VIDEO_EXPORT_DIR`, and `MUSIC_ASSETS_DIR`.',
)
s = s.replace(
    'backend receives `COVERR_API_KEY`, `EDGE_TTS_DEFAULT_VOICE`, `AUDIO_EXPORT_DIR`, `VIDEO_EXPORT_DIR`.',
    'backend receives `COVERR_API_KEY`, `EDGE_TTS_DEFAULT_VOICE`, `AUDIO_EXPORT_DIR`, `VIDEO_EXPORT_DIR`, `EVENT_MEDIA_DIR`, `KEYFRAME_DIR`, `EVENT_VIDEO_EXPORT_DIR`, `MUSIC_ASSETS_DIR`, `MAX_PROJECT_VIDEOS`, and `EVENT_ANALYSIS_CONCURRENCY`.',
)
s = s.replace('| `backend/Dockerfile` | Python 3.11 slim + FFmpeg + pip requirements + app copy;', '| `backend/Dockerfile` | Python 3.11 slim + FFmpeg + `fonts-dejavu-core` (for Pillow title cards/subtitles) + pip requirements (incl. Pillow) + app copy;')
s = s.replace('live metadata has 21 mapped tables after `revoked_tokens`, `generated_audio`, and `video_projects`;', 'live metadata has 25 mapped tables after `revoked_tokens`, `generated_audio`, `video_projects`, and the Event Reel tables;')
s = s.replace('Historical counts predate the media commit (current tests: backend 29, frontend 3 files/7 tests);', 'Historical counts predate the media and Event Reel work (final tests are reported in the front matter and Chapter 10);')
s = s.replace('| `THIRD_PARTY_NOTICES.md` | Third-party attributions (Edge TTS, Coverr, etc., as listed in the file). |', '| `THIRD_PARTY_NOTICES.md` | Third-party attributions (Edge TTS, Coverr, etc., as listed in the file). |\n| `EVENT_REEL_IMPLEMENTATION_PROGRESS.md` | Author-maintained Event Reel status checklist (Phases A-E) with reported test names and current in-progress frontend/pending end-to-end items; treat as a status note, not code documentation. |')
# append Example E call chain
s = s.rstrip() + '''

**Example E — Event Reel project, background analysis/storyboard, and render**

```text
VideoPage.tsx -> EventReelStudio.tsx
  -> POST /api/v1/event-projects {event_name, ...} -> EventProject(draft)
  -> POST /api/v1/event-projects/{id}/assets (multipart files, asset_kind=video)
     -> ingest_event_media_asset(): stream to uploads/event_projects/project_{id},
        ext/MIME/size checks, ffprobe, thumbnail, SHA-256 -> ProjectMediaAsset rows
  -> POST /api/v1/event-projects/{id}/storyboard (202)
     -> EventJob(storyboard, queued) -> job_runner.enqueue_event_job()
     -> run_event_analysis_worker():
          extract_video_scenes_and_transcript() -> FFmpeg scdet/blackdetect + keyframes
          -> Groq Whisper transcript (best effort)
          -> SceneUnderstandingAgent (Gemini multimodal) -> ProjectDetectedScene rows
     -> EventDirectorAgent -> validated storyboard_edl_json -> status storyboard_ready
  -> PATCH /api/v1/event-projects/{id}/storyboard (manual EDL edits)
  -> POST /api/v1/event-projects/{id}/render {auto_generate_pipeline:false} (202)
     -> EventJob(render) -> run_event_render_worker():
          audio plan by mode (Edge TTS / uploaded voiceover / uploaded or bundled music)
          -> event_renderer_service: FFmpeg multi-source trim/framing/xfade,
             Pillow title/outro cards + logo watermark, ASS burn-in + SRT,
             H.264 + AAC 192k (or -an silent), 600s timeout
          -> probe + atomic output in processed_clips/event_reels
          -> project completed 100%, output/subtitle paths, usage(event_video_render)
  -> UI polls GET /api/v1/event-projects/{id} every 1.2s
  -> GET /event-projects/{id}/file (Bearer blob) + ?download=true; GET /subtitles.srt
```
'''
p.write_text(s, encoding='utf-8')
print('chapter 2 patched')
