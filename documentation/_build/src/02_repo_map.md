# 3. Repository and Module Map

## 3.1 Top-level layout

```text
CreatorOS/
├── backend/                         FastAPI application and database migrations
│   ├── app/
│   │   ├── main.py                  App creation, lifespan, CORS, error handler, router registration
│   │   ├── core/                    Config, DB engine/session, security, rate limit, logging redaction
│   │   ├── models/                  SQLAlchemy ORM models (21 tables, incl. media_production.py)
│   │   ├── schemas/                 Pydantic request/response and agent output contracts (incl. media_production.py)
│   │   ├── api/routes/              14 route modules (71 endpoints)
│   │   ├── services/                9 service modules: auth, onboarding, dashboard, demo, plan seeding,
│   │   │                            video helpers, Edge TTS, Coverr stock video, FFmpeg assembly
│   │   ├── agents/                  BaseAgent + 8 specialized agents
│   │   ├── workflows/orchestrator.py State-machine multi-agent orchestration
│   │   ├── memory/hindsight_service.py Hindsight adapter, bank isolation, fallback, audit
│   │   ├── llm/                     GeminiService and GroqService clients
│   │   └── tests/                   Pytest suite (29 tests across 8 phase files)
│   ├── alembic/                     Migration environment and three revisions
│   ├── scripts/evaluate_memory_vs_stateless.py  Live evaluation script
│   ├── requirements.txt, Dockerfile, alembic.ini, pytest.ini
│   ├── uploads/                     Uploaded source files (runtime, gitignored)
│   ├── processed_clips/             Exported clips, audio/ narration MP3s, assembled/ final MP4s (runtime)
│   └── creatoros_local.db           Local SQLite database (runtime, gitignored)
├── frontend/                        React + TypeScript SPA
│   ├── src/
│   │   ├── main.tsx, App.tsx        Entry point and route table
│   │   ├── contexts/                AuthContext, ToastContext
│   │   ├── components/              ProtectedRoute, MemoryUsedBadge, AgentPipelineGraph,
│   │   │                            AudioNarrationPanel, VideoProducerStudio
│   │   ├── layouts/AppShell.tsx     Sidebar, header, mobile navigation
│   │   ├── pages/                   10 pages (Auth, Onboarding, Dashboard, Studio, Memory, Agents, Video, Library, Calendar, Analytics)
│   │   ├── services/api.ts          Axios client, token interceptor, error extractor, authorized blob/download helpers
│   │   ├── types/api.ts             TypeScript interfaces for API data
│   │   └── test/                    Vitest tests
│   ├── package.json, package-lock.json, vite.config.ts, tsconfig.json, index.html
│   ├── Dockerfile, nginx.conf
├── docs/PRESENTATION_OUTLINE.md     Existing presentation notes
├── documentation/                   This documentation deliverable
├── README.md, ARCHITECTURE.md, AGENT_WORKFLOW.md, GEMINI_INTEGRATION.md, GROQ_INTEGRATION.md
├── HINDSIGHT_MEMORY_DESIGN.md, DEMO_SCRIPT.md, TEST_REPORT.md, SECURITY_AUDIT_REPORT.md
├── THIRD_PARTY_NOTICES.md
├── .env.example                     Safe template; real .env is gitignored
├── .gitignore
└── docker-compose.yml               PostgreSQL, Hindsight, backend, frontend
```

> **Folder note:** `backend/uploads/`, `backend/processed_clips/`, `backend/creatoros_local.db`, `.venv/`, `node_modules/`, and `frontend/dist/` are runtime or build artifacts. They are not application source. The `.gitignore` excludes them, but there is **no `.dockerignore` file**, so a local Docker build can send those folders into the build context (see Chapter 13).

## 3.2 Backend module map

### 3.2.1 Application entry and core

