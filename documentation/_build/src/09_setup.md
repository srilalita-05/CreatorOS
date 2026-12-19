# 10. Setup, Configuration, and Execution Order

This chapter explains how to configure and run CreatorOS AI locally and with Docker Compose. It follows the actual settings, Dockerfiles, Compose file, npm scripts, and README commands inspected in the repository. It does not include any real credential values.

## 10.1 Prerequisites

| Requirement | Needed for | Verified detail |
|---|---|---|
| Python 3.11+ | Backend | Docker image uses `python:3.11-slim`; requirements use modern typing syntax. A local venv was used for tests during documentation. |
| Node.js 22 and npm | Frontend | `frontend/Dockerfile` uses `node:22-alpine`. `package-lock.json` is present, so `npm ci` works in the image. |
| Docker Desktop / Docker Engine with Compose | Full stack with PostgreSQL and Hindsight | Docker was **not running** on the documentation host, so the Compose stack could not be started or verified here. |
| FFmpeg / ffprobe | Local audio extraction, transcription prep, duration probing, clip export, narration duration probing, and final video assembly | The backend Docker image installs `ffmpeg`. FFmpeg was **not on PATH** on the documentation host, so these media operations were not exercised live. |
| Git Bash or a POSIX shell | Commands in this chapter | Commands are shown for Bash; activate scripts for Windows and macOS/Linux are listed separately. |
| Google Chrome | Headless diagram/PDF generation used to build this document | Not required to run CreatorOS itself. |
| Gemini API key | Real AI agent output and section regeneration | Optional for the app to start; preview fallback works without it. |
| Groq API key | Automatic Whisper transcription of uploaded audio | Optional; transcript import works without it. |
| Hindsight server | Persistent semantic memory | Optional; the Compose stack includes a Hindsight service; the app degrades to local fallback facts if unavailable. |
| Outbound internet access to Microsoft Edge TTS | Audio narration (Edge TTS) | No API key is needed, but synthesis and voice listing call Microsoft's online speech service. Not exercised live here. |
| Coverr API key (`COVERR_API_KEY`) | Stock video search | Optional for the app to start; without it search returns `503` and the Video Producer cannot add Coverr clips. Not exercised live here. |

## 10.2 Environment variables

Backend settings load from `backend/.env` first and then the repository-root `.env` (process environment variables override both). The file uses `extra="ignore"`, so keys not declared in `Settings` are silently ignored. Frontend variables are read by Vite from `.env` files inside `frontend/` (or from build arguments) and must start with `VITE_`.

### 10.2.1 Backend settings read by the application

