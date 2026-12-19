# 6. System Architecture

## 6.1 Architectural style

CreatorOS AI is a **modular monolith REST application** with a separate single-page frontend and external services for memory, AI, stock footage, narration, and media processing. There are no microservices or external message queues. Final video assembly runs as an **in-process asyncio background task** inside the backend process.

| Characteristic | Current implementation |
|---|---|
| Backend | Python 3.11+ (Docker image `python:3.11-slim`), FastAPI, Pydantic v2, SQLAlchemy 2, Uvicorn |
| Frontend | React 19, TypeScript, Vite, React Router 7, Tailwind CSS 4, Recharts, Axios |
| Primary database | SQLite file by default for local development; PostgreSQL 18 (`pgvector/pgvector:pg18`) in Docker Compose |
| Persistent memory | Hindsight HTTP service; per-user bank `{prefix}_user_{id}`; best-effort with local DB fallback |
| Text generation | Google Gemini via `google-genai` SDK; configured model validated with `models.list()` at runtime |
| Audio transcription | Optional Groq Whisper (`whisper-large-v3-turbo`) |
| Audio narration | Microsoft Edge TTS online neural speech via `edge-tts` SDK; no API key |
| Stock video | Coverr Stock Videos API via `httpx` with `x-api-key` header; CC0-style free clips with attribution `Videos by Coverr` |
| Media processing | Local FFmpeg/ffprobe executables invoked as subprocess argument lists (audio extraction, clip trim, duration probe, final video assembly) |
| Background work | In-process asyncio task for AI Video Producer renders, plus client polling every 1.2 s; no external job queue |
| API style | REST under `/api/v1`; OpenAPI docs at `/docs`; 71 operations across 14 route modules |
| Authentication | Stateless JWT Bearer tokens with server-side revocation for logout |
| Tenancy | Row-level ownership by `user_id`; every user-facing query filters by the authenticated user |
| Schema creation | SQLAlchemy `Base.metadata.create_all()` at FastAPI startup; Alembic migrations exist for migration-managed changes |

**Design consequences.**
- A single backend process handles HTTP, database writes, agent orchestration, Edge TTS, Coverr API calls, FFmpeg subprocesses, and render background tasks. A long multi-agent request occupies a worker for its whole duration, while final video assembly continues in an in-process task after the render request returns `202`.
- The frontend never talks directly to Gemini, Groq, Hindsight, PostgreSQL, Edge TTS, or FFmpeg. The backend calls Coverr for search and downloads; the browser may load Coverr/CDN-hosted preview images and video under the nginx CSP allowlist.
- Memory is an enhancement, not a hard dependency, for most routes. When Hindsight is unavailable, the app continues with local fallback facts and explicitly marks operations as unsynced.
- There is no durable job queue. Multi-agent work is synchronous within HTTP requests; video assembly is an in-process background task that is lost if the backend restarts. A client timeout can leave a run saved while the user sees an error.

## 6.2 High-level architecture

![CreatorOS AI high-level architecture](diagrams/d01_system_architecture.png)

*Figure 6-1. Browser, FastAPI backend, data stores, and external services. Diagram source: Appendix A, D01.*

The browser serves the React single-page app and calls the relative API base `/api/v1`. In development, Vite runs on port 5173 and proxies `/api` to `http://localhost:8000`. In Docker Compose, nginx serves the built static files on port 80 (published as `127.0.0.1:3000`) and proxies `/api/` to the `backend` container. The backend reaches PostgreSQL, upload/clip/audio/assembled volumes, Hindsight, Gemini, Groq, Microsoft Edge TTS, Coverr, and FFmpeg.

## 6.3 Layer responsibilities