| File | Purpose | Receives / processes / returns | Communicates with | Main features |
|---|---|---|---|---|
| `backend/app/main.py` | Creates `FastAPI`, configures logging redaction (including `COVERR_API_KEY`), lifespan startup, CORS, generic 500 handler, registers 14 routers under `/api/v1` | On startup: creates upload, clip, audio, and assembled-video folders, calls `Base.metadata.create_all`, seeds subscription plans. On request: routes to routers; unhandled exceptions become a generic 500 JSON | Settings, database, all routers, `plan_seed`, `logging_utils` | All API features; app startup; error safety |
| `backend/app/core/config.py` | Pydantic Settings loaded from `backend/.env` then root `.env` (environment variables also apply); default values; production JWT check | Reads env values; exposes `cors_origins_list`, `max_upload_bytes`; includes upload/video/audio export paths, Edge TTS settings, Coverr key/base URL/timeout/cache, stock clip cap, and rate-limit buckets; raises at startup in production if JWT secret is weak | Every backend module reads `settings` | Configuration, CORS, uploads, AI/memory/media keys, narration, stock video, assembly, auth |
| `backend/app/core/database.py` | SQLAlchemy engine/session factory; enables SQLite foreign keys; defines `Base` and `get_db` dependency | Opens/closes sessions per request; `get_db` yields a session | Models, routes, services | All DB reads/writes |
| `backend/app/core/security.py` | Bcrypt hash/verify, JWT create/decode, `get_current_user` | Reads Bearer token; verifies signature/expiry using `JWT_SECRET_KEY` and configured algorithm; checks `RevokedToken.jti`; loads active `User` | `users`, `revoked_tokens`, routes via dependency | Registration, login, every protected endpoint, logout revocation |
| `backend/app/core/rate_limit.py` | In-memory sliding-window limiter keyed by `scope:client_host` | `check()` raises 429 when a key reaches its limit in 60 seconds; dependency factory wires limits for auth/demo, AI, and media buckets | 16 limited routes: auth/demo, content/agents/memory/video/AI actions, audio generate/regenerate (`media_tts`, 60/min), stock search/extract (`media_stock`, 60/min), and video render (`media_render`, 30/min via AI limit) | Brute-force and AI/media-abuse throttling (with limitations) |
| `backend/app/core/logging_utils.py` | `SecretRedactingFilter` and `configure_logging` | Scrubs `Bearer ...`, `AIza...`, `gsk_...`, `hsk_...`, URL parameters named `api_key`/`key`/`token`, and configured secret strings (Gemini, Groq, Hindsight, JWT, Coverr) from log messages/args | Used in `main.py`; SDK/service clients log under `creatoros.*` logger hierarchy | Log hygiene |

### 3.2.2 API route modules

All routes are registered with prefix `/api/v1`. Every module except public auth/health/demo entry points uses `Depends(get_current_user)`.

| Route module | Prefix | Endpoints | Responsibility | Main tables / services |
|---|---|---:|---|---|
| `api/routes/health.py` | `/health` | 1 | Public readiness snapshot: DB, Gemini, Groq Whisper, Hindsight, FFmpeg, Edge TTS flag, Coverr key presence | `SELECT 1`, Hindsight health, FFmpeg check, settings flags |
| `api/routes/auth.py` | `/auth` | 4 | Register, login, logout (token revocation), current user | `users`, `revoked_tokens`, `subscription_plans`; security helpers |
| `api/routes/onboarding.py` | `/onboarding` | 2 | Read/save creator profile, prefs, social accounts; retain onboarding fact | `creator_profiles`, `creator_preferences`, `social_accounts`, `users`; Hindsight |
| `api/routes/dashboard.py` | `/dashboard` | 1 | Aggregate profile, ideas, schedule, runs, content, memory status, usage, integration flags | `dashboard_service`; many tables read-only |
| `api/routes/memory.py` | `/memory` | 10 | Status, model status, inspect, retain, recall, reflect, curate (`PATCH /{memory_id}`), clear, Before/After proof | `hindsight_service`, `content_feedback`, `creator_preferences`, `memory_events`; Gemini |
| `api/routes/agents.py` | `/agents` | 4 | Agent catalog/workflows, manual orchestration, run history/detail | `creator_orchestrator`, `agent_runs`, `agent_messages` |
| `api/routes/content.py` | `/content` | 12 | Idea generation/listing/decision, content generation, section regeneration, library CRUD, detail, feedback, learning history | `content_ideas`, `content_items`, `content_versions`, `content_feedback`; orchestrator, Hindsight, Gemini |
| `api/routes/video.py` | `/video` | 9 | Capabilities, upload, transcript import, analysis, clip edit/export/download, list/detail | `uploaded_videos`, `video_transcripts`, `video_clips`, `usage_records`; Groq, orchestrator, FFmpeg |
| `api/routes/audio.py` | `/audio` | 7 | Edge TTS voices, generate/regenerate narration, list/get, stream/download MP3, delete | `generated_audio`, `usage_records`, `content_items`; `tts_service`, `probe_duration_seconds` |
| `api/routes/stock_video.py` | `/stock-videos` | 3 | Capabilities, Coverr stock search, script-to-scene query extraction | `stock_video_service` (Coverr client, Gemini scene fallback), `content_items` |
| `api/routes/video_studio.py` | `/video-studio` | 8 | Capabilities, projects list/create/get/patch/delete, background render, final file preview/download | `video_projects`, `generated_audio`, `content_items`, `usage_records`; stock validation, FFmpeg assembly, in-process background task |
| `api/routes/calendar.py` | `/calendar` | 4 | List schedule, create, update, delete with external-publication guard | `content_schedules`, `content_items`, `creator_preferences` |
| `api/routes/analytics.py` | `/analytics` | 3 | Overview with real/sample labels, log a real metric, run performance learning | `analytics_records`, `content_schedules`, `content_items`, `content_feedback`; orchestrator |
| `api/routes/demo.py` | `/demo` | 3 | Demo info, demo login/seed, demo reset (demo user only) | `demo_service`, `users` and all demo-owned tables; Hindsight clear/retain |

