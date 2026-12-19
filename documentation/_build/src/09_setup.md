# 10. Setup, Configuration, and Execution Order

This chapter explains how to configure and run CreatorOS AI locally and with Docker Compose. It follows the actual settings, Dockerfiles, Compose file, npm scripts, and README commands inspected in the repository. It does not include any real credential values.

## 10.1 Prerequisites

| Requirement | Needed for | Verified detail |
|---|---|---|
| Python 3.11+ | Backend | Docker image uses `python:3.11-slim`; requirements use modern typing syntax. A local venv was used for tests during documentation. |
| Node.js 22 and npm | Frontend | `frontend/Dockerfile` uses `node:22-alpine`. `package-lock.json` is present, so `npm ci` works in the image. |
| Docker Desktop / Docker Engine with Compose | Full stack with PostgreSQL and Hindsight | Docker was **not running** on the documentation host, so the Compose stack could not be started or verified here. |
| FFmpeg / ffprobe | Local audio extraction, duration probing, and clip export | The backend Docker image installs `ffmpeg`. FFmpeg was **not on PATH** on the documentation host. |
| Git Bash or a POSIX shell | Commands in this chapter | Commands are shown for Bash; activate scripts for Windows and macOS/Linux are listed separately. |
| Google Chrome | Headless diagram/PDF generation used to build this document | Not required to run CreatorOS itself. |
| Gemini API key | Real AI agent output and section regeneration | Optional for the app to start; preview fallback works without it. |
| Groq API key | Automatic Whisper transcription of uploaded audio | Optional; transcript import works without it. |
| Hindsight server | Persistent semantic memory | Optional; the Compose stack includes a Hindsight service; the app degrades to local fallback facts if unavailable. |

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
| `FFMPEG_PATH` | `ffmpeg` | FFmpeg executable name or path checked and invoked by the video service. |
| `RATE_LIMIT_AUTH_PER_MINUTE` / `RATE_LIMIT_AI_PER_MINUTE` | `30` / `30` | Limits for auth/demo and AI buckets (sliding 60-second window). |

### 10.2.2 Frontend setting

| Variable | Default | Purpose |
|---|---|---|
| `VITE_API_BASE_URL` | `/api/v1` when unset | Axios and video download base URL. With the default, Vite's dev proxy and nginx's `/api/` proxy forward requests to the backend. Set only when the API is served from a different base. |

### 10.2.3 Names in `.env.example` not used by current code

`.env.example` also lists `AUDIO_EXPORT_DIR`, `VIDEO_EXPORT_DIR`, `FFPROBE_PATH`, `EDGE_TTS_DEFAULT_VOICE`, `EDGE_TTS_MAX_CHARS`, `PEXELS_API_KEY`, and `MAX_STOCK_CLIP_MB`. These are not declared in `Settings` and are ignored by the backend; no current code path uses them. `requirements.txt` includes `edge-tts`, but no active route calls it. Do not assume that setting these variables changes behavior.

### 10.2.4 Compose-specific variables

`docker-compose.yml` interpolates `POSTGRES_USER`, `POSTGRES_PASSWORD`, and `POSTGRES_DB` (with demo fallbacks `creatoros`, `creatoros_pass`, `creatoros`), plus `JWT_SECRET_KEY`, `GEMINI_API_KEY`, `GEMINI_MODEL`, `GROQ_API_KEY`, `GROQ_MODEL`, `GROQ_WHISPER_MODEL`, `HINDSIGHT_API_KEY`, and `HINDSIGHT_BANK_ID_PREFIX`. Put these in a root `.env` file. Because the backend container runs with `ENVIRONMENT=production`, a missing or weak `JWT_SECRET_KEY` makes the backend fail at startup by design. Use a random value of at least 32 characters.

**Credential handling.** Never commit `.env` files or paste real keys into logs, screenshots, or documentation. The repository has no `.dockerignore`; `COPY . .` in the backend image can copy a `backend/.env` file into the image layer if one exists. Prefer a root `.env` and keep credentials out of the build context.

## 10.3 Local development setup

Run these steps from the repository root in Bash. Use a separate terminal for backend and frontend.

### 10.3.1 Step 1 — create and configure the environment file

```bash
cp .env.example .env
```

Edit `.env` and set at least a strong `JWT_SECRET_KEY` (32+ characters). Set `GEMINI_API_KEY` for real generation, `GROQ_API_KEY` for Whisper, and `HINDSIGHT_API_URL`/`HINDSIGHT_API_KEY` for persistent memory. For SQLite local development, leave `DATABASE_URL` unset or set `DATABASE_URL=sqlite:///./creatoros_local.db`. Do not commit `.env`.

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

On Windows PowerShell/CMD, the virtualenv activation is `.venv\Scripts\activate` and README shows `.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000`. `alembic upgrade head` applies the two migrations (`4fa6bb0bdfd2` initial schema and `9c1f2a7b3d4e` revoked tokens). If the database is fresh and you prefer, the FastAPI lifespan also calls `Base.metadata.create_all()`; however, `create_all` does not alter existing tables, so use Alembic for schema changes. The backend settings loader checks `backend/.env` first and then the repository-root `.env`.

