# CreatorOS AI

> **Tagline:** Your AI creator partner that learns and grows with you.

CreatorOS AI is a memory-powered, multi-agent autonomous operating system for content creators. Built around **Groq LLM & Whisper APIs** and **Hindsight persistent memory**, CreatorOS AI remembers a creator's niche, audience, tone, bilingual style, rejected topics, and feedback lessons across sessions—turning one idea into platform-native content packages, extracting timestamped video clip opportunities, managing drafts and schedules, and continuously adapting via a transparent learning loop.

---

## Key Capabilities

- **Persistent Per-Creator Memory (Hindsight):** Isolated memory banks (`{HINDSIGHT_BANK_ID_PREFIX}_user_{user_id}`) using official `hindsight-client` (`retain`, `recall`, `reflect`, `list_memories`, `update_memory`, `clear_bank_memories`).
- **Centralized Groq Inference & Whisper Audio:** Uses `groq` Python SDK (`AsyncGroq`) with runtime model validation (`models.list()`), JSON-schema structured outputs, bounded retries, latency/token logging, and `whisper-large-v3-turbo` transcription.
- **8-Agent Autonomous Orchestrator:** State-machine workflow (`pending` → `running` → `completed` / `failed` / `needs_review`) coordinating Creator Intelligence, Research & Trend, Content Strategy, Script Writer, Platform Adaptation, Brand Voice, Video Intelligence, and Performance Learning agents via structured JSON handoffs.
- **AI Content Studio & Cross-Platform Adaptation:** Generates distinct formats for YouTube, Instagram, LinkedIn, X, and Facebook with inline editing, section regeneration, version history, duplicate warnings, and feedback learning.
- **Video Intelligence Studio:** Validates uploads, extracts audio with FFmpeg + transcribes via Groq Whisper when configured, provides a full timestamped transcript import workflow when FFmpeg/Whisper is absent, enforces transcript-grounded timestamps, and enables clip boundary editing + FFmpeg clip export.
- **Smart Calendar & Honest Analytics:** Distinguishes internal planning (`planned`, `scheduled_internal`) from external publication, and explicitly labels `Sample Demo Analytics` vs real database metrics.
- **Live Before & After Memory Proof + Demo Workspace:** Interactive demonstration proving how feedback retained in Session 1 reshapes Session 2 outputs, plus one-click Demo Creator login & reset.

---

## Architecture & Documentation

- [System Architecture](ARCHITECTURE.md)
- [Multi-Agent Workflow Specification](AGENT_WORKFLOW.md)
- [Hindsight Memory Architecture](HINDSIGHT_MEMORY_DESIGN.md)
- [Groq Integration Architecture](GROQ_INTEGRATION.md)
- [5-Minute Hackathon Demo Script](DEMO_SCRIPT.md)
- [10-Slide Judging Presentation Outline](docs/PRESENTATION_OUTLINE.md)
- [Test & Evaluation Report](TEST_REPORT.md)
- [Third-Party Notices](THIRD_PARTY_NOTICES.md)

---

## Tech Stack

- **Frontend:** React 19, TypeScript, Vite, Tailwind CSS v4, Framer Motion, Lucide Icons, React Router, Recharts, Axios
- **Backend:** Python 3.11+, FastAPI, Pydantic v2, SQLAlchemy 2.0, Alembic, PostgreSQL (with SQLite local fallback)
- **AI & Memory:** Groq SDK (`groq`), Hindsight SDK (`hindsight-client`)
- **Video:** FFmpeg + Groq Whisper (`whisper-large-v3-turbo`) + timestamped transcript fallback
- **Testing:** Pytest + Vitest / React Testing Library

---

## Quick Start (Local Development)

### 1. Configure Environment Variables

Copy `.env.example` to `.env` at the project root (and optionally `backend/.env`):

```bash
cp .env.example .env
```

Fill in your credentials in `.env`:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
GROQ_WHISPER_MODEL=whisper-large-v3-turbo

HINDSIGHT_API_URL=http://localhost:8888
HINDSIGHT_API_KEY=
HINDSIGHT_BANK_ID_PREFIX=creatoros

# PostgreSQL (recommended) or local SQLite fallback:
# DATABASE_URL=postgresql+psycopg://creatoros:creatoros_pass@localhost:5432/creatoros
DATABASE_URL=sqlite:///./creatoros_local.db
```

### 2. Start Backend & Run Database Migrations

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

Interactive API docs are available at `http://localhost:8000/docs`.

### 3. Start Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

---

## Full-Stack Startup with Docker Compose (PostgreSQL + Hindsight + Backend + Frontend)

```bash
cp .env.example .env
# Set GROQ_API_KEY and a strong JWT_SECRET_KEY in .env
docker compose up --build -d
```

Services exposed:
- Frontend UI: `http://localhost:3000`
- Backend FastAPI + OpenAPI docs: `http://localhost:8000/docs`
- Hindsight API: `http://localhost:8888`
- Hindsight Control Plane UI: `http://localhost:9999`
- PostgreSQL (`pgvector/pgvector:pg18`): `localhost:5432`

---

## Running Automated Tests & Evaluation

### Backend Tests (Pytest)

```bash
cd backend
.venv\Scripts\pytest.exe -v
```

### Frontend Build & Tests (Vitest)

```bash
cd frontend
npm run build
npm test
```

### Stateless vs. Memory-Enabled Evaluation

```bash
cd backend
.venv\Scripts\python.exe scripts/evaluate_memory_vs_stateless.py
```

---

## Demo Account Credentials

- **Email:** `demo@creatoros.ai`
- **Password:** `DemoCreator123!`
- Or click **"Launch Live Hackathon Demo Account"** on the login screen. Use **"Reset Demo"** on the Dashboard to restore clean sample state before a judging session.

---

## Troubleshooting

| Issue | Resolution |
|---|---|
| `GROQ_API_KEY is not configured` (HTTP 503) | Add a valid `GROQ_API_KEY` to `.env` and restart the backend, or enable the UI's *"Allow offline preview"* checkbox for structural testing. |
| `Hindsight Server Offline` | Start Hindsight via `docker compose up hindsight -d` (port `8888`) or point `HINDSIGHT_API_URL` to your Hindsight Cloud endpoint. CreatorOS stays usable via local DB preference fallback and truthfully displays sync status. |
| `FFmpeg binary is not installed` | Install FFmpeg on PATH (or run via Docker Compose, which bundles FFmpeg). You can still test the full Video Intelligence pipeline using the **Import Timestamped Transcript** workflow. |
| PostgreSQL connection refused | Verify `DATABASE_URL` credentials in `.env` or use the default `sqlite:///./creatoros_local.db` for local evaluation. |

---

## Authorship & License (Configurable by Project Owners)

- **Authors / Team:** `[Enter Team Name / Creator Names Here]`
- **Hackathon Track:** `[Enter Hackathon / Track Name Here]`
- **License:** `[Choose and add your project license, e.g. MIT or Apache-2.0, in LICENSE]`
