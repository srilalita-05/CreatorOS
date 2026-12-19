# Appendices

## Appendix A — Mermaid diagram sources

All diagrams in this document are stored as editable Mermaid source files in `documentation/diagrams/` along with rendered PNG files. The sources are reproduced below for traceability and future editing. To re-render one, use `mmdc -i <name>.mmd -o <name>.png -b white -w <width> -H <height> -s 2` with a Chrome/Puppeteer config.

{{MERMAID_SOURCES}}

## Appendix B — Verification checklist and second verification pass

### B.1 Checks run during documentation

| Check | Command | Observed result |
|---|---|---|
| Backend tests (final) | `cd backend && .venv/Scripts/pytest.exe -q` | **29 passed** in 82.39s (final log: `documentation/_build/logs/backend_pytest_final.log`). |
| Frontend tests (final) | `cd frontend && npm test` | **3 files / 7 tests passed** (final log: `documentation/_build/logs/frontend_test_final.log`). |
| Frontend build (final) | `cd frontend && npm run build` | Passed (`tsc && vite build`, built in 824ms) with a >500 kB chunk warning (final log: `documentation/_build/logs/frontend_build_final.log`). |
| OpenAPI/route extraction | `cd backend && .venv/Scripts/python.exe ../documentation/_build/extract_facts.py` | Live route table: **71 routes**, 21 mapped tables, 22 SQLite tables including `alembic_version`. |
| FFmpeg/ffprobe | `command -v ffmpeg` / `ffprobe` | Not available on the documentation host; real trimming, probing, and assembly were not exercised live. |
| Docker Compose | `docker compose ps` / `up` | Docker daemon was unavailable; stack not started or tested. |
| Live external services | — | Gemini, Groq, Hindsight, Edge TTS, and Coverr were not called with real credentials; tests mock them. |

### B.2 Workflow verification pass (first pass + media pass)

For each workflow, the frontend click handler, API request, route, service, database operation, and external response were compared with the written explanation. Corrections applied are listed.

