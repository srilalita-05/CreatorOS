# 15. Quick Reference Guide

## 15.1 URLs and ports

| Service | Local URL | Docker Compose URL | Notes |
|---|---|---|---|
| Frontend SPA | `http://localhost:5173` | `http://127.0.0.1:3000` | Vite dev proxy `/api` → `http://localhost:8000`; nginx proxies `/api/` → `backend:8000`. |
| Backend API | `http://localhost:8000/api/v1` | Same host port 8000 | Published on all host interfaces in Compose. |
| Swagger UI | `http://localhost:8000/docs` | `http://localhost:8000/docs` | OpenAPI JSON at `/openapi.json`. |
| Health check | `http://localhost:8000/api/v1/health` | Same | Public. |
| PostgreSQL | `localhost:5432` | `localhost:5432` | SQLite local file by default outside Compose; Postgres in Compose. |
| Hindsight API / UI | `http://127.0.0.1:8888` / `:9999` | Same | Loopback-bound in Compose. |
| Demo account | `demo@creatoros.ai` / `DemoCreator123!` | Same | Public demo credentials; reset requires the demo user token and is rate-limited. |

## 15.2 Common commands

| Task | Command | Where |
|---|---|---|
| Create env file | `cp .env.example .env` then edit | repository root |
| Install backend dependencies | `pip install -r requirements.txt` | `backend/` |
| Apply migrations | `alembic upgrade head` | `backend/` |
| Run backend dev server | `uvicorn app.main:app --reload --port 8000` | `backend/` |
| Run backend tests | `.venv/Scripts/pytest.exe -q` (Git Bash on Windows) or `pytest -q` | `backend/` |
| Evaluate memory vs stateless | `.venv/Scripts/python.exe scripts/evaluate_memory_vs_stateless.py` | `backend/` |
| Install frontend dependencies | `npm install` or `npm ci` | `frontend/` |
| Run frontend dev server | `npm run dev` | `frontend/` |
| Run frontend tests | `npm test` | `frontend/` |
| Build frontend | `npm run build` | `frontend/` |
| Preview build | `npm run preview` | `frontend/` |
| Start full stack | `docker compose up --build -d` | repository root |
| Tail backend logs | `docker compose logs -f backend` | repository root |
| Stop stack | `docker compose down` | repository root |
| Stop and delete volumes | `docker compose down -v` | repository root (destructive) |
| Check health | `curl -s http://localhost:8000/api/v1/health` | any shell |

## 15.3 Environment variables (most important)

| Variable | Default | Notes |
|---|---|---|
| `JWT_SECRET_KEY` | dev placeholder | Required strong 32+ char secret in production; Compose fails startup otherwise. |
| `DATABASE_URL` | SQLite file `backend/creatoros_local.db` | Compose uses `postgresql+psycopg://...`. |
| `GEMINI_API_KEY` / `GEMINI_MODEL` | empty / `gemini-3.1-flash-lite` | Real agents, section regeneration, AI scene queries. |
| `GROQ_API_KEY` / `GROQ_WHISPER_MODEL` | empty / `whisper-large-v3-turbo` | Optional Whisper transcription. |
| `HINDSIGHT_API_URL` / `HINDSIGHT_API_KEY` | `http://localhost:8888` / empty | Persistent memory; app falls back locally if unavailable. |
| `COVERR_API_KEY` | empty | Coverr Stock Videos API key sent as `x-api-key`; missing key makes search return `503`. |
| `COVERR_API_BASE_URL` / `COVERR_TIMEOUT_SECONDS` / `COVERR_CACHE_TTL_SECONDS` | `https://api.coverr.co` / `20.0` / `3600` | Coverr client endpoint, timeout, and search cache TTL (min 60 s). |
| `MAX_STOCK_CLIP_MB` | `80` | Maximum downloaded stock clip size. |
| `EDGE_TTS_MAX_CHARS` / `EDGE_TTS_TIMEOUT_SECONDS` / `EDGE_TTS_DEFAULT_VOICE` | `15000` / `45.0` / `en-US-AriaNeural` | Narration limits/timeouts. `EDGE_TTS_DEFAULT_VOICE` is declared but not read at runtime; UI uses the same hard-coded default. |
| `AUDIO_EXPORT_DIR` / `VIDEO_EXPORT_DIR` | `processed_clips/audio` / `processed_clips/assembled` | MP3 and final MP4 directories; Compose sets `/app/processed_clips/...`. |
| `FFMPEG_PATH` / `FFPROBE_PATH` | `ffmpeg` / `ffprobe` | Executables used for media operations; Windows resolver also searches WinGet FFmpeg folder. |
| `RATE_LIMIT_AUTH_PER_MINUTE` / `RATE_LIMIT_AI_PER_MINUTE` / `RATE_LIMIT_MEDIA_PER_MINUTE` | `30` / `30` / `60` | Local in-memory limiter buckets. |
| `VITE_API_BASE_URL` | `/api/v1` | Frontend build-time base; default works with Vite/nginx proxy. |