| Layer | Components | Responsibilities | Must not do |
|---|---|---|---|
| Presentation | `frontend/src/pages`, `layouts`, `components`, `contexts` | Render pages, hold form state, call the REST API, display loading/error/empty states, store the JWT | Talk to databases or AI providers directly |
| API boundary | `backend/app/api/routes/*.py`, `schemas/*.py`, `api/deps.py`, `core/security.py` | Route paths, request validation, authentication, authorization/ownership checks, rate limiting, response serialization, HTTP status mapping | Contain long prompts or media subprocess logic |
| Orchestration and agents | `workflows/orchestrator.py`, `agents/*.py` | Select pipelines, manage run state, recall/reflect/retain memory, call agents in order, enforce schema validation, handle preview fallback | Return HTTP responses directly |
| Domain services | `services/*.py`, `memory/hindsight_service.py` | Registration/login/onboarding, demo seeding, dashboard aggregation, content/calendar helpers, video pipeline, Edge TTS narration, Coverr stock search/scene extraction, final video assembly, plan seeding, rate limiting, logging | Render HTML or manage React state |
| LLM clients | `llm/gemini_client.py`, `llm/groq_client.py` | HTTP/SDK calls, retries, timeouts, model validation, JSON extraction and schema validation, safe error classes | Decide product workflows or authorization |
| Persistence | `core/database.py`, `models/*.py`, `alembic/versions/` | SQLAlchemy sessions, 21 mapped tables (22 SQLite tables with `alembic_version`), relationships, indexes, FK rules | Enforce ownership; routes/services must add `user_id` filters |
| Platform/runtime | `main.py`, `core/config.py`, `core/logging_utils.py`, Dockerfiles, nginx, compose | App startup, CORS, safe 500 handler, logging with secret redaction, container wiring, proxy and static serving | Provide high availability, queues, or autoscaling |

### 6.3.1 Backend module map

```text
backend/app/
  main.py                  FastAPI app, lifespan, CORS, routers, global 500 handler
  core/
    config.py              Pydantic Settings; reads backend/.env and root .env
    database.py            Engine, SessionLocal, Base
    security.py            bcrypt hashing, JWT create/decode, get_current_user, revocation check
    logging_utils.py       Logging configuration and secret redaction
    rate_limit.py          In-memory per-process sliding-window limiter
  api/
    deps.py                get_db dependency
    routes/                auth, onboarding, dashboard, memory, agents, content, video,
                           audio, stock_video, video_studio, calendar, analytics, demo,
                           health (14 modules, 71 endpoints)
  models/                  21 SQLAlchemy tables across model modules (user, creator, content,
                           agent_memory, video, analytics, media_production)
  schemas/                 Pydantic request/response models (incl. media_production.py)
  services/                auth, onboarding, dashboard, video, demo, plan_seed,
                           tts_service, stock_video_service, video_assembly_service
  memory/                  Hindsight service wrapper and local fallback builders
  llm/                     Gemini and Groq clients
  agents/                  base agent contract plus 8 specialized agents
  workflows/               orchestrator.py (state machine and pipeline registry)
  tests/                   29 pytest tests with mocked external services
```

### 6.3.2 Frontend module map

| Area | Files | Purpose |
|---|---|---|
| Entry | `main.tsx`, `App.tsx`, `index.css` | Mount React, set routes, lazy-load pages |
| Routing guard | `components/ProtectedRoute.tsx` | Show restore spinner; redirect unauthenticated users to `/auth` |
| Shell | `layouts/AppShell.tsx`, `components/Sidebar.tsx` | Persistent navigation, profile summary, sign out, mobile header |
| Contexts | `contexts/AuthContext.tsx`, `contexts/ToastContext.tsx` | JWT/user session and transient toast messages |
| API layer | `services/api.ts`, `types/api.ts` | Axios instance with base URL, 45-second timeout, Bearer interceptor; `fetchAuthorizedBlobUrl` and `downloadAuthorizedFile` for JSON-unfriendly authenticated files; shared TypeScript types |
| Pages | 10 page components under `pages/` | Auth, Onboarding, Dashboard, Studio, Memory, Agents, Video, Library, Calendar, Analytics |
| Specialized components | `AgentPipelineGraph.tsx`, `MemoryUsedBadge.tsx`, `AudioNarrationPanel.tsx`, `VideoProducerStudio.tsx` | Execution graph, memory-source badge, Edge TTS narration panel (compact Studio and full Producer modes), stock-search/video-project/render workspace |