| Variable | Default in code | Purpose |
|---|---|---|
| `APP_NAME` | `CreatorOS AI` | Application title used in FastAPI docs/logs. |
| `ENVIRONMENT` | `development` | Set `production` in Compose. Enables the strong-secret check. |
| `BACKEND_HOST` / `BACKEND_PORT` | `0.0.0.0` / `8000` | Documented server binding settings; Uvicorn is started explicitly on port 8000 in the Docker command. |
| `CORS_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | Comma-separated browser origins allowed by CORS middleware. Compose overrides with ports 5173 and 3000. |
| `JWT_SECRET_KEY` | dev-only placeholder | HS256 signing secret. Production requires at least 32 characters and a non-default value. **Set this in Compose.** |
| `JWT_ALGORITHM` | `HS256` | JWT signing algorithm. |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `1440` | Token lifetime (24 hours). |
| `DATABASE_URL` | SQLite file `backend/creatoros_local.db` | SQLAlchemy URL. Compose sets `postgresql+psycopg://...@postgres:5432/...`. |
| `GEMINI_API_KEY` | empty | Google Gemini key. Missing key disables real generation unless fallback is allowed. |
| `GEMINI_MODEL` | `gemini-3.1-flash-lite` | Model name checked against `models.list()` and used for structured generation. |
| `GEMINI_TIMEOUT_SECONDS` / `GEMINI_MAX_RETRIES` | `45.0` / `2` | Gemini call timeout and retry count. |
| `GROQ_API_KEY` | empty | Groq key for Whisper transcription. |
| `GROQ_MODEL` | `openai/gpt-oss-120b` | Checked by `/memory/groq-status`; not used for Whisper. |
| `GROQ_WHISPER_MODEL` | `whisper-large-v3-turbo` | Whisper model used by video upload transcription. |
| `GROQ_TIMEOUT_SECONDS` / `GROQ_MAX_RETRIES` | `45.0` / `2` | Groq call timeout and retry count. |
| `HINDSIGHT_API_URL` | `http://localhost:8888` | Hindsight server URL. Compose sets `http://hindsight:8888`. |
| `HINDSIGHT_API_KEY` | empty | Hindsight API key, sent when configured. |
| `HINDSIGHT_BANK_ID_PREFIX` | `creatoros` | Prefix for `{prefix}_user_{id}` bank IDs. |
| `HINDSIGHT_TIMEOUT_SECONDS` | `20.0` | Timeout for Hindsight requests. |
| `MAX_UPLOAD_MB` | `100` | Maximum upload size in megabytes. nginx also allows up to 100 MB. |
| `UPLOAD_DIR` | `backend/uploads` | Directory for uploaded media. Compose mounts `/app/uploads`. |
| `CLIP_EXPORT_DIR` | `backend/processed_clips` | Directory for exported clips. Compose mounts `/app/processed_clips`. |
| `FFMPEG_PATH` | `ffmpeg` | FFmpeg executable name or path checked and invoked by the video service. On Windows, if not found, the dashboard resolver also looks in the WinGet `Gyan.FFmpeg*` package folder. |
| `FFPROBE_PATH` | `ffprobe` | ffprobe executable name or path; if not found, its sibling next to the resolved FFmpeg binary is used. |
| `AUDIO_EXPORT_DIR` | `backend/processed_clips/audio` | Directory for generated Edge TTS MP3 files; Compose sets `/app/processed_clips/audio`. |
| `VIDEO_EXPORT_DIR` | `backend/processed_clips/assembled` | Directory for assembled final MP4 files; Compose sets `/app/processed_clips/assembled`. |
| `EDGE_TTS_DEFAULT_VOICE` | `en-US-AriaNeural` | Declared in settings and passed by Compose, but current voice listing and synthesis code do not read it; the frontend defaults to `en-US-AriaNeural`. |
| `EDGE_TTS_MAX_CHARS` | `15000` | Maximum narration text length accepted by the TTS service. |
| `EDGE_TTS_TIMEOUT_SECONDS` | `45.0` | Timeout for Edge TTS voice listing and synthesis. |
| `COVERR_API_KEY` | empty | Coverr Stock Videos API key, sent in the `x-api-key` header. Missing key makes stock search return `503` with an explicit message. Compose passes it through. |
| `COVERR_API_BASE_URL` | `https://api.coverr.co` | Coverr API base URL; the client calls `/videos` and `/videos/{id}/stats/downloads`. |
| `COVERR_TIMEOUT_SECONDS` | `20.0` | Coverr API request timeout. |
| `COVERR_CACHE_TTL_SECONDS` | `3600` | Search-result cache TTL (minimum 60 seconds; up to 200 cache entries per backend process). |
| `MAX_STOCK_CLIP_MB` | `80` | Maximum size for a downloaded stock clip. |
| `RATE_LIMIT_AUTH_PER_MINUTE` / `RATE_LIMIT_AI_PER_MINUTE` / `RATE_LIMIT_MEDIA_PER_MINUTE` | `30` / `30` / `60` | Limits for auth/demo, AI/render, and media (TTS/stock) buckets (sliding 60-second window). |

### 10.2.2 Frontend setting

| Variable | Default | Purpose |
|---|---|---|
| `VITE_API_BASE_URL` | `/api/v1` when unset | Axios and video download base URL. With the default, Vite's dev proxy and nginx's `/api/` proxy forward requests to the backend. Set only when the API is served from a different base. |

### 10.2.3 Names in `.env.example` not used by current code

After commit `5ecfd74`, the media names previously listed as unused (`AUDIO_EXPORT_DIR`, `VIDEO_EXPORT_DIR`, `FFPROBE_PATH`, `EDGE_TTS_DEFAULT_VOICE`, `EDGE_TTS_MAX_CHARS`, `COVERR_API_KEY`, `MAX_STOCK_CLIP_MB`) are declared in `Settings`, and `requirements.txt` now includes `edge-tts`, which the audio routes use. `EDGE_TTS_DEFAULT_VOICE` is the only declared name that current runtime code does not actually read; it has no effect beyond the frontend's matching hard-coded default. The variables `COVERR_API_BASE_URL`, `COVERR_TIMEOUT_SECONDS`, `COVERR_CACHE_TTL_SECONDS`, `EDGE_TTS_TIMEOUT_SECONDS`, and `RATE_LIMIT_MEDIA_PER_MINUTE` exist in `Settings` with defaults but are not listed in `.env.example` or passed by Compose. `VITE_API_BASE_URL` is frontend-only and not read by backend settings.