### 3.2.3 Models, schemas, services, memory, and LLM clients

| Area | Files | Purpose |
|---|---|---|
| ORM models | `models/user.py`, `creator.py`, `content.py`, `agent_memory.py`, `video.py`, `analytics.py`, `media_production.py`, `models/__init__.py` | Define 21 tables and relationships, including `generated_audio` and `video_projects`. `__init__.py` imports all models so metadata and Alembic see them. |
| Pydantic schemas | `schemas/auth.py`, `onboarding.py`, `dashboard.py`, `memory.py`, `agent.py`, `content.py`, `video.py`, `calendar_analytics.py`, `media_production.py` | Request validation, response serialization, and agent structured-output contracts, including narration, stock clip, search response, scene extraction, and video project models. |
| Auth service | `services/auth_service.py` | Duplicate-email check, bcrypt hashing, user creation with Free plan, credential authentication, token response mapping. |
| Onboarding service | `services/onboarding_service.py` | Create/update profile and preferences; create/update social accounts; set `onboarding_completed`; read combined onboarding response. |
| Dashboard service | `services/dashboard_service.py` | Build dashboard payload from scoped queries; resolve FFmpeg/ffprobe (including WinGet lookup on Windows); derive memory/usage/integration summaries including `edge_tts_available: true` and `coverr_configured`. |
| Plan seeding | `services/plan_seed.py` | Insert `free`, `creator_pro`, and `studio` plans if missing; return the Free plan. Called at startup and during registration/demo seeding. |
| Demo service | `services/demo_service.py` | Reset or seed the demo user and sample data; issue demo token; retain initial demo memory. |
| Video service | `services/video_service.py` | Validate extension/MIME/size/empty, UUID storage and traversal guard, `ffprobe` duration (`probe_duration_seconds`), audio extraction, FFmpeg clip trim. |
| TTS service | `services/tts_service.py` | Edge TTS voice catalog (one-hour cache, stale cache fallback), text/voice/rate/pitch validation, MP3 streaming to temp file and atomic replace, boundary-duration estimate, safe file deletion. |
| Stock video service | `services/stock_video_service.py` | Provider registry (active `coverr`), Coverr search with hourly cache and normalization, scene extraction (Gemini + keyword fallback), URL/HTTPS/host validation, DNS/SSRF check, capped streaming download with telemetry ping. |
| Video assembly service | `services/video_assembly_service.py` | Timeline planning (trim water-fill, looping, crossfade/concat), ffprobe stream check, FFmpeg assembly, atomic output, safe output deletion. |
| Hindsight adapter | `memory/hindsight_service.py` | Bank naming, health, create bank, retain/recall/reflect, list memories, curate, clear, local relational fallback, audit events, sanitization. |
| Gemini client | `llm/gemini_client.py` | Central structured generation with Pydantic `response_schema`, retries, timeouts, model validation, typed errors, token/latency logging. |
| Groq client | `llm/groq_client.py` | Optional structured text client (present but unused by agents) and Whisper transcription; model validation, retries, typed errors. |
| Orchestrator | `workflows/orchestrator.py` | Workflow definitions, agent registry, run state machine, memory recall/reflect/retain, handoff persistence, usage records, serialization. |
| Agents | `agents/base.py` plus eight agent files | Shared execution context and structured-run helper; specialized prompts, output models, offline fallback builders, post-validation. |
| Tests | `app/tests/conftest.py` and eight phase test files (`test_phase1_auth_onboarding.py` through `test_phase8_video_assembly.py`) | Isolated SQLite per test, dependency override, mocked SDKs/services, covering auth/onboarding/memory/agents/content/video/calendar/analytics/demo plus audio TTS, Coverr stock search, and video assembly. |
| Evaluation script | `scripts/evaluate_memory_vs_stateless.py` | Live comparison script; skips with an explicit message when `GEMINI_API_KEY` is missing. |