| # | Workflow traced | Verified chain | Corrections made after tracing |
|---|---|---|---|
| 1 | Launch demo → dashboard | `AuthPage` **Launch Live Hackathon Demo Account** → `POST /demo/login` → `demo_service.demo_login_token()` seeds/resets demo user and returns JWT → `AuthContext.setSessionFromToken()` stores token → `DashboardPage` calls `GET /dashboard` with Bearer token → `dashboard_service.get_dashboard_overview()` scoped queries + Hindsight health. | Confirmed Axios default base is relative `/api/v1` (Vite/nginx proxy `/api`); `GET /demo/info` returns only demo email/description (no password); demo reset requires demo user (`403` otherwise) and is rate-limited; logout is not rate-limited. |
| 2 | Studio content generation, section regeneration, feedback | `StudioPage` → `POST /content/generate` → `routes/content.py` → `orchestrator.execute_workflow` (`script_generation` or `cross_platform_campaign`) → agents/messages/usage → `ContentItem`/`ContentVersion` → UI tabs; **Regenerate** → `POST /content/{id}/regenerate-section` → direct Gemini call + version row; feedback → `POST /content/{id}/feedback` → DB + Hindsight retain. | Section regeneration falls back only when the Gemini key is missing; a configured Gemini failure raises even if fallback flag is on. The Studio regenerate instruction sent is exactly `"Make this sharper, more conversational, and aligned with my recalled creator preferences"`. Rate limiter is in-memory 60 s sliding window on selected routes only. |
| 3 | Library scheduling → calendar display | `LibraryPage` schedule → `POST /calendar` → owned content + preferences; `CalendarPage` → `GET /calendar` → frontend filters entries to the selected weekly/monthly horizon by `scheduled_for <= now + 7/30 days`. | Calendar UI does not hide past scheduled entries just because they are before `now`; it only applies the upper horizon bound. External publication-like states remain blocked by backend guard (`403`). |
| 4 | Video clip analysis, export, download | `VideoPage` (Repurpose tab) → `POST /video/{id}/analyze` → orchestrator `video_repurposing` → `VideoIntelligenceAgent` clamps timestamps to transcript bounds/min 0.5 s → new `VideoClip` rows; **Trim Clip** → `POST /video/clips/{id}/export` → FFmpeg; **Download** → `fetchAuthorizedBlobUrl`/`downloadAuthorizedFile` with Bearer token → `GET /video/clips/{id}/download`. | Timestamp clamping is inside `VideoIntelligenceAgent`, not in the analyze route. Capability response fields are `ffmpeg_available`, `groq_whisper_configured`, `whisper_model`, `max_upload_mb`, `transcript_workflow_available`. The page now defaults to the Producer tab unless `?tab=repurpose`, and downloads use the authorized blob helper (not bare links). |
| 5 | Studio narration → Coverr stock search → project → background render → download | Compact/full `AudioNarrationPanel` → `/audio/voices`, `/audio/generate|regenerate`, `/audio/{id}/file` → Edge TTS + `generated_audio`/usage; Studio **Produce Video with Stock Footage** → `/video?contentId=...&tab=producer` → `VideoProducerStudio` loads capabilities/content/audio/projects → **Suggest Scenes from Script** → `/stock-videos/extract-scenes` (Gemini or keyword) → **Search Footage** → `/stock-videos/search` (Coverr, `x-api-key`, cache) → clip selection/local or saved project via POST/PATCH `/video-studio/projects` → **Generate Final Video** → POST render returns `202`, in-process task downloads clips (host/DNS/SSRF/size checks), plans timeline, FFmpeg renders to `processed_clips/assembled`, updates `video_projects` + `video_assembly` usage → UI polls GET project every 1.2 s → preview/download `/video-studio/projects/{id}/file`; Video Credits panel. | The repo changed during the task from a 53-route/19-table snapshot to 71 routes/21 tables, and the stock provider in the current working tree is **Coverr** (commit `1255401` plus uncommitted Coverr changes), not Pexels/Pixabay. Corrected all names, environment variables (`COVERR_API_KEY`), header auth, Coverr request params (`query`, `urls=true`, zero-based `page`, `page_size`, `sort`, `filter`), 1-hour cache, response fields (`available_resolutions`, `attribution_credit`, `attribution_url`), initial host allowlist (`coverr.co`, `cdn.coverr.co`, `storage.coverr.co`) plus redirect Google storage hosts, default attribution (`Videos by Coverr` vs backend fallback `Video by {author} on Coverr`), UI labels/button names, rate buckets (60/media, 30/render), and added Flow M, D13, and database/API entries. Confirmed render task progress, file naming, usage metadata, and that audio deletion is not blocked during a render. |

### B.3 What was not verified live (and how this document handled it)

| Area | Why not verified | Treatment in this document |
|---|---|---|
| Real Gemini, Groq, Hindsight responses | No credentials/live servers used for documentation | Documented from source, tests, and existing audit; tests mock SDKs. |
| Edge TTS live voices/synthesis | Requires outbound internet to Microsoft; not called | Documented from `tts_service.py`, tests (mocked), and error mappings; `edge_tts_available` treated as a static flag. |
| Coverr search/download/telemetry | No `COVERR_API_KEY` live call; tests mock HTTP | Documented from `stock_video_service.py` and routes; noted cache/TTL/header/body behavior and SSRF limits. |
| Real FFmpeg/ffprobe operations | FFmpeg/ffprobe absent on host PATH | Documented from command builders and routes; no claim that live export/assembly/audio probing was executed. |
| Docker Compose stack, nginx CSP in a browser | Docker daemon unavailable | Documented from Compose/nginx/Dockerfiles and marked unverified. |
| Browser UI visual layout, responsive behavior, accessibility | Not manually clicked through; only Vitest/RTL tests and build were run | UI descriptions come from JSX; visual appearance and end-to-end interactions are not claimed as visually verified. |
| Concurrency, load, 100 MB upload stress, multi-render resource use | Not tested here | Noted as limitations/risks; no performance claims made. |
| Alembic migrations against PostgreSQL | Not run; SQLite metadata/table list inspected | Migration history read from files; no claim of live upgrade execution. |