### 10.2.4 Compose-specific variables

`docker-compose.yml` interpolates `POSTGRES_USER`, `POSTGRES_PASSWORD`, and `POSTGRES_DB` (with demo fallbacks `creatoros`, `creatoros_pass`, `creatoros`), plus `JWT_SECRET_KEY`, `GEMINI_API_KEY`, `GEMINI_MODEL`, `GROQ_API_KEY`, `GROQ_MODEL`, `GROQ_WHISPER_MODEL`, `HINDSIGHT_API_KEY`, `HINDSIGHT_BANK_ID_PREFIX`, `COVERR_API_KEY`, and `EDGE_TTS_DEFAULT_VOICE`. For the backend service it also hard-codes `AUDIO_EXPORT_DIR=/app/processed_clips/audio` and `VIDEO_EXPORT_DIR=/app/processed_clips/assembled`; it does not pass `MAX_STOCK_CLIP_MB`, `FFMPEG_PATH`, `FFPROBE_PATH`, Coverr base URL/timeout/cache, Edge TTS timeout, or media rate limit (all use code defaults). Put root values in a root `.env` file. Because the backend container runs with `ENVIRONMENT=production`, a missing or weak `JWT_SECRET_KEY` makes the backend fail at startup by design. Use a random value of at least 32 characters.

**Credential handling.** Never commit `.env` files or paste real keys into logs, screenshots, or documentation. The repository has no `.dockerignore`; `COPY . .` in the backend image can copy a `backend/.env` file into the image layer if one exists. Prefer a root `.env` and keep credentials out of the build context.

## 10.3 Local development setup

Run these steps from the repository root in Bash. Use a separate terminal for backend and frontend.

### 10.3.1 Step 1 — create and configure the environment file

```bash
cp .env.example .env
```

Edit `.env` and set at least a strong `JWT_SECRET_KEY` (32+ characters). Set `GEMINI_API_KEY` for real generation, `GROQ_API_KEY` for Whisper, `HINDSIGHT_API_URL`/`HINDSIGHT_API_KEY` for persistent memory, and `COVERR_API_KEY` for stock video search. Edge TTS narration uses Microsoft's online service without a key but needs outbound internet access. For SQLite local development, leave `DATABASE_URL` unset or set `DATABASE_URL=sqlite:///./creatoros_local.db`. Do not commit `.env`.

### 10.3.2 Step 2 — start the backend

```bash
cd backend
python -m venv .venv
source .venv/Scripts/activate        # Windows Git Bash
# source .venv/bin/activate          # macOS / Linux
pip install -r requirements.txt
cp ../.env .env                      # optional: backend/.env takes precedence; root .env also works
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

On Windows PowerShell/CMD, the virtualenv activation is `.venv\Scripts\activate` and README shows `.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000`. `alembic upgrade head` applies the three migrations (`4fa6bb0bdfd2` initial schema, `9c1f2a7b3d4e` revoked tokens, and `b4d2e8a1c7f0` audio and video projects). If the database is fresh and you prefer, the FastAPI lifespan also calls `Base.metadata.create_all()`; however, `create_all` does not alter existing tables, so use Alembic for schema changes. The backend settings loader checks `backend/.env` first and then the repository-root `.env`.

Expected startup log: `CreatorOS AI backend initialized (development)`. The lifespan creates `uploads/`, `processed_clips/`, `processed_clips/audio`, and `processed_clips/assembled`, and seeds the three plans.

Verify the API:

```bash
curl -s http://localhost:8000/api/v1/health
```

Expected: JSON with `database_connected: true`, `status: "ok"`, model/integration flags, `ffmpeg_available` matching whether FFmpeg is on PATH, `edge_tts_available: true` (a static flag), and `coverr_configured` matching whether `COVERR_API_KEY` is non-empty. Swagger UI is at `http://localhost:8000/docs`; OpenAPI JSON at `http://localhost:8000/openapi.json`.

### 10.3.3 Step 3 — start the frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Vite proxies `/api` to `http://localhost:8000`, and Axios uses the relative base `/api/v1`, so no frontend environment variable is required. Do not open the built `index.html` from the filesystem; use the dev server or nginx.

### 10.3.4 Step 4 — optional services for local development

The app starts without Gemini, Groq, Hindsight, FFmpeg, or a Coverr key:

- **Gemini:** add `GEMINI_API_KEY` to `.env` and restart the backend. Check `GET /api/v1/memory/gemini-status`. Without a key, agent endpoints return `503` unless `allow_preview_fallback=true`.
- **Groq Whisper:** add `GROQ_API_KEY`; upload transcription then works if FFmpeg is available. Without FFmpeg or key, use transcript import.
- **Hindsight:** start a compatible Hindsight server (the Compose service is the repository-provided option) and set `HINDSIGHT_API_URL`. The app works without it using local fallback memory.
- **FFmpeg:** install FFmpeg and ensure `ffmpeg` and `ffprobe` are on PATH, or set `FFMPEG_PATH`/`FFPROBE_PATH` to the executables. The backend Docker image already includes them. FFmpeg is needed for video audio extraction, clip export, narration duration probing fallback, and final MP4 assembly.
- **Coverr stock video:** add `COVERR_API_KEY` to `.env` and restart the backend. Check `GET /api/v1/stock-videos/capabilities` or the Video Producer capability banner. Without the key, search returns `503`.
- **Edge TTS narration:** no API key is required, but the backend host must reach Microsoft's Edge TTS service. If voice listing or synthesis fails with `502`/`503`/`504`, check outbound connectivity/proxy settings.

## 10.4 Docker Compose setup

Run from the repository root:

```bash
# create/edit .env with POSTGRES_PASSWORD, JWT_SECRET_KEY, GEMINI_API_KEY, GROQ_API_KEY,
# HINDSIGHT_API_KEY, COVERR_API_KEY, and optional model/voice overrides
docker compose up --build
```

Startup order inside Compose:

1. `postgres` starts with `pgvector/pgvector:pg18`, a named volume `pg_data`, and a healthcheck (`pg_isready`).
2. `hindsight` waits for Postgres to be healthy, then starts with its own internal schema `hindsight`, using `GEMINI_API_KEY`/`GEMINI_MODEL` as its LLM configuration.
3. `backend` waits for Postgres to be healthy, builds `backend/` (installing FFmpeg and Python requirements), runs `alembic upgrade head`, and starts Uvicorn on port 8000. It does not wait for Hindsight. Compose passes `COVERR_API_KEY` and sets the audio/video export directories under the shared `clip_data` volume (`/app/processed_clips`).
4. `frontend` builds the SPA with Node 22, then serves it with nginx and proxies `/api/` to `backend:8000`.

| Service | URL from host | Notes |
|---|---|---|
| Frontend | `http://127.0.0.1:3000` | nginx published only on loopback; SPA fallback to `index.html` |
| Backend API / docs | `http://localhost:8000/api/v1`, `http://localhost:8000/docs` | Published as `8000:8000` on all host interfaces |
| PostgreSQL | `localhost:5432` | Published as `5432:5432` on all host interfaces |
| Hindsight | `http://127.0.0.1:8888` (API), `127.0.0.1:9999` | Bound to loopback only |

First check: open the frontend, click **Launch Live Hackathon Demo Account**, and confirm the dashboard loads. Root `.env` values are read by Compose; `ENVIRONMENT=production` is forced inside the backend container, so a weak or empty `JWT_SECRET_KEY` causes an intentional startup failure.

**Data persistence and removal.** `docker compose down` stops containers and keeps the named volumes (`pg_data`, `upload_data`, `clip_data`). `docker compose down -v` also deletes those volumes (database, uploads, exported clips, narration MP3s, and assembled videos). That is destructive; use it only when a clean slate is intended. Hindsight's data lives in the same Postgres instance.

**Not verified here.** The Compose stack could not be started because Docker was unavailable on the documentation host. The service wiring above comes from `docker-compose.yml`, both Dockerfiles, `nginx.conf`, and `vite.config.ts`; it was not observed running.

## 10.5 Correct execution order for a first-time use

![Startup sequence](diagrams/d11_startup_sequence.png)

*Figure 10-1. Startup order from configuration to a running frontend. Diagram source: Appendix A, D11.*

Follow this order for a manual full-stack setup:

1. Install Python, Node, and (for Docker) Docker Compose.
2. Create `.env` with a strong JWT secret and any optional AI/service keys.
3. Start PostgreSQL (Compose) or use SQLite locally.
4. Apply migrations with `alembic upgrade head` (automatic inside the backend container).
5. Start the FastAPI backend; wait for startup log, plan seeding, and `/health` success.
6. Start Hindsight (optional; if started after the backend, refresh status on the Memory page).
7. Start Vite (or nginx via Compose).
8. Open the frontend, sign in/register, or launch the demo workspace.
9. Complete onboarding before using agents for real work.
10. Optionally configure Gemini, Groq, Coverr, and FFmpeg, then verify capabilities.