### 3.2.4 The eight agents and six workflows

| Agent class / registry name | Main output | Used in workflows |
|---|---|---|
| `CreatorIntelligenceAgent` | Profile summary, audience, style, constraints, confidence, evidence | `idea_discovery`, `script_generation`, `cross_platform_campaign`, `full_autonomous_pipeline`, `video_repurposing` |
| `ResearchTrendAgent` | Topic opportunities, content gaps, honest source disclaimer | `idea_discovery`, `full_autonomous_pipeline` |
| `ContentStrategyAgent` | Pillars, weekly themes, platform priorities, formats, cadence, anti-repetition notes | `idea_discovery`, `full_autonomous_pipeline`, `performance_learning` |
| `ScriptWriterAgent` | Title, hook, story beats, full script, examples, CTA, duration, language | `script_generation`, `cross_platform_campaign`, `full_autonomous_pipeline` |
| `PlatformAdaptationAgent` | One package per requested platform | `cross_platform_campaign`, `full_autonomous_pipeline` |
| `BrandVoiceAgent` | Brand score, tone/vocabulary/language/audience checks, issues, corrections, approval flag | `script_generation`, `cross_platform_campaign`, `full_autonomous_pipeline`, `video_repurposing` |
| `VideoIntelligenceAgent` | Summary and timestamp-grounded clip suggestions | `video_repurposing` only |
| `PerformanceLearningAgent` | What works, improvements, explanations, experiments, strategy changes, durable lesson, caveat | `performance_learning` only |

| Workflow key | Agents in order | Triggered by |
|---|---|---|
| `idea_discovery` | CreatorIntelligence → ResearchTrend → ContentStrategy | `POST /content/ideas/generate`; manual `POST /agents/orchestrate` |
| `script_generation` | CreatorIntelligence → ScriptWriter → BrandVoice | `POST /content/generate` when adaptation is off or only one platform; manual orchestration |
| `cross_platform_campaign` | CreatorIntelligence → ScriptWriter → PlatformAdaptation → BrandVoice | `POST /content/generate` when adaptation is on and more than one platform is selected; manual orchestration |
| `full_autonomous_pipeline` | CreatorIntelligence → ResearchTrend → ContentStrategy → ScriptWriter → PlatformAdaptation → BrandVoice | Manual `POST /agents/orchestrate` (default workflow) |
| `video_repurposing` | CreatorIntelligence → VideoIntelligence → BrandVoice | `POST /video/{id}/analyze` only; not selectable in the Agents page and not allowed by the orchestrate request schema |
| `performance_learning` | PerformanceLearning → ContentStrategy | `POST /analytics/learn`; manual orchestration |

## 3.3 Frontend module map

### 3.3.1 App shell, routing, and shared state

