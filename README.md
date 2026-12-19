# CreatorOS AI

> An AI studio partner for creators and teams that actually remembers how you write, edit, and build.

Most AI tools start every session from scratch. You tell them your tone, correct their hooks, reject the topics you never cover—and tomorrow you have to explain it all over again.

**CreatorOS AI** fixes that. It pairs **Google Gemini** (`gemini-3.1-flash-lite`), **Hindsight** persistent memory, **Edge TTS**, **Coverr**, **Groq Whisper**, and **FFmpeg** into one workspace that picks up on your style, remembers what worked (and what didn't), turns rough ideas into platform-specific drafts, and cuts full event highlight reels from raw footage.

---

## What It Does

- **Creator Memory That Sticks:** Saves your niche, audience notes, preferred pacing, bilingual expressions, and feedback edits inside isolated per-user Hindsight memory banks (`{HINDSIGHT_BANK_ID_PREFIX}_user_{user_id}`). What you tweak in one session guides the next.
- **8-Agent Content Pipeline:** Coordinates specialized agents—Creator Intelligence, Research & Trend, Content Strategy, Script Writer, Platform Adaptation, Brand Voice, Video Intelligence, and Performance Learning—passing typed JSON handoffs from idea to finished draft.
- **Multi-Platform Content Studio:** Builds tailored posts and scripts for YouTube, Instagram, LinkedIn, X, and Facebook. Edit lines inline, regenerate individual sections, keep version snapshots, and flag near-duplicate ideas before posting.
- **Three Video Workflows in One Studio:**
  - **Event Reel Agent:** Drop in raw clips from a hackathon, meetup, or launch (~5–12 videos) alongside optional voiceover recordings, background tracks, and an event logo. FFmpeg extracts keyframes, Groq Whisper transcribes speech (skipping silent clips automatically), and Gemini Vision identifies the strongest moments. From there, `EventDirectorAgent` sequences a story-driven storyboard you can tweak or render directly into `9:16`, `16:9`, or `1:1` H.264/AAC reels with title cards, watermarks, `.srt`/`.ass` subtitles, and four clean audio modes (`narration_only`, `music_only`, `narration_and_music` with ducking, or `silent`).
  - **AI Video Producer:** Turns scripts into voiceovers using Microsoft Edge TTS (`en-US-AriaNeural` and additional voices), fetches stock clips through the Coverr API, and stitches narrated reels together with FFmpeg.
  - **Repurpose Video:** Upload a longer talk or recording, transcribe spoken segments with Groq Whisper (or import timestamped transcripts), pick highlight windows, and export ready-to-post vertical or widescreen clips.
- **Content Calendar & Honest Metrics:** Tracks drafts internally (`planned`, `scheduled_internal`) without faking external auto-publishing, and keeps real database counts clearly separated from labeled `Sample Demo Analytics`.
- **Before & After Proof Mode:** A built-in side-by-side workspace showing how feedback stored during Session 1 visibly improves generated scripts in Session 2.

---

## Docs & Notes

- [Project Technical Documentation](docs/PROJECT_DOCUMENTATION.md) — Architecture, 10 agents, Hindsight memory, Gemini & Whisper integrations, Event Reel & video pipelines, database schema (`25` tables), API surface (`89` operations), security controls, and tests
- [Demo Script & Presentation Guide](docs/DEMO_GUIDE.md) — 5-minute walkthrough and 10-slide hackathon deck outline
- [Third-Party Notices](THIRD_PARTY_NOTICES.md) — Open-source dependencies, FFmpeg, Edge TTS, and Coverr licensing notices

---

## Tech Stack

- **Frontend:** React 19, TypeScript, Vite, Tailwind CSS v4, Framer Motion, Lucide Icons, React Router, Recharts, Axios
- **Backend:** Python 3.11+, FastAPI, Pydantic v2, SQLAlchemy 2.0, Alembic, PostgreSQL (with SQLite for zero-setup local dev)
- **AI & Memory:** Google Gemini (`google-genai` / `gemini-3.1-flash-lite`), Hindsight (`hindsight-client`), Groq (`whisper-large-v3-turbo`), Microsoft `edge-tts`
- **Media Processing:** FFmpeg & FFprobe, Pillow (title cards, logos, watermark badges), Coverr API
- **Testing:** Pytest + Vitest / React Testing Library

---

## Getting Started Locally

### 1. Set Up `.env`

Copy `.env.example` into `.env` at the repository root (and `backend/.env` if running backend commands directly from `backend/`):

```bash
cp .env.example .env
```

Add your keys and database settings:

```env
GEMINI_API_KEY=your_google_gemini_api_key_here
GEMINI_MODEL=gemini-3.1-flash-lite
JWT_SECRET_KEY=replace-with-a-strong-random-secret-at-least-32-chars

# Optional services (enable what you need):
# GROQ_API_KEY=          # Needed for Whisper audio transcription & video repurposing
# COVERR_API_KEY=        # Needed for stock footage search in AI Video Producer
# HINDSIGHT_API_URL=http://localhost:8888

# PostgreSQL (Docker / production) or SQLite (quick local run):
# DATABASE_URL=postgresql+psycopg://creatoros:creatoros_pass@localhost:5432/creatoros
DATABASE_URL=sqlite:///./creatoros_local.db
```

Make sure `ffmpeg` and `ffprobe` are installed and available on your `PATH`.

### 2. Run the Backend (Windows PowerShell)

```powershell
cd D:\Projects\CreatorOS\backend
py -3.11 -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
.\.venv\Scripts\alembic.exe upgrade head
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```

Swagger / OpenAPI docs live at `http://localhost:8000/docs`.

### 3. Run the Frontend

```bash
cd frontend
npm install
npm run dev
```

Visit `http://localhost:5173`.

---

## Docker Compose Setup (Full Stack)

To run PostgreSQL (`pgvector/pgvector:pg18`), Hindsight, the FastAPI backend, and the Nginx frontend together:

```bash
cp .env.example .env
# Fill in GEMINI_API_KEY, JWT_SECRET_KEY, and optional GROQ_API_KEY / COVERR_API_KEY
docker compose up --build -d
docker compose exec backend alembic upgrade head
```

Local ports exposed:
- **App UI:** `http://localhost:3000`
- **API & Docs:** `http://localhost:8000/docs`
- **Hindsight API / UI:** `http://localhost:8888` / `http://localhost:9999`
- **PostgreSQL:** `localhost:5432`

---

## Running Tests & Checks

### Backend (Pytest)

```bash
cd backend
.\.venv\Scripts\pytest.exe -v
```

### Frontend (Typecheck, Build & Vitest)

```bash
cd frontend
npm run build
npm test
```

### Memory vs. Stateless Evaluation

```bash
cd backend
.\.venv\Scripts\python.exe scripts/evaluate_memory_vs_stateless.py
```

---

## Trying the Demo Account

- **Email:** `demo@creatoros.ai`
- **Password:** `DemoCreator123!`
- Or select **"Launch Live Hackathon Demo Account"** on the login page. Whenever you want a clean slate for a walkthrough, hit **"Reset Demo"** from the Dashboard.

---

## Common Issues

| Problem | Quick Fix |
|---|---|
| `GEMINI_API_KEY is not configured` (HTTP 503) | Add a valid Google AI Studio key in `.env` and restart the server, or toggle **"Allow offline preview"** in the UI when checking structural flows. |
| `Configured Gemini model was not found` (HTTP 404) | Set `GEMINI_MODEL=gemini-3.1-flash-lite` or inspect active models via `GET /api/v1/memory/gemini-status`. |
| `Hindsight Server Offline` | Start the Hindsight container (`docker compose up hindsight -d`) or update `HINDSIGHT_API_URL`. CreatorOS keeps working through SQL fallback preferences when Hindsight isn't running. |
| `FFmpeg binary is not installed` | Install FFmpeg locally and ensure it's on your `PATH`, or use the Docker setup. Text-only transcript workflows in Repurpose Video still work without FFmpeg. |
| PostgreSQL refuses connections | Double-check `DATABASE_URL` in `.env`, or leave the default `sqlite:///./creatoros_local.db` enabled for standalone local runs. |

---

## Team & Credits

- **Team:** Hope
- **Project:** CreatorOS AI — Memory-Driven Multi-Agent Studio & Event Reel Producer
- **Third-Party Attributions:** Listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)