All routes except `/auth` are wrapped in `ProtectedLayout` (auth guard, shell, Suspense). Unknown paths redirect to `/dashboard`. The eight feature pages after Dashboard are lazy-loaded; Auth and Dashboard are eagerly imported. There is **no `ErrorBoundary.tsx`** in the current source tree; render errors are not caught by a component boundary.

## 6.4 Configuration and runtime wiring

- Settings are loaded by `pydantic-settings` from `backend/.env` first, then `backend/../.env`, with process environment variables taking precedence. Unknown keys are ignored. Real credential values are never printed in this document.
- Default values include `APP_NAME="CreatorOS AI"`, `ENVIRONMENT="development"`, `BACKEND_HOST="0.0.0.0"`, `BACKEND_PORT=8000`, `ACCESS_TOKEN_EXPIRE_MINUTES=1440`, `DATABASE_URL` pointing to `backend/creatoros_local.db`, and `CORS_ORIGINS` for `localhost:5173` and `127.0.0.1:5173`.
- In production (`ENVIRONMENT=production`), a validator rejects a JWT secret shorter than 32 characters or one of the known weak defaults. The error is raised at settings construction time, so the backend refuses to start with an unsafe secret in production mode.
- `GEMINI_MODEL` defaults to `gemini-3.1-flash-lite`; `GEMINI_TIMEOUT_SECONDS=45`; `GEMINI_MAX_RETRIES=2`.
- `GROQ_MODEL` defaults to `openai/gpt-oss-120b` (used only for model-status checks in the current code); `GROQ_WHISPER_MODEL` defaults to `whisper-large-v3-turbo`.
- `HINDSIGHT_API_URL` defaults to `http://localhost:8888`; `HINDSIGHT_BANK_ID_PREFIX="creatoros"`; `HINDSIGHT_TIMEOUT_SECONDS=20`.
- `MAX_UPLOAD_MB=100`; `UPLOAD_DIR` defaults to `backend/uploads`; `CLIP_EXPORT_DIR` defaults to `backend/processed_clips`; `AUDIO_EXPORT_DIR` defaults to `backend/processed_clips/audio`; `VIDEO_EXPORT_DIR` defaults to `backend/processed_clips/assembled`; `FFMPEG_PATH="ffmpeg"`; `FFPROBE_PATH="ffprobe"` (FFmpeg resolution also searches WinGet on Windows; ffprobe falls back to the sibling beside resolved FFmpeg).
- `EDGE_TTS_DEFAULT_VOICE="en-US-AriaNeural"` (declared but not read by runtime code), `EDGE_TTS_MAX_CHARS=15000`, `EDGE_TTS_TIMEOUT_SECONDS=45`.
- `COVERR_API_KEY=""`; `COVERR_API_BASE_URL="https://api.coverr.co"`; `COVERR_TIMEOUT_SECONDS=20`; `COVERR_CACHE_TTL_SECONDS=3600`; `MAX_STOCK_CLIP_MB=80`.
- `RATE_LIMIT_AUTH_PER_MINUTE=30`, `RATE_LIMIT_AI_PER_MINUTE=30`, and `RATE_LIMIT_MEDIA_PER_MINUTE=60` configure the in-memory limiter.

**CORS.** The app uses `CORSMiddleware` with the parsed `CORS_ORIGINS` list, credentials allowed, all methods, and all headers. Compose sets origins for `localhost:5173`, `localhost:3000`, and `127.0.0.1:3000`.

**Startup.** At FastAPI lifespan start, the app creates `UPLOAD_DIR`, `CLIP_EXPORT_DIR`, `AUDIO_EXPORT_DIR`, and `VIDEO_EXPORT_DIR`, runs `Base.metadata.create_all(bind=engine)`, seeds the three default subscription plans, and logs initialization. Local Uvicorn startup does not run Alembic automatically; the backend Docker command runs `alembic upgrade head` before Uvicorn. See Chapter 10 for execution order.