Expected startup log: `CreatorOS AI backend initialized (development)`. The lifespan creates `uploads/` and `processed_clips/` and seeds the three plans.

Verify the API:

```bash
curl -s http://localhost:8000/api/v1/health
```

Expected: JSON with `database_connected: true`, `status: "ok"`, model/integration flags, and `ffmpeg_available` matching whether FFmpeg is on PATH. Swagger UI is at `http://localhost:8000/docs`; OpenAPI JSON at `http://localhost:8000/openapi.json`.

### 10.3.3 Step 3 — start the frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Vite proxies `/api` to `http://localhost:8000`, and Axios uses the relative base `/api/v1`, so no frontend environment variable is required. Do not open the built `index.html` from the filesystem; use the dev server or nginx.

### 10.3.4 Step 4 — optional services for local development

The app starts without Gemini, Groq, Hindsight, or FFmpeg:

- **Gemini:** add `GEMINI_API_KEY` to `.env` and restart the backend. Check `GET /api/v1/memory/gemini-status`. Without a key, agent endpoints return `503` unless `allow_preview_fallback=true`.
- **Groq Whisper:** add `GROQ_API_KEY`; upload transcription then works if FFmpeg is available. Without FFmpeg or key, use transcript import.
- **Hindsight:** start a compatible Hindsight server (the Compose service is the repository-provided option) and set `HINDSIGHT_API_URL`. The app works without it using local fallback memory.
- **FFmpeg:** install FFmpeg and ensure `ffmpeg` is on PATH, or set `FFMPEG_PATH` to its executable. The backend Docker image already includes it.

## 10.4 Docker Compose setup

Run from the repository root:

```bash
# create/edit .env with POSTGRES_PASSWORD, JWT_SECRET_KEY, GEMINI_API_KEY, GROQ_API_KEY, 
# HINDSIGHT_API_KEY and optional model overrides
docker compose up --build
```

Startup order inside Compose:

1. `postgres` starts with `pgvector/pgvector:pg18`, a named volume `pg_data`, and a healthcheck (`pg_isready`).
2. `hindsight` waits for Postgres to be healthy, then starts with its own internal schema `hindsight`, using `GEMINI_API_KEY`/`GEMINI_MODEL` as its LLM configuration.
3. `backend` waits for Postgres to be healthy, builds `backend/` (installing FFmpeg and Python requirements), runs `alembic upgrade head`, and starts Uvicorn on port 8000. It does not wait for Hindsight.
4. `frontend` builds the SPA with Node 22, then serves it with nginx and proxies `/api/` to `backend:8000`.

| Service | URL from host | Notes |
|---|---|---|
| Frontend | `http://127.0.0.1:3000` | nginx published only on loopback; SPA fallback to `index.html` |
| Backend API / docs | `http://localhost:8000/api/v1`, `http://localhost:8000/docs` | Published as `8000:8000` on all host interfaces |
| PostgreSQL | `localhost:5432` | Published as `5432:5432` on all host interfaces |
| Hindsight | `http://127.0.0.1:8888` (API), `127.0.0.1:9999` | Bound to loopback only |

First check: open the frontend, click **Launch Live Hackathon Demo Account**, and confirm the dashboard loads. Root `.env` values are read by Compose; `ENVIRONMENT=production` is forced inside the backend container, so a weak or empty `JWT_SECRET_KEY` causes an intentional startup failure.

**Data persistence and removal.** `docker compose down` stops containers and keeps the named volumes (`pg_data`, `upload_data`, `clip_data`). `docker compose down -v` also deletes those volumes (database, uploads, exported clips). That is destructive; use it only when a clean slate is intended. Hindsight's data lives in the same Postgres instance.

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
10. Optionally configure Gemini, Groq, and FFmpeg, then verify capabilities.

At runtime, the typical creator sequence is: register/demo → onboarding → discover ideas → generate content → edit/approve → give feedback → reuse from Library → schedule internally → optionally upload/import video → analyze/edit/export clips → log real metrics → run Performance Learning.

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

**Observed results during documentation:** backend `pytest -q` → **20 passed** (64.49s); frontend `npm test` → **2 test files, 4 tests passed**; `npm run build` → succeeded with a Vite warning that some chunks exceed 500 kB. Tests use dependency overrides and mocks for external services; they do not prove live Gemini, Groq, Hindsight, or real FFmpeg export behavior. Docker Compose and FFmpeg export were not run on the documentation host.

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
- **Generated `.env` files inside Docker images:** because no `.dockerignore` exists, `backend/.env` would be copied by `COPY . .`. Keep secrets only in a root `.env` used for interpolation, or add a `.dockerignore`.
- **Port conflicts:** host ports 3000 (frontend), 8000 (backend), 5432 (Postgres), and loopback ports 8888/9999 (Hindsight) must be free. Change host mappings in Compose if needed, not just container settings.

<!-- END-SETUP -->