## Appendix C — Discrepancy register (code vs older notes)

| Item | Older statement (README/architecture/old docs) | Current working-tree code | Resolution in this document |
|---|---|---|---|
| Stock video provider | Pexels/Pixabay-era notes and commit `5ecfd74` used Pexels; HEAD `1255401` message says changed Pexels to Coverr, with further Coverr backend/frontend changes in the working tree | Active provider is **Coverr** (`COVERR_API_KEY`, `api.coverr.co`, `x-api-key`, `Videos by Coverr`) | Follows Coverr working-tree code; notes commit/uncommitted state. |
| Model/table count | 18 SQLAlchemy models in README/presentation; earlier docs used 19 mapped tables | **21 mapped tables** (`revoked_tokens`, `generated_audio`, `video_projects` added), 22 SQLite tables with `alembic_version` | Uses 21/22 everywhere. |
| API count | Earlier snapshot 53 endpoints; README may list older counts | **71 endpoints** across 14 route modules | Uses 71; API chapter generated from live OpenAPI. |
| Feature count | Earlier chapters listed 26 features | **29 features** (F27 Edge TTS narration, F28 Coverr search/scene extraction, F29 AI Video Producer/assembly) | Feature chapter includes all 29 and matrix. |
| Memory route count | Earlier repo map said 11 routes under `/memory` | **10 routes** (curate is `PATCH /memory/{memory_id}`) | Corrected in repo map and quick reference. |
| Text generation provider | `GROQ_INTEGRATION.md` and parts of `TEST_REPORT.md` mention Groq for text generation | Agents use **Google Gemini**; Groq is only for optional Whisper transcription and model-status checks | Follows code; described in Chapters 1, 2, 3, and 6. |
| Test counts | Older reports: backend 20, frontend 2 files/4 tests | Current: backend **29 passed** (mocked externals); frontend **3 files/7 tests** plus build | Updated front matter, setup, and appendices with current results. |
| Frontend error boundary | Earlier architecture draft mentioned `ErrorBoundary.tsx` | No `ErrorBoundary.tsx` exists | Removed false references; listed as robustness limitation. |
| Edge TTS availability | `/health` and `/video-studio/capabilities` report `edge_tts_available: true` | Static hard-coded flag; does not test live connectivity | Documented as a flag, not a live check. |
| `EDGE_TTS_DEFAULT_VOICE` | Listed in `.env.example` and passed by Compose | Declared in settings, but current `tts_service`/frontend do not read it; frontend hard-codes `en-US-AriaNeural` | Documented as declared-but-unused. |
| Env example completeness | Earlier docs called several names unused; current code uses them | `.env.example` lists Coverr key and audio/video dirs; settings also defines `COVERR_API_BASE_URL`, `COVERR_TIMEOUT_SECONDS`, `COVERR_CACHE_TTL_SECONDS`, `EDGE_TTS_TIMEOUT_SECONDS`, `RATE_LIMIT_MEDIA_PER_MINUTE` not shown there | Setup chapter lists all settings and defaults; notes missing example names. |
| "Monthly" usage | Dashboard labels monthly counts | Counters are all-time (`AgentRun` count, usage sums) | Described as all-time with plan limits informational. |
| Publishing and billing | Some product notes/roadmap wording implies more | No external publishing or billing/quota enforcement implemented | Clearly marked not implemented in Chapter 1 and Chapter 13. |
| Frontend API coverage list | Older repo map listed API-only operations and omitted new routes | New audio/stock/project endpoints used by components; audio delete, audio get, project delete, stock capabilities are API-only | Updated frontend calls table and API-only list. |

## Appendix D — Feature-to-code traceability