## 6.5 Frontend architecture and request handling

1. `main.tsx` mounts `<App />`. `ToastProvider` wraps `AuthProvider`, which wraps `BrowserRouter`.
2. On mount, `AuthProvider` reads `localStorage["creatoros_access_token"]`. If present, it calls `GET /auth/me`; on failure it removes the token. `loading` gates route rendering.
3. Login, register, and demo login all call `setSessionFromToken()`, which saves the token and sets the user object.
4. `apiClient` is an Axios instance with `baseURL` from `VITE_API_BASE_URL` (default `/api/v1`) and a **45-second timeout**. A request interceptor adds `Authorization: Bearer <token>` when present. There is no automatic token refresh and no global 401 redirect interceptor. `fetchAuthorizedBlobUrl(path)` and `downloadAuthorizedFile(path, filename)` use `fetch()` with the same base URL and explicit Bearer header for audio previews/downloads, clip download, and final video preview/download; object URLs are revoked on cleanup.
5. Pages fetch their own data in `useEffect` hooks and hold data in local component state. There is no global data cache such as React Query. After mutations, pages usually reload the full list or dashboard.
6. The UI uses a dark “glass panel” Tailwind style, icons from `lucide-react`, route icons in the sidebar, and Recharts for analytics. There is no top-level `ErrorBoundary` component in the codebase.
7. By default the SPA uses the relative base `/api/v1`: Vite proxies `/api` in development (`vite.config.ts`), and nginx proxies `/api/` to `backend:8000` in Compose (`frontend/nginx.conf`). `VITE_API_BASE_URL` can override the base at build time. If a deployment serves the SPA and API on separate origins, that API origin must be added to `CORS_ORIGINS` and allowed by the CSP `connect-src`.

**Frontend limitations that follow from this design.**
- A 45-second Axios timeout is shorter than some multi-agent or FFmpeg workflows can take. The backend may finish later; the saved run appears after a refresh. Video assembly avoids this by returning `202` and polling, but polling has no timeout or backoff and ignores transient poll errors.
- Search in Library fires a request on every keystroke with no debounce.
- Some API capabilities have no UI controls: editing a memory text, custom idea rejection reason, setting `published_verified`, viewing `updated_strategy`, analytics record editing/deletion, content section regeneration instruction input, audio pitch and deletion, project deletion, and video project cancel/retry controls.
- `VideoPage` has two tabs: **AI Video Producer** (the default unless `?tab=repurpose` is present) and **Repurpose Video** (upload/transcript/clip workflow).

## 6.6 Multi-agent orchestration



### 6.6.1 Agent contract

Every specialized agent extends `BaseAgent` in `backend/app/agents/base.py` and receives an `AgentExecutionContext` containing the user and run IDs, step order, request text, workflow type, creator profile, preferences, recalled memories, reflection summary, prior handoffs, platforms, format, optional language/tone overrides, extra inputs, and the preview-fallback flag.

Each agent declares a name, a role summary, a Pydantic output model, a prompt builder, and optionally a `fallback_builder`. `execute()` builds the prompt, calls Gemini structured generation, validates the result with the output schema, and returns an `AgentHandoff` with agent name, task ID, status (`completed`, `failed`, or `needs_review`), structured output, evidence/memory references, validation warnings, next recommended action, model used, tokens used, duration, error message, and error status code. If Gemini is unavailable or fails, the base agent either uses the fallback builder when allowed or returns a failed handoff with the mapped status.

### 6.6.2 Workflow pipelines

