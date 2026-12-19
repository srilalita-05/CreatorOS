# 3. Repository and Module Map

## 3.1 Top-level layout

```text
CreatorOS/
├── backend/                         FastAPI application and database migrations
│   ├── app/
│   │   ├── main.py                  App creation, lifespan, CORS, error handler, router registration
│   │   ├── core/                    Config, DB engine/session, security, rate limit, logging redaction
│   │   ├── models/                  SQLAlchemy ORM models (19 tables)
│   │   ├── schemas/                 Pydantic request/response and agent output contracts
│   │   ├── api/routes/              11 route modules (53 endpoints)
│   │   ├── services/                Auth, onboarding, dashboard, demo, plan seeding, video helpers
│   │   ├── agents/                  BaseAgent + 8 specialized agents
│   │   ├── workflows/orchestrator.py State-machine multi-agent orchestration
│   │   ├── memory/hindsight_service.py Hindsight adapter, bank isolation, fallback, audit
│   │   ├── llm/                     GeminiService and GroqService clients
│   │   └── tests/                   Pytest suite (20 tests)
│   ├── alembic/                     Migration environment and two revisions
│   ├── scripts/evaluate_memory_vs_stateless.py  Live evaluation script
│   ├── requirements.txt, Dockerfile, alembic.ini, pytest.ini
│   ├── uploads/                     Uploaded source files (runtime, gitignored)
│   ├── processed_clips/             Exported clips (runtime, gitignored)
│   └── creatoros_local.db           Local SQLite database (runtime, gitignored)
├── frontend/                        React + TypeScript SPA
│   ├── src/
│   │   ├── main.tsx, App.tsx        Entry point and route table
│   │   ├── contexts/                AuthContext, ToastContext
│   │   ├── components/              ProtectedRoute, MemoryUsedBadge, AgentPipelineGraph
│   │   ├── layouts/AppShell.tsx     Sidebar, header, mobile navigation
│   │   ├── pages/                   10 pages (Auth, Onboarding, Dashboard, Studio, Memory, Agents, Video, Library, Calendar, Analytics)
│   │   ├── services/api.ts          Axios client, token interceptor, error extractor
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
| `backend/app/main.py` | Creates `FastAPI`, configures logging redaction, lifespan startup, CORS, generic 500 handler, registers 11 routers under `/api/v1` | On startup: creates upload/clip folders, calls `Base.metadata.create_all`, seeds subscription plans. On request: routes to routers; unhandled exceptions become a generic 500 JSON | Settings, database, all routers, `plan_seed`, `logging_utils` | All API features; app startup; error safety |
| `backend/app/core/config.py` | Pydantic Settings loaded from `backend/.env` then root `.env` (environment variables also apply); default values; production JWT check | Reads env values; exposes `cors_origins_list`, `max_upload_bytes`; raises at startup in production if JWT secret is weak | Every backend module reads `settings` | Configuration, CORS, uploads, AI/memory keys, auth |
| `backend/app/core/database.py` | SQLAlchemy engine/session factory; enables SQLite foreign keys; defines `Base` and `get_db` dependency | Opens/closes sessions per request; `get_db` yields a session | Models, routes, services | All DB reads/writes |
| `backend/app/core/security.py` | Bcrypt hash/verify, JWT create/decode, `get_current_user` | Reads Bearer token; verifies signature/expiry using `JWT_SECRET_KEY` and configured algorithm; checks `RevokedToken.jti`; loads active `User` | `users`, `revoked_tokens`, routes via dependency | Registration, login, every protected endpoint, logout revocation |
| `backend/app/core/rate_limit.py` | In-memory sliding-window limiter keyed by `scope:client_host` | `check()` raises 429 when a key reaches its limit in 60 seconds; dependency factory wires limits | Auth, demo, agents, memory demo, content, video analyze, analytics learn routes | Brute-force and AI-abuse throttling (with limitations) |
| `backend/app/core/logging_utils.py` | `SecretRedactingFilter` and `configure_logging` | Scrubs `Bearer ...`, `AIza...`, `gsk_...`, `hsk_...`, and configured secret strings from log messages/args | Used in `main.py`; SDK clients log under `creatoros.*` logger hierarchy | Log hygiene |

### 3.2.2 API route modules

All routes are registered with prefix `/api/v1`. Every module except public auth/health/demo entry points uses `Depends(get_current_user)`.

| Route module | Prefix | Endpoints | Responsibility | Main tables / services |
|---|---|---:|---|---|
| `api/routes/health.py` | `/health` | 1 | Public readiness snapshot: DB, Gemini, Groq Whisper, Hindsight, FFmpeg | `SELECT 1`, Hindsight health, FFmpeg check |
| `api/routes/auth.py` | `/auth` | 4 | Register, login, logout (token revocation), current user | `users`, `revoked_tokens`, `subscription_plans`; security helpers |
| `api/routes/onboarding.py` | `/onboarding` | 2 | Read/save creator profile, prefs, social accounts; retain onboarding fact | `creator_profiles`, `creator_preferences`, `social_accounts`, `users`; Hindsight |
| `api/routes/dashboard.py` | `/dashboard` | 1 | Aggregate profile, ideas, schedule, runs, content, memory status, usage, integration flags | `dashboard_service`; many tables read-only |
| `api/routes/memory.py` | `/memory` | 11 | Status, model status, inspect, retain, recall, reflect, curate, clear, Before/After proof | `hindsight_service`, `content_feedback`, `creator_preferences`, `memory_events`; Gemini |
| `api/routes/agents.py` | `/agents` | 4 | Agent catalog/workflows, manual orchestration, run history/detail | `creator_orchestrator`, `agent_runs`, `agent_messages` |
| `api/routes/content.py` | `/content` | 12 | Idea generation/listing/decision, content generation, section regeneration, library CRUD, detail, feedback, learning history | `content_ideas`, `content_items`, `content_versions`, `content_feedback`; orchestrator, Hindsight, Gemini |
| `api/routes/video.py` | `/video` | 9 | Capabilities, upload, transcript import, analysis, clip edit/export/download, list/detail | `uploaded_videos`, `video_transcripts`, `video_clips`, `usage_records`; Groq, orchestrator, FFmpeg |
| `api/routes/calendar.py` | `/calendar` | 4 | List schedule, create, update, delete with external-publication guard | `content_schedules`, `content_items`, `creator_preferences` |
| `api/routes/analytics.py` | `/analytics` | 3 | Overview with real/sample labels, log a real metric, run performance learning | `analytics_records`, `content_schedules`, `content_items`, `content_feedback`; orchestrator |
| `api/routes/demo.py` | `/demo` | 3 | Demo info, demo login/seed, demo reset (demo user only) | `demo_service`, `users` and all demo-owned tables; Hindsight clear/retain |

### 3.2.3 Models, schemas, services, memory, and LLM clients

| Area | Files | Purpose |
|---|---|---|
| ORM models | `models/user.py`, `creator.py`, `content.py`, `agent_memory.py`, `video.py`, `analytics.py`, `models/__init__.py` | Define 19 tables and relationships. `__init__.py` imports all models so metadata and Alembic see them. |
| Pydantic schemas | `schemas/auth.py`, `onboarding.py`, `dashboard.py`, `memory.py`, `agent.py`, `content.py`, `video.py`, `calendar_analytics.py` | Request validation, response serialization, and agent structured-output contracts. |
| Auth service | `services/auth_service.py` | Duplicate-email check, bcrypt hashing, user creation with Free plan, credential authentication, token response mapping. |
| Onboarding service | `services/onboarding_service.py` | Create/update profile and preferences; create/update social accounts; set `onboarding_completed`; read combined onboarding response. |
| Dashboard service | `services/dashboard_service.py` | Build dashboard payload from scoped queries; check FFmpeg with `shutil.which`; derive memory/usage/integration summaries. |
| Plan seeding | `services/plan_seed.py` | Insert `free`, `creator_pro`, and `studio` plans if missing; return the Free plan. Called at startup and during registration/demo seeding. |
| Demo service | `services/demo_service.py` | Reset or seed the demo user and sample data; issue demo token; retain initial demo memory. |
| Video service | `services/video_service.py` | Validate extension/MIME/size/empty, UUID storage and traversal guard, `ffprobe` duration, audio extraction, FFmpeg clip trim. |
| Hindsight adapter | `memory/hindsight_service.py` | Bank naming, health, create bank, retain/recall/reflect, list memories, curate, clear, local relational fallback, audit events, sanitization. |
| Gemini client | `llm/gemini_client.py` | Central structured generation with Pydantic `response_schema`, retries, timeouts, model validation, typed errors, token/latency logging. |
| Groq client | `llm/groq_client.py` | Optional structured text client (present but unused by agents) and Whisper transcription; model validation, retries, typed errors. |
| Orchestrator | `workflows/orchestrator.py` | Workflow definitions, agent registry, run state machine, memory recall/reflect/retain, handoff persistence, usage records, serialization. |
| Agents | `agents/base.py` plus eight agent files | Shared execution context and structured-run helper; specialized prompts, output models, offline fallback builders, post-validation. |
| Tests | `app/tests/conftest.py` and five phase test files | Isolated SQLite per test, dependency override, mocked SDKs, auth/onboarding/memory/agents/content/video/calendar/analytics/demo tests. |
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
| `src/services/api.ts` | Axios instance with `BASE_URL = VITE_API_BASE_URL || '/api/v1'`, 45s timeout, JSON content type; request interceptor adds Bearer token; `extractApiError` normalizes string/array/object errors. |
| `src/components/MemoryUsedBadge.tsx` | Renders "How memory shaped this", generation source label (Gemini AI, Offline preview, Groq AI, Sample data, AI generated), memory summary, and contributing agent chips. |
| `src/components/AgentPipelineGraph.tsx` | Renders workflow status, duration, Creator Request → Hindsight Recall → agent boxes → optional Hindsight Retain; indicates live Hindsight vs local DB fallback and sync vs logged locally. |

### 3.3.2 Pages and the backend calls they make

| Page / route | Main UI actions | Backend endpoints called |
|---|---|---|
| `AuthPage` (`/auth`) | Sign in, register, launch demo | `POST /auth/login`, `POST /auth/register`, `POST /demo/login` (plus `POST /auth/logout` via shell) |
| `OnboardingPage` (`/onboarding`) | Prefill existing profile; four-step wizard; save and activate memory | `GET /onboarding`, `PUT /onboarding` |
| `DashboardPage` (`/dashboard`) | View status cards and recent items; open features; reset demo for demo user | `GET /dashboard`, `POST /demo/reset` |
| `StudioPage` (`/studio`) | Discover ideas; accept/reject ideas; generate content package; edit, save, approve, regenerate sections; submit feedback | `GET /content/ideas`, `POST /content/ideas/generate`, `PATCH /content/ideas/{id}`, `POST /content/generate`, `PATCH /content/{id}`, `POST /content/{id}/regenerate-section`, `POST /content/{id}/feedback` |
| `MemoryPage` (`/memory`) | View connection status and bank records; run Before/After proof; manually retain, recall, reflect; invalidate a memory; clear bank | `GET /memory/inspect`, `POST /memory/before-after-demo`, `POST /memory/retain`, `POST /memory/recall`, `POST /memory/reflect`, `PATCH /memory/{id}`, `DELETE /memory/bank` |
| `AgentsPage` (`/agents`) | Load catalog and runs; execute a workflow; inspect pipeline and handoffs | `GET /agents/catalog`, `GET /agents/runs`, `POST /agents/orchestrate` |
| `VideoPage` (`/video`) | Upload media; import timestamped transcript; analyze; edit clip bounds; export; download | `GET /video/capabilities`, `GET /video`, `POST /video/upload`, `POST /video/transcript-import`, `POST /video/{id}/analyze`, `PATCH /video/clips/{id}`, `POST /video/clips/{id}/export`, `GET /video/clips/{id}/download` (via `fetch`) |
| `LibraryPage` (`/library`) | Filter/search; open detail/version history; approve; schedule; archive; delete | `GET /content`, `GET /content/{id}`, `PATCH /content/{id}`, `DELETE /content/{id}`, `POST /calendar` |
| `CalendarPage` (`/calendar`) | List; add entry; shift by ±1 day; delete; weekly/monthly horizon toggle | `GET /calendar`, `POST /calendar`, `PATCH /calendar/{id}`, `DELETE /calendar/{id}` |
| `AnalyticsPage` (`/analytics`) | View KPI cards, charts, data-integrity label, learning history; log real metric; run learning agent | `GET /analytics/overview`, `POST /analytics/records`, `POST /analytics/learn` |

The frontend calls only these endpoints. Other backend endpoints exist for completeness or external clients: `GET /health`, `GET /auth/me`, `GET /onboarding` (404 path), `GET /dashboard`, `GET /memory/status`, `GET /memory/gemini-status`, `GET /memory/groq-status`, `GET /agents/runs/{id}`, `GET /content/{id}` (used), `GET /content/learning/history`, `GET /video/{id}`, `GET /demo/info`, and all direct memory operations.

## 3.4 Configuration, infrastructure, and documentation files

| File | Role |
|---|---|
| `.env.example` | Template for app, security, database, Gemini, Groq, Hindsight, video, and frontend variables. Must be copied to `.env` and filled. Never commit the real `.env`. |
| `.env` (not in repo) | Actual secrets and local overrides; ignored by `.gitignore`; loaded by backend settings and Docker Compose substitution. |
| `docker-compose.yml` | Four services: `postgres`, `hindsight`, `backend`, `frontend`; named volumes `pg_data`, `upload_data`, `clip_data`; Postgres healthcheck. |
| `backend/Dockerfile` | Python 3.11 slim + FFmpeg + pip requirements + app copy; command: `alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000`. |
| `frontend/Dockerfile` | Multi-stage Node 22 build (`npm ci`, `npm run build`) then nginx 1.27 Alpine serving `dist/`. |
| `frontend/nginx.conf` | SPA fallback, `/api/` proxy to `backend:8000`, 100 MB client body limit, 180s proxy timeouts, security headers, `server_tokens off`. |
| `frontend/vite.config.ts` | React and Tailwind plugins; dev port 5173; dev proxy `/api` → `http://localhost:8000`; Vitest jsdom config. |
| `backend/alembic.ini`, `backend/alembic/env.py` | Alembic config; reads `settings.DATABASE_URL`; uses batch mode for SQLite alterations. |
| `backend/requirements.txt` | Backend runtime and test dependencies. |
| `frontend/package.json`, `package-lock.json` | Frontend scripts and exact dependency lock. |
| `README.md` | High-level product description, quick start, Docker startup, tests, demo credentials, troubleshooting. |
| `ARCHITECTURE.md` | Architecture overview, user journeys, entity table, phased checklist. It lists 18 models; the current code has 19 after adding `revoked_tokens`. |
| `AGENT_WORKFLOW.md` | Agent responsibilities and handoff contract. |
| `HINDSIGHT_MEMORY_DESIGN.md` | Memory bank design, Hindsight operations, honest fallback. |
| `GEMINI_INTEGRATION.md` | Current Gemini integration design, error mapping, telemetry, secret redaction. |
| `GROQ_INTEGRATION.md` | Older Groq-centric design note; text-generation sections are superseded by Gemini. Whisper transcription sections still apply. |
| `DEMO_SCRIPT.md`, `docs/PRESENTATION_OUTLINE.md`, `TEST_REPORT.md` | Hackathon demo, presentation outline, and historical test report. Test counts still match; some live model names in the historical report reflect an earlier configured model. |
| `SECURITY_AUDIT_REPORT.md` | Detailed security audit with findings V01–V16, fixes, retesting, residual risks, and user-flow narratives. It is the source for much of Chapter 12. |
| `THIRD_PARTY_NOTICES.md` | Third-party attributions. |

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