| Feature | Primary UI | Primary API | Core backend | Main tables |
|---|---|---|---|---|
| F01 Creator registration | `AuthPage` | `POST /auth/register` | `auth_service`, `security.py` | `users`, `subscription_plans` |
| F02 Sign-in and session restore | `AuthPage`, `AuthContext` | `POST /auth/login`, `GET /auth/me` | `auth_service`, `security.py` | `users`, `revoked_tokens` |
| F03 Demo account login and seeded workspace | `AuthPage`, `DashboardPage` | `GET /demo/info`, `POST /demo/login` | `demo_service` | Demo rows across tables |
| F04 Logout and token revocation | `AppShell`, `AuthContext` | `POST /auth/logout` | `security.py`, `routes/auth.py` | `revoked_tokens` |
| F05 Creator onboarding and profile editing | `OnboardingPage` | `GET/PUT /onboarding` | `onboarding_service`, Hindsight | `users`, `creator_profiles`, `creator_preferences`, `social_accounts` |
| F06 Dashboard overview | `DashboardPage` | `GET /dashboard` | `dashboard_service`, Hindsight health | Profile, content, runs, usage, schedule, memory events |
| F07 Memory inspection and audit trail | `MemoryPage` | `GET /memory/inspect`, `/memory/status` | `HindsightMemoryService` | `memory_events` |
| F08 Before/After cross-session memory proof | `MemoryPage` | `POST /memory/before-after-demo` | Hindsight + Gemini | `content_feedback`, `memory_events` |
| F09 Manual memory tools | `MemoryPage` | `/memory/retain`, `/recall`, `/reflect`, `PATCH /memory/{id}`, `DELETE /memory/bank` | Hindsight service | `memory_events` |
| F10 Memory-aware idea discovery and decisions | `StudioPage` | `/content/ideas/generate`, `/content/ideas`, `PATCH /content/ideas/{id}` | Orchestrator (`idea_discovery`), Hindsight | `content_ideas`, `agent_runs`, `agent_messages` |
| F11 AI content generation and cross-platform adaptation | `StudioPage` | `POST /content/generate` | Orchestrator (`script_generation`/`cross_platform_campaign`), Gemini | `content_items`, `content_versions`, `agent_runs`, `agent_messages`, `usage_records` |
| F12 Content editing, approval, section regeneration, version history | `StudioPage`, `LibraryPage` | `PATCH /content/{id}`, `POST /content/{id}/regenerate-section`, `GET /content/{id}` | Gemini direct + memory recall | `content_items`, `content_versions` |
| F13 Feedback learning loop | `StudioPage` | `POST /content/{id}/feedback`, `GET /content/learning/history` | Hindsight retain, local feedback | `content_feedback`, `memory_events` |
| F14 Content Library | `LibraryPage` | `GET /content`, `GET /content/{id}`, `PATCH /content/{id}`, `DELETE /content/{id}`, `POST /content` | `routes/content.py`, Hindsight | `content_items`, `content_versions`, `content_feedback`, `content_schedules` |
| F15 Scheduling content from Library | `LibraryPage` | `POST /calendar` | `routes/calendar.py` | `content_schedules`, `content_items`, `creator_preferences` |
| F16 Smart Calendar management | `CalendarPage` | `GET/POST/PATCH/DELETE /calendar` | `routes/calendar.py` | `content_schedules` |
| F17 Agent Control Center and manual orchestration | `AgentsPage` | `/agents/catalog`, `/agents/orchestrate`, `/agents/runs`, `/agents/runs/{id}` | Orchestrator, 8 agents | `agent_runs`, `agent_messages`, `usage_records` |
| F18 Video upload, audio extraction, Whisper transcription | `VideoPage` (Repurpose tab) | `GET /video/capabilities`, `POST /video/upload`, `GET /video` | `video_service`, Groq Whisper, FFmpeg | `uploaded_videos`, `video_transcripts`, `usage_records` |
| F19 Timestamped transcript import | `VideoPage` (Repurpose tab) | `POST /video/transcript-import` | `routes/video.py` | `uploaded_videos`, `video_transcripts` |
| F20 Transcript-grounded clip analysis | `VideoPage` (Repurpose tab) | `POST /video/{id}/analyze`, `GET /video/{id}` | Orchestrator (`video_repurposing`), `VideoIntelligenceAgent` | `video_clips`, `agent_runs`, `agent_messages` |
| F21 Clip boundary editing, FFmpeg export, download | `VideoPage` (Repurpose tab) | `PATCH /video/clips/{id}`, `POST /video/clips/{id}/export`, `GET /video/clips/{id}/download` | `video_service` FFmpeg | `video_clips`, `uploaded_videos` |
| F22 Growth analytics overview and real metric logging | `AnalyticsPage` | `GET /analytics/overview`, `POST /analytics/records` | `routes/analytics.py` | `analytics_records`, `content_schedules`, `content_items` |
| F23 Performance Learning Agent | `AnalyticsPage` | `POST /analytics/learn` | Orchestrator (`performance_learning`) | `analytics_records`, `content_feedback`, `content_items`, `agent_runs` |
| F24 Demo workspace reset | `DashboardPage` | `POST /demo/reset` | `demo_service` | Demo-owned rows recreated; Hindsight clear/retain |
| F25 Offline structural preview mode | Studio/Agents/Memory | Generation endpoints with `allow_preview_fallback` | BaseAgent fallback builders | `agent_messages`, content rows |
| F26 Workspace usage and integration/health diagnostics | `DashboardPage`, `/health` | `GET /health`, `/memory/gemini-status`, `/memory/groq-status`, `/dashboard` | `dashboard_service`, Gemini/Groq clients | `memory_events`, `usage_records`, `uploaded_videos` |
| F27 Edge TTS narration | `AudioNarrationPanel` (Studio compact + Producer full) | `/audio/voices`, `/audio/generate`, `/audio/{id}/regenerate`, `/audio`, `/audio/{id}`, `/audio/{id}/file`, `DELETE /audio/{id}` | `tts_service`, `routes/audio.py`, `probe_duration_seconds` | `generated_audio`, `usage_records`, `content_items` |
| F28 Coverr search + scene extraction | `VideoProducerStudio` | `/stock-videos/capabilities`, `/stock-videos/search`, `/stock-videos/extract-scenes` | `stock_video_service` (Coverr provider, Gemini + keyword fallback, URL/SSRF validation) | None for search; selected clips stored later in `video_projects.selected_clips_json` |
| F29 AI Video Producer + assembly | `VideoProducerStudio`, Studio button, `/video` default tab | `/video-studio/capabilities`, projects CRUD, `/render`, `/file` | `routes/video_studio.py`, `video_assembly_service`, `stock_video_service.download_stock_clip_safely` | `video_projects`, `generated_audio`, `usage_records`, `content_items`, `users` |