| Workflow type | Ordered agents in current code | Triggered by |
|---|---|---|
| `idea_discovery` | CreatorIntelligenceAgent → ResearchTrendAgent → ContentStrategyAgent | `POST /content/ideas/generate` |
| `script_generation` | CreatorIntelligenceAgent → ScriptWriterAgent → BrandVoiceAgent | `POST /content/generate` with one platform or adaptation off; Agent Control Center |
| `cross_platform_campaign` | CreatorIntelligenceAgent → ScriptWriterAgent → PlatformAdaptationAgent → BrandVoiceAgent | `POST /content/generate` with adaptation on and more than one platform; Agent Control Center |
| `full_autonomous_pipeline` | CreatorIntelligenceAgent → ResearchTrendAgent → ContentStrategyAgent → ScriptWriterAgent → PlatformAdaptationAgent → BrandVoiceAgent | Agent Control Center only |
| `video_repurposing` | CreatorIntelligenceAgent → VideoIntelligenceAgent → BrandVoiceAgent | `POST /video/{video_id}/analyze` (the Control Center UI hides this option) |
| `performance_learning` | PerformanceLearningAgent → ContentStrategyAgent | `POST /analytics/learn`; Agent Control Center |

An unknown workflow falls back to `full_autonomous_pipeline`. The Control Center schema accepts the five non-video workflows; `video_repurposing` is accepted by the internal orchestrator and is triggered by the video route.

### 6.6.3 Run state and persistence

![Orchestrator state diagram](diagrams/d06_orchestrator_states.png)

*Figure 6-2. Agent-run states and side effects. Diagram source: Appendix A, D06.*

1. The orchestrator inserts an `AgentRun` with status `pending` and commits, so the run has an ID even if the process stops immediately afterward.
2. **Missing-information gate:** if the user has no `CreatorProfile` and the trimmed request is shorter than 10 characters, the run becomes `needs_review` with a message asking for onboarding or a topic/audience description. No agents run and no usage tokens are recorded (the early return happens before usage recording).
3. Otherwise it sets status `running`. It loads the profile/preferences (using defaults if absent), calls Hindsight recall with a query containing the workflow and request, and records a `recall` entry in `memory_operations`. Recall may return Hindsight memories or relational fallback facts.
4. For `idea_discovery`, `performance_learning`, and `full_autonomous_pipeline`, it also calls Hindsight reflect with a style/hook/topic question and records the operation. Reflection text is passed to the agents only when the call actually synced.
5. It gathers up to 12 recent content titles plus up to 10 rejected idea titles into `extra_inputs.existing_titles`. For `performance_learning`, it adds the latest 10 feedback rows and latest 15 analytics records with their sample flags.
6. Agents run sequentially. Each handoff is stored immediately as an `AgentMessage` and committed. `handoffs` gives later agents access to earlier structured outputs. A failed handoff stops the loop; `needs_review` or BrandVoice `approved=false` marks the run for review.
7. If no agent failed, a lesson is retained in Hindsight: a PerformanceLearning `durable_memory_lesson` (kind `feedback_lesson`); otherwise a summary of the ScriptWriter title and platforms; otherwise the top two ResearchTrend titles. A retain result is appended to `memory_operations`.
8. The orchestrator always records a `UsageRecord(action_type="agent_run", units=1)` after the loop (including failed runs), and a second `llm_tokens` record when total tokens exceed zero. Token usage is the sum of agent handoff tokens.
9. It saves duration, memory operations, memory summary, final outputs keyed by agent name, completion time, and the final status (`completed`, `failed`, or `needs_review`) plus summary/error text. The serialized run includes `error_status_code` for the route to map when failed.

**Important behavior.** Memory is retained only after a fully successful pipeline, not after a failed run. Failed runs still consume the run usage unit, and partial token usage is included in the token record because the usage block runs after the loop regardless of failure. Agent messages are committed one by one, so a later agent failure does not erase earlier steps.

## 6.7 Request and data lifecycle

![Request data flow](diagrams/d10_request_data_flow.png)

*Figure 6-3. Typical authenticated request flow through middleware, routes, services, database, and external systems. Diagram source: Appendix A, D10.*