## 15.4 Main API groups (71 routes)

| Group | Prefix | Count | Key operations |
|---|---|---:|---|
| Health | `/health` | 1 | Public readiness snapshot (DB, Gemini, Groq, Hindsight, FFmpeg, Edge TTS flag, Coverr flag). |
| Auth | `/auth` | 4 | Register, login, logout (revokes `jti`), current user. |
| Onboarding | `/onboarding` | 2 | Read/save profile, preferences, social accounts; retain onboarding fact. |
| Dashboard | `/dashboard` | 1 | Aggregated profile, ideas, schedule, runs, content, memory, usage, integrations. |
| Memory | `/memory` | 10 | Status/model status, inspect, retain, recall, reflect, curate, clear, before/after proof. |
| Agents | `/agents` | 4 | Catalog/workflows, orchestrate, run history/detail. |
| Content | `/content` | 12 | Ideas generate/list/decide, content generate, library CRUD/detail, section regenerate, feedback, learning history. |
| Audio narration | `/audio` | 7 | Voices, generate, regenerate, list, get, stream/download file, delete. |
| Stock video | `/stock-videos` | 3 | Capabilities, Coverr search, scene extraction. |
| Video repurposing | `/video` | 9 | Capabilities, upload, transcript import, analyze, clip edit/export/download, list/detail. |
| AI Video Producer | `/video-studio` | 8 | Capabilities, projects list/create/get/patch/delete, render, final file. |
| Calendar | `/calendar` | 4 | List, create, update, delete with external-publication guard. |
| Analytics | `/analytics` | 3 | Overview, log real metric, performance learning. |
| Demo | `/demo` | 3 | Info, demo login, demo reset. |
| **Total** | | **71** | Full request/response details are in Chapter 9. |

## 15.5 Key tables (21 mapped)

| Domain | Tables |
|---|---|
| Identity and workspace | `users`, `revoked_tokens`, `subscription_plans`, `creator_profiles`, `creator_preferences`, `social_accounts` |
| Content and planning | `content_ideas`, `content_items`, `content_versions`, `content_feedback`, `content_schedules` |
| Video and media production | `uploaded_videos`, `video_transcripts`, `video_clips`, `generated_audio`, `video_projects` |
| Operations and analytics | `analytics_records`, `agent_runs`, `agent_messages`, `usage_records`, `memory_events` |

SQLite also contains Alembic's `alembic_version` table (22 tables total including it).

## 15.6 Feature-to-screen quick map

| Screen | Main capabilities |
|---|---|
| `/auth` | Sign in, register, launch demo. |
| `/onboarding` | Four-step creator profile/preferences/social setup. |
| `/dashboard` | Status cards, integration flags, usage, recent runs/content/schedule; demo reset. |
| `/studio` | Discover/accept ideas; generate content packages; edit/save/approve; regenerate sections; feedback; compact **Edge TTS Voiceover Studio**; **Produce Video with Stock Footage** button. |
| `/memory` | Status, inspect memories, before/after proof, retain/recall/reflect, invalidate, clear bank. |
| `/agents` | Agent catalog, workflow picker, orchestration, run trace, handoffs. |
| `/video` | **AI Video Producer** tab (default): script/audio, scene suggestions, Coverr search, clip selection, project save, background render, final preview/download, Video Credits. **Repurpose Video** tab (`?tab=repurpose`): upload/import transcript, analyze clips, edit/export/download. |
| `/library` | Search/filter, detail, versions, duplicate warning, reuse suggestion, approve/archive/delete, quick schedule. |
| `/calendar` | Internal weekly/monthly schedule list, add, shift by one day, delete. |
| `/analytics` | Real/sample KPI cards, charts, integrity label, log real metric, performance learning and history. |

## 15.7 New media flow in one line

**Studio script → Edge TTS MP3 → AI Video Producer prefill → Suggest Scenes from Script → Coverr search → select clips → attach narration → Generate Final Video (202 + polling) → preview/download MP4 with Video Credits.**

## 15.8 Where to look first when something fails

1. `GET /api/v1/health` for database and dependency flags.
2. `GET /api/v1/video-studio/capabilities` for FFmpeg, Edge TTS flag, Coverr configured, dimensions/transitions/attribution.
3. `GET /api/v1/video/capabilities` for FFmpeg, Groq Whisper, upload limit.
4. Backend logs (`creatoros.*`) for exceptions and service messages.
5. `video_projects.error_message` / `status` for failed renders; `AgentRun` trace for failed agent work.
6. Chapter 11 for the full error and troubleshooting tables.

<!-- END-QUICK -->