| File | Purpose |
|---|---|
| `src/main.tsx` | Mounts `<App />` inside React `StrictMode`; imports global CSS. |
| `src/App.tsx` | Wraps `ToastProvider` → `AuthProvider` → `BrowserRouter`; lazy-loads feature pages; `/auth` is public; all workspace routes use `ProtectedLayout` (`ProtectedRoute` + `AppShell` + `Suspense`); `*` redirects to `/dashboard`. |
| `src/contexts/AuthContext.tsx` | Holds `user` and `loading`; restores session by calling `/auth/me` when a token exists in `localStorage`; exposes `login`, `register`, `setSessionFromToken`, `refreshUser`, `logout`. Removes token if `/auth/me` fails. |
| `src/contexts/ToastContext.tsx` | Holds up to the latest four toasts; shows success/error/info messages for 4.5 seconds; renders accessible live region. |
| `src/components/ProtectedRoute.tsx` | Shows a restore spinner while auth loads; redirects unauthenticated users to `/auth` with the source path in router state. |
| `src/layouts/AppShell.tsx` | Responsive sidebar with nine navigation links, user card with optional Demo badge, Sign Out button, header link to Memory Proof, skip-to-content link. |
| `src/services/api.ts` | Axios instance with `BASE_URL = VITE_API_BASE_URL || '/api/v1'`, 45s timeout, JSON content type; request interceptor adds Bearer token; `extractApiError` normalizes string/array/object errors; `fetchAuthorizedBlobUrl` and `downloadAuthorizedFile` use `fetch()` with Bearer token for audio, clip, and final-video files. |
| `src/components/MemoryUsedBadge.tsx` | Renders "How memory shaped this", generation source label (Gemini AI, Offline preview, Groq AI, Sample data, AI generated), memory summary, and contributing agent chips. |
| `src/components/AgentPipelineGraph.tsx` | Renders workflow status, duration, Creator Request → Hindsight Recall → agent boxes → optional Hindsight Retain; indicates live Hindsight vs local DB fallback and sync vs logged locally. |
| `src/components/AudioNarrationPanel.tsx` | Edge TTS narration UI in compact mode (Studio: no title field/saved selector) or full mode (Producer: saved-narration selector and title). Loads voices, generates/regenerates via API, auto-selects locale from language hint, shows MP3 preview and download. |
| `src/components/VideoProducerStudio.tsx` | AI Video Producer workspace: workspace load/prefill, script/audio/project controls, scene suggestions, Coverr search with preview modal and paging, selected clip list, project save/render, 1.2 s polling, final MP4 blob preview/download, Video Credits panel. |

### 3.3.2 Pages and the backend calls they make

| Page / route | Main UI actions | Backend endpoints called |
|---|---|---|
| `AuthPage` (`/auth`) | Sign in, register, launch demo | `POST /auth/login`, `POST /auth/register`, `POST /demo/login` (plus `POST /auth/logout` via shell) |
| `OnboardingPage` (`/onboarding`) | Prefill existing profile; four-step wizard; save and activate memory | `GET /onboarding`, `PUT /onboarding` |
| `DashboardPage` (`/dashboard`) | View status cards and recent items; open features; reset demo for demo user | `GET /dashboard`, `POST /demo/reset` |
| `StudioPage` (`/studio`) | Discover ideas; accept/reject ideas; generate content package; edit, save, approve, regenerate sections; submit feedback; generate narration in compact Edge TTS panel; open AI Video Producer for the active item | `GET /content/ideas`, `POST /content/ideas/generate`, `PATCH /content/ideas/{id}`, `POST /content/generate`, `PATCH /content/{id}`, `POST /content/{id}/regenerate-section`, `POST /content/{id}/feedback`, `GET /audio/voices`, `POST /audio/generate`, `POST /audio/{id}/regenerate`, `GET /audio/{id}/file` (blob); navigates to `/video?contentId=...&tab=producer` |
| `MemoryPage` (`/memory`) | View connection status and bank records; run Before/After proof; manually retain, recall, reflect; invalidate a memory; clear bank | `GET /memory/inspect`, `POST /memory/before-after-demo`, `POST /memory/retain`, `POST /memory/recall`, `POST /memory/reflect`, `PATCH /memory/{id}`, `DELETE /memory/bank` |
| `AgentsPage` (`/agents`) | Load catalog and runs; execute a workflow; inspect pipeline and handoffs | `GET /agents/catalog`, `GET /agents/runs`, `POST /agents/orchestrate` |
| `VideoPage` (`/video`) | Two tabs: **AI Video Producer** (default unless `?tab=repurpose`): script/audio, scene suggestions, Coverr search, clip selection, project save, render polling, final preview/download, Video Credits. **Repurpose Video** tab: upload media, import timestamped transcript, analyze, edit clip bounds, export, download | Producer tab: `GET /video-studio/capabilities`, `GET /content`, `GET /audio`, `GET /audio/voices`, `POST /audio/generate`, `POST /audio/{id}/regenerate`, `GET /audio/{id}/file` (blob), `GET /stock-videos/search`, `POST /stock-videos/extract-scenes`, `GET/POST /video-studio/projects`, `GET/PATCH /video-studio/projects/{id}`, `POST /video-studio/projects/{id}/render`, `GET /video-studio/projects/{id}/file` (blob). Repurpose tab: `GET /video/capabilities`, `GET /video`, `POST /video/upload`, `POST /video/transcript-import`, `POST /video/{id}/analyze`, `PATCH /video/clips/{id}`, `POST /video/clips/{id}/export`, `GET /video/clips/{id}/download` (authorized blob helper) |
| `LibraryPage` (`/library`) | Filter/search; open detail/version history; approve; schedule; archive; delete | `GET /content`, `GET /content/{id}`, `PATCH /content/{id}`, `DELETE /content/{id}`, `POST /calendar` |
| `CalendarPage` (`/calendar`) | List; add entry; shift by ±1 day; delete; weekly/monthly horizon toggle | `GET /calendar`, `POST /calendar`, `PATCH /calendar/{id}`, `DELETE /calendar/{id}` |
| `AnalyticsPage` (`/analytics`) | View KPI cards, charts, data-integrity label, learning history; log real metric; run learning agent | `GET /analytics/overview`, `POST /analytics/records`, `POST /analytics/learn` |