1. A browser request leaves Axios with the JSON body (if any) and `Authorization: Bearer <JWT>`.
2. CORS middleware handles browser preflight where needed. FastAPI matches the route under `/api/v1`. For public routes (`/health`, `/auth/register`, `/auth/login`, `/demo/info`, `/demo/login`) no token is required.
3. For protected routes, `get_current_user` reads the Bearer token, decodes and validates signature and expiry, rejects missing/invalid/inactive users, loads the `User`, and (for tokens with a `jti`) checks `revoked_tokens`. The dependency yields a live SQLAlchemy session via `get_db` and closes it when the request ends.
4. Pydantic validates path, query, and body inputs before the route body runs. Selected routes call the in-memory rate limiter keyed by client identity and bucket (`auth`, `demo`, `ai_*`, `media_tts`, `media_stock`, `media_render`).
5. The route enforces ownership for resource IDs before reading or mutation. Services and the orchestrator run inside the request (with async Gemini/Hindsight/Edge TTS/Coverr calls awaited), using the request's database session. The video render route commits `queued` state, starts an in-process asyncio task with its own session factory, and returns `202`; the task later updates `video_projects` progress and status.
6. Database writes commit at defined points. For content generation, the agent run is committed step by step and then the created content rows are committed; for video export, the clip status is committed before an error is raised. This matters for retries: inspect state after any error.
7. The route returns a JSON response. Unhandled exceptions are caught by the global handler, logged without secret values, and returned as `500 {"detail": "An internal server error occurred. Check server logs for details."}` without a stack trace.

**Authorization model.** CreatorOS uses ownership checks, not role-based teams. There is no admin role, organization, or sharing. A resource belonging to another user is returned as `404` (not `403`) where ownership is checked through a user-scoped query. The `/demo/reset` route uses an explicit `403` for a non-demo caller.

**Error model.** Planned errors use `HTTPException` or the custom LLM exception hierarchy (`GeminiServiceError` subclasses carry HTTP status codes such as `401`, `404`, `429`, `502`, `503`, `504`). Some routes map a failed orchestrator run to that code; others pre-check configuration and raise `503`. Validation errors use FastAPI's `422` structure. A `200` response can still carry truthful failure flags for Hindsight operations, invalidate, and demo fallback notes.

## 6.8 Authentication and security architecture

![Authentication lifecycle](diagrams/d03_auth_lifecycle.png)

*Figure 6-4. Registration, sign-in, token use, restore, and logout revocation. Diagram source: Appendix A, D03.*

- Passwords are hashed with bcrypt using 12 rounds, which is intentionally slow against guessing. The plain password is never stored or logged.
- JWTs use HS256 and the configured secret. Claims are `sub` (user ID), `email`, `jti` (UUID), `iat`, and `exp` (default 24 hours). The frontend stores the token in `localStorage`, so any XSS would expose it; this is a documented residual risk in Chapter 12.
- `get_current_user` checks `token_type == "access"`, verifies the signature and expiry, loads the user, rejects inactive users, and checks revocation for tokens that contain `jti`. Tokens issued before the revocation feature lack `jti` and remain valid until expiry.
- Logout inserts `(jti, expires_at)` into `revoked_tokens` if not already present and prunes expired rows. It is not rate-limited. A database failure during revocation is rolled back and swallowed, so logout can report success while the token stays valid until expiry.
- The frontend guards routes in the browser and shows login errors, but the API is the security boundary. Any API caller must present a valid, unrevoked token for protected routes.
- The backend validates the production JWT secret at settings load. The Compose file sets `ENVIRONMENT=production`, so startup fails unless a strong `JWT_SECRET_KEY` is supplied.

Security layers, controls, and gaps are detailed in Chapter 12.

## 6.9 Data architecture overview

CreatorOS has 21 mapped SQLAlchemy tables plus Alembic's `alembic_version` table in SQLite. The entities form four groups:

| Group | Tables | Purpose |
|---|---|---|
| Identity and workspace | `users`, `revoked_tokens`, `subscription_plans`, `creator_profiles`, `creator_preferences`, `social_accounts` | Account, authentication state, plan, creator identity/voice, platform handles |
| Content and planning | `content_ideas`, `content_items`, `content_versions`, `content_feedback`, `content_schedules` | Idea backlog, drafts/posts, version history, learning signals, editorial calendar |
| Operations and analytics | `uploaded_videos`, `video_transcripts`, `video_clips`, `analytics_records`, `agent_runs`, `agent_messages`, `usage_records`, `memory_events` | Video pipeline, CSV-free manual metrics, agent traces, token/run usage, memory audit |
| Audio narration and video production | `generated_audio`, `video_projects` | Edge TTS narration records and MP3 metadata; AI Video Producer draft/render projects, selected clip JSON, progress, and final MP4 metadata |

Every domain row (except shared plans) carries `user_id` with `ON DELETE CASCADE` from `users`, and demo-owned data is deleted with the demo user on reset. JSON lists and objects are stored in SQLAlchemy `JSON` columns for flexible structures such as niches, platforms, transcript segments, agent output, and memory operations. Ownership is enforced in code; the database does not use row-level security. Full columns, constraints, and indexes are in Chapter 8, and entity-relationship diagrams are D08 and D09.

## 6.10 Deployment architecture

CreatorOS supports two execution topologies that were inspected in the repository. The Compose topology could not be started during this documentation session because Docker was unavailable on the host.

### 6.10.1 Local development topology

1. Developer runs the backend with Uvicorn (`uvicorn app.main:app --reload --port 8000`) from `backend/` using a Python virtual environment, usually with SQLite.
2. Developer runs Vite (`npm run dev`) from `frontend/`, served on `http://localhost:5173`. Vite proxies `/api` to `http://localhost:8000`; Axios uses the relative default base `/api/v1`.
3. External services are optional: Gemini key enables real agents and AI scene queries; Groq key and local FFmpeg enable automatic transcription; Hindsight at `http://localhost:8888` enables remote persistent memory; outbound internet enables Edge TTS narration (no key); a Coverr API key enables stock search; local FFmpeg/ffprobe enable clip export, narration duration probing, and final assembly. Without them, the app registers/logs in, manages local workspaces, uses local fallback memory, and offers labelled preview generation and keyword scene fallback.

### 6.10.2 Docker Compose topology

| Compose service | Image or build | Published ports | Persistent storage | Key environment |
|---|---|---|---|---|
| `postgres` | `pgvector/pgvector:pg18` | `5432:5432` (all host interfaces) | Named volume `pg_data` at `/var/lib/postgresql/18/docker` | `POSTGRES_USER`, `POSTGRES_PASSWORD` (fallback `creatoros_pass`), `POSTGRES_DB`; healthcheck `pg_isready` |
| `hindsight` | `ghcr.io/vectorize-io/hindsight:latest` | `127.0.0.1:8888`, `127.0.0.1:9999` | Uses Postgres database with schema `hindsight` | Gemini provider/model/key; depends on healthy Postgres |
| `backend` | Build `./backend` | `8000:8000` (all host interfaces) | Volumes `upload_data` at `/app/uploads`, `clip_data` at `/app/processed_clips` (also holds `audio/` and `assembled/`) | `ENVIRONMENT=production`; Postgres URL via `psycopg`; JWT secret and AI keys from env; `HINDSIGHT_API_URL=http://hindsight:8888`; `COVERR_API_KEY`; `AUDIO_EXPORT_DIR=/app/processed_clips/audio`; `VIDEO_EXPORT_DIR=/app/processed_clips/assembled`; `EDGE_TTS_DEFAULT_VOICE`; CORS includes ports 5173 and 3000 |
| `frontend` | Build `./frontend`; nginx serves static build | `127.0.0.1:3000:80` | None | Depends on backend; nginx proxies `/api/` and serves SPA routes with fallback |