## Appendix E — File and function traceability (quick index)

| File / module | Key symbols | Role documented in |
|---|---|---|
| `backend/app/main.py` | `lifespan`, `safe_exception_handler`, router registration | Ch. 3, 6, 11, 12 |
| `backend/app/core/config.py` | `Settings`, `_validate_production_secret`, `max_upload_bytes`, `cors_origins_list` | Ch. 6, 10, 12 |
| `backend/app/core/security.py` | `get_current_user`, `hash_password`, `verify_password`, token create/decode | Ch. 3, 6, 12 |
| `backend/app/core/rate_limit.py` | `SlidingWindowRateLimiter`, `rate_limit_dependency` | Ch. 6, 9, 11, 12 |
| `backend/app/core/logging_utils.py` | `SecretRedactingFilter`, `configure_logging` | Ch. 3, 6, 12 |
| `backend/app/workflows/orchestrator.py` | `execute_workflow`, workflow pipelines, memory recall/retain, usage | Ch. 3, 6, 9, 11 |
| `backend/app/agents/base.py` + 8 agent modules | `BaseAgent`, agent `run`/fallback builders | Ch. 3, 4, 6 |
| `backend/app/services/tts_service.py` | `EdgeTTSService.list_voices`, `_validate_parameters`, `synthesize_to_mp3`, `delete_audio_file` | Ch. 4, 5, 9, 11, 12 |
| `backend/app/services/stock_video_service.py` | `CoverrStockVideoProvider`, `StockVideoService`, `validate_external_video_url`, `verify_public_hostname_dns`, `download_stock_clip_safely`, `extract_scenes_from_script` | Ch. 4, 5, 6, 9, 11, 12 |
| `backend/app/services/video_assembly_service.py` | `compute_timeline_plan`, `build_ffmpeg_assembly_command`, `assemble_narrated_video`, `delete_assembled_video_file` | Ch. 4, 5, 6, 11, 12 |
| `backend/app/api/routes/audio.py` | `list_tts_voices`, `generate_audio`, `regenerate_audio`, `stream_or_download_audio`, `delete_generated_audio` | Ch. 4, 9 |
| `backend/app/api/routes/stock_video.py` | `search_stock_videos`, `extract_script_scenes`, `stock_video_capabilities` | Ch. 4, 9 |
| `backend/app/api/routes/video_studio.py` | `_run_background_assembly`, `_validate_selected_clips`, project CRUD, `render_video_project`, `stream_or_download_final_video` | Ch. 4, 5, 9, 11 |
| `backend/app/models/media_production.py` | `GeneratedAudio`, `VideoProject` | Ch. 8 |
| `backend/app/schemas/media_production.py` | `GenerateAudioRequest`, `RegenerateAudioRequest`, `StockVideoClipItem`, `StockVideoSearchResponse`, `ExtractScenesRequest`, `CreateVideoProjectRequest`, `UpdateVideoProjectRequest`, `VideoProjectResponse` | Ch. 8, 9 |
| `backend/alembic/versions/b4d2e8a1c7f0_add_audio_and_video_projects.py` | `upgrade`, `downgrade` creating `generated_audio`, `video_projects` | Ch. 8, 10 |
| `backend/app/tests/test_phase6_audio_tts.py` | mocked Edge TTS route/service tests | Ch. 10, App. B |
| `backend/app/tests/test_phase7_stock_video.py` | mocked Coverr search/scene/SSRF/download tests | Ch. 10, App. B |
| `backend/app/tests/test_phase8_video_assembly.py` | assembly/timeline/project tests | Ch. 10, App. B |
| `frontend/src/components/AudioNarrationPanel.tsx` | voice loading, `handleGenerateNew`, `handleRegenerateCurrent`, `handleDownload`, blob preview | Ch. 4, 6 |
| `frontend/src/components/VideoProducerStudio.tsx` | `loadWorkspace`, `persistProject`, `handleExtractScenes`, `executeSearch`, clip handlers, `handleAssembleVideo`, polling effects, final blob/download, Video Credits | Ch. 4, 6 |
| `frontend/src/pages/VideoPage.tsx` | tab state from `?tab=repurpose|producer`, Producer/Repurpose rendering | Ch. 4, 6 |
| `frontend/src/services/api.ts` | `apiClient`, `extractApiError`, `fetchAuthorizedBlobUrl`, `downloadAuthorizedFile` | Ch. 3, 6 |
| `frontend/src/test/CreatorOSPages.test.tsx`, `Phase1.test.tsx`, `VideoProducer.test.tsx` | Vitest/RTL coverage (7 tests total) | Ch. 10, App. B |
| `frontend/nginx.conf` | CSP, security headers, `/api/` proxy, upload/timeouts | Ch. 6, 10, 12 |
| `docker-compose.yml`, `backend/Dockerfile`, `frontend/Dockerfile` | Services, env, volumes, migration startup command, FFmpeg install | Ch. 6, 10, 12 |

<!-- END-APPENDIX -->