The frontend calls only these endpoints. Other backend endpoints exist for completeness or external clients: `GET /health`, `GET /auth/me`, `GET /onboarding` (404 path), `GET /dashboard`, `GET /memory/status`, `GET /memory/gemini-status`, `GET /memory/groq-status`, `GET /agents/runs/{id}`, `GET /content/learning/history`, `GET /video/{id}`, `GET /demo/info`, memory tools exposed through Memory page, `GET /audio/{id}`, `DELETE /audio/{id}`, `GET /stock-videos/capabilities`, `DELETE /video-studio/projects/{id}`, and `POST /content`/manual create.

## 3.4 Configuration, infrastructure, and documentation files

| File | Role |
|---|---|
| `.env.example` | Template for app, security, database, Gemini, Groq, Hindsight, video, Edge TTS, Coverr, and frontend variables. Includes `COVERR_API_KEY`, `AUDIO_EXPORT_DIR`, `VIDEO_EXPORT_DIR`, `FFPROBE_PATH`, `EDGE_TTS_DEFAULT_VOICE`, `EDGE_TTS_MAX_CHARS`, and `MAX_STOCK_CLIP_MB`. Must be copied to `.env` and filled. Never commit the real `.env`. |
| `.env` (not in repo) | Actual secrets and local overrides; ignored by `.gitignore`; loaded by backend settings and Docker Compose substitution. |
| `docker-compose.yml` | Four services: `postgres`, `hindsight`, `backend`, `frontend`; named volumes `pg_data`, `upload_data`, `clip_data` (mounts `/app/processed_clips`, including `audio/` and `assembled/`); Postgres healthcheck; backend receives `COVERR_API_KEY`, `EDGE_TTS_DEFAULT_VOICE`, `AUDIO_EXPORT_DIR`, `VIDEO_EXPORT_DIR`. |
| `backend/Dockerfile` | Python 3.11 slim + FFmpeg + pip requirements + app copy; command: `alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000`. |
| `frontend/Dockerfile` | Multi-stage Node 22 build (`npm ci`, `npm run build`) then nginx 1.27 Alpine serving `dist/`. |
| `frontend/nginx.conf` | SPA fallback, `/api/` proxy to `backend:8000`, 100 MB client body limit, 180s proxy timeouts, security headers (`CSP` allows Coverr/Google storage media previews, `frame-ancestors 'none'`, etc.), `server_tokens off`. |
| `frontend/vite.config.ts` | React and Tailwind plugins; dev port 5173; dev proxy `/api` → `http://localhost:8000`; Vitest jsdom config. |
| `backend/alembic.ini`, `backend/alembic/env.py` | Alembic config; reads `settings.DATABASE_URL`; uses batch mode for SQLite alterations. |
| `backend/requirements.txt` | Backend runtime and test dependencies. |
| `frontend/package.json`, `package-lock.json` | Frontend scripts and exact dependency lock. |
| `README.md` | High-level product description, quick start, Docker startup, tests, demo credentials, troubleshooting. |
| `ARCHITECTURE.md` | Architecture overview, user journeys, entity table, phased checklist. It is older than the code: live metadata has 21 mapped tables after `revoked_tokens`, `generated_audio`, and `video_projects`; the current working tree uses Coverr, not Pixabay/Pexels. |
| `AGENT_WORKFLOW.md` | Agent responsibilities and handoff contract. |
| `HINDSIGHT_MEMORY_DESIGN.md` | Memory bank design, Hindsight operations, honest fallback. |
| `GEMINI_INTEGRATION.md` | Current Gemini integration design, error mapping, telemetry, secret redaction. |
| `GROQ_INTEGRATION.md` | Older Groq-centric design note; text-generation sections are superseded by Gemini. Whisper transcription sections still apply. |
| `DEMO_SCRIPT.md`, `docs/PRESENTATION_OUTLINE.md`, `TEST_REPORT.md` | Hackathon demo, presentation outline, and historical test report. Historical counts predate the media commit (current tests: backend 29, frontend 3 files/7 tests); some live model names reflect an earlier configuration. |
| `SECURITY_AUDIT_REPORT.md` | Detailed security audit with findings V01–V16, fixes, retesting, residual risks, and user-flow narratives. Chapter 12 combines it with review of the newer media code (Coverr downloads, TTS, background render). |
| `THIRD_PARTY_NOTICES.md` | Third-party attributions (Edge TTS, Coverr, etc., as listed in the file). |