All services restart unless stopped. Backend startup waits for PostgreSQL health. The backend Dockerfile command runs `alembic upgrade head` **before** starting Uvicorn, so Compose applies all three migrations automatically inside the backend container; there is no separate migration service. FastAPI's lifespan then calls `Base.metadata.create_all()` for any missing tables. For local runs outside Docker, run `alembic upgrade head` manually when migrations are needed. The backend image installs FFmpeg (which includes ffprobe) and runs as root by default (no `USER` instruction in `backend/Dockerfile`); see Chapter 12 for the verified controls and gaps. Compose starts in production mode, so `JWT_SECRET_KEY` must be set to a strong value in `.env` or backend startup fails by design.

### 6.10.3 Startup sequence

![Startup sequence](diagrams/d11_startup_sequence.png)

*Figure 6-5. Configuration, database creation, plan seeding, and external readiness checks at startup. Diagram source: Appendix A, D11.*

## 6.11 Cross-cutting concerns

| Concern | Implementation | Architectural limitation |
|---|---|---|
| Logging | `core/logging_utils.py` configures logging and redacts configured secret values from log records; LLM clients log request latency and token counts | Logs go to process output; there is no centralized log shipping or request ID tracing across services |
| Rate limiting | `core/rate_limit.py` in-memory sliding-window limiter (60-second window, timestamp deque per `scope:client_host`) keyed per process/client and bucket. 16 limited routes: `POST /auth/register`, `POST /auth/login`, `POST /demo/login`, `POST /demo/reset`, `POST /content/ideas/generate`, `POST /content/generate`, `POST /content/{id}/regenerate-section`, `POST /memory/before-after-demo`, `POST /video/{id}/analyze`, `POST /analytics/learn`, `POST /agents/orchestrate`, `POST /audio/generate`, `POST /audio/{id}/regenerate` (`media_tts`, 60/min), `GET /stock-videos/search`, `POST /stock-videos/extract-scenes` (`media_stock`, 60/min), and `POST /video-studio/projects/{id}/render` (`media_render`, uses AI limit 30/min) | Not shared across workers/processes; resets on restart; behind nginx all users may share the proxy address bucket. Upload, logout, file streaming, project/audio CRUD, memory tools, feedback, and most CRUD routes are not limited |
| Upload and media safety | Upload extension allowlist, MIME prefix check, UUID stored filenames, resolved-path containment, size limit enforced during chunked read. Narration input bounded by `EDGE_TTS_MAX_CHARS`; Coverr downloads enforce HTTPS host/DNS/redirect/content-type checks and `MAX_STOCK_CLIP_MB` streaming limit. Output paths stay inside export directories | Upload request body is buffered in memory up to the limit before writing; no antivirus/content scanning; external stock clips are trusted only after validation, not content-scanned |
| Prompt safety | All prompts include creator data, untrusted feedback/transcript/topic content, and delimiters; Video transcript is explicitly marked untrusted with time-range constraints | Prompt injection cannot be fully eliminated; output validation/schema checks reduce but do not remove risk; model output can still be wrong or biased |
| Timeouts and retries | Gemini and Groq clients have bounded retries and timeouts (45s defaults); Hindsight client 20s; Edge TTS 45s; Coverr 20s; FFmpeg clip trim 120s; FFmpeg assembly 240s; Axios 45s; nginx proxy 180s | Multi-agent requests can exceed the browser timeout; video assembly is background but not durable across restarts; no resumable job exists |
| Data integrity | Pydantic schemas, DB constraints, ownership filters, source-labelled preview output, data-integrity labels for sample analytics | Plan quotas are not enforced; "monthly" counters are all-time; `published_verified` is not reachable through normal routes |
| Internationalization | Creator language preferences flow into prompts (for example Telugu-English) | UI strings are English only; no locale framework |
| Accessibility | Semantic buttons/labels and keyboard-focusable controls in most pages; no render error boundary | No automated accessibility audit was run; custom toggles and small text sizes need manual review |

<!-- END-ARCH -->