At runtime, the typical creator sequence is: register/demo → onboarding → discover ideas → generate content → edit/approve → give feedback → reuse from Library → schedule internally → optionally generate narration and assemble a stock-footage video in the AI Video Producer → optionally upload/import video and analyze/edit/export clips in Repurpose Video → log real metrics → run Performance Learning.

## 10.6 Run tests and build checks

These commands were executed during this documentation project:

```bash
# Backend (from backend/ with its virtualenv active)
pytest -q
# On Windows Git Bash, the verified form was:
# .venv/Scripts/pytest.exe -q

# Frontend (from frontend/)
npm test
npm run build
```

**Observed results during documentation:** at the earlier `5ecfd74` code state, backend `pytest -q` → **20 passed** (64.49s); at the final current working-tree state, backend `pytest -q` → **29 passed** (82.39s), frontend `npm test` → **3 test files, 7 tests passed**; `npm run build` → succeeded with a Vite warning that some chunks exceed 500 kB. Tests use dependency overrides and mocks for external services; they do not prove live Gemini, Groq, Hindsight, Edge TTS, Coverr, or real FFmpeg export/assembly behavior. Docker Compose and FFmpeg operations were not run on the documentation host.

## 10.7 Quick command reference

| Task | Command | Where |
|---|---|---|
| Install backend dependencies | `pip install -r requirements.txt` | `backend/` |
| Apply migrations | `alembic upgrade head` | `backend/` |
| Run backend dev server | `uvicorn app.main:app --reload --port 8000` | `backend/` |
| Run backend tests | `pytest -q` | `backend/` |
| Install frontend dependencies | `npm install` (or `npm ci`) | `frontend/` |
| Run frontend dev server | `npm run dev` | `frontend/` |
| Build frontend | `npm run build` | `frontend/` |
| Run frontend tests | `npm test` | `frontend/` |
| Preview production build | `npm run preview` | `frontend/` |
| Start full stack | `docker compose up --build` | repository root |
| Stop without deleting data | `docker compose down` | repository root |
| Stop and delete volumes | `docker compose down -v` | repository root |
| Health check | `curl -s http://localhost:8000/api/v1/health` | any shell |
| API docs | open `http://localhost:8000/docs` | browser |

## 10.8 Configuration failure notes

- **Backend exits at import time in production mode** when `JWT_SECRET_KEY` is missing, under 32 characters, or a known weak default. Set a strong secret in the Compose environment or root `.env`.
- **Frontend requests return 404 or CORS errors:** confirm the Vite/nginx proxy is active and the backend is running on port 8000. If using a separate API origin via `VITE_API_BASE_URL`, add that origin to `CORS_ORIGINS` and the nginx CSP `connect-src`.
- **`413` upload:** file exceeds `MAX_UPLOAD_MB` (100 MB default) or nginx's `client_max_body_size`. Both must be large enough.
- **`alembic` cannot find the database:** confirm `DATABASE_URL` uses a supported driver. Compose uses `postgresql+psycopg://`, and `psycopg[binary]` is in requirements.
- **Stock search returns `503`:** `COVERR_API_KEY` is missing in the backend environment (Compose reads it from the root `.env`). Add the key and restart. `502` can mean Coverr rejected the key or returned an upstream error; `429` means Coverr or the local media limiter rejected the request; `504` is a Coverr timeout; `400` can mean Coverr rejected the search parameters or the provider name is unknown.
- **Narration generation fails with `502`/`504`:** Edge TTS is an online service with no local key; check backend outbound internet access. An invalid voice or rate returns `400`, and empty text returns `400`.
- **Final video render returns `422`:** FFmpeg is not available to the backend; install FFmpeg or use the Docker image. A `400` on render means audio is missing/not ready or no clips are selected.
- **Generated `.env` files inside Docker images:** because no `.dockerignore` exists, `backend/.env` would be copied by `COPY . .`. Keep secrets only in a root `.env` used for interpolation, or add a `.dockerignore`.
- **Port conflicts:** host ports 3000 (frontend), 8000 (backend), 5432 (Postgres), and loopback ports 8888/9999 (Hindsight) must be free. Change host mappings in Compose if needed, not just container settings.

<!-- END-SETUP -->