## 3.5 How the layers connect: call chain examples

**Example A — load the dashboard**

```text
DashboardPage.tsx
  → apiClient.get('/dashboard')                         [axios interceptor adds Bearer JWT]
  → GET /api/v1/dashboard
  → routes/dashboard.py: dashboard_overview()
  → get_current_user() validates JWT and loads User
  → hindsight_service.check_health()                    [Hindsight server, 3s timeout]
  → dashboard_service.get_dashboard_overview(db, user, health flags)
  → SQLAlchemy queries scoped by user.id
  → DashboardOverviewResponse JSON
  → DashboardPage setData() and render status cards and lists
```

**Example B — generate a content package**

```text
StudioPage.tsx handleGenerateContent()
  → POST /api/v1/content/generate
  → routes/content.py: generate_content_package()
  → orchestrator.execute_workflow(workflow_type = cross_platform_campaign | script_generation)
  → memory recall (+ optional reflect) → agents (BaseAgent.run_structured → GeminiService)
  → AgentRun + AgentMessage rows; memory retain; UsageRecord rows
  → ContentItem + ContentVersion rows for script and each platform package
  → response {items, brand_voice, agent_run}
  → StudioPage shows tabs, MemoryUsedBadge, AgentPipelineGraph, editor and feedback form
```

**Example C — analyze a video transcript**

```text
VideoPage.tsx handleAnalyze()
  → POST /api/v1/video/{video_id}/analyze
  → routes/video.py: analyze_video_for_clips()
  → verifies video belongs to user and has transcript segments
  → orchestrator.execute_workflow('video_repurposing', extra_inputs={segments})
  → CreatorIntelligenceAgent → VideoIntelligenceAgent (clamps timestamps) → BrandVoiceAgent
  → deletes previous clips for this video, inserts new VideoClip rows (export_status = suggested)
  → response UploadedVideoResponse with transcript and clips
  → VideoPage updates selected video and renders editable timeline cards
```

**Example D — narrate a script and assemble a stock-footage video**

```text
AudioNarrationPanel.tsx handleGenerateNew()
  → POST /api/v1/audio/generate {text, voice, rate, pitch, content_item_id}
  → routes/audio.py generate_audio()
  → tts_service.synthesize_to_mp3() → Microsoft Edge TTS → MP3 under AUDIO_EXPORT_DIR
  → probe_duration_seconds() (ffprobe if available, else Edge TTS boundary estimate)
  → GeneratedAudio row (status=ready) + UsageRecord(tts_audio) → response

VideoProducerStudio.tsx executeSearch() / handleSelectOrReplaceClip() / handleAssembleVideo()
  → GET /api/v1/stock-videos/search → stock_video_service (Coverr /videos, x-api-key, 1h cache)
  → POST or PATCH /api/v1/video-studio/projects (selected_clips_json, audio_id, attribution)
  → POST /api/v1/video-studio/projects/{id}/render → 202 queued + asyncio background task
  → task: download_stock_clip_safely() → ffprobe clip durations → compute_timeline_plan()
          → FFmpeg assembly → project_{uuid}.mp4 in VIDEO_EXPORT_DIR
          → video_projects status/progress + UsageRecord(video_assembly)
  → frontend polls GET /api/v1/video-studio/projects/{id} every 1.2 s
  → GET /api/v1/video-studio/projects/{id}/file (Bearer blob) → final preview/download
```
