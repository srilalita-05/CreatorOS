# 1. Project Introduction

## 1.1 Project name and one-sentence summary

**CreatorOS AI** is a full-stack, memory-powered, multi-agent content workspace. A creator describes their niche, audience, language, tone, platforms, and goals once. CreatorOS stores that identity in a relational database and in an isolated persistent-memory bank. It then uses a team of specialized AI agents to suggest ideas, write scripts, adapt content for different social platforms, analyze video transcripts for short clips, plan an internal calendar, label performance data honestly, and learn from the creator's feedback across sessions.

The project tagline is: **"Your AI creator partner that learns and grows with you."**

## 1.2 Project overview

CreatorOS AI is made of three main parts:

1. **A React single-page application (SPA)** that runs in the browser. It provides the sign-in screen, onboarding wizard, dashboard, content studio, memory inspector, agent control center, video studio, content library, calendar, and analytics pages.
2. **A FastAPI backend** that exposes 71 REST endpoints under `/api/v1`. It validates requests, checks the logged-in user, applies ownership rules, runs business logic, calls external AI and memory services, and reads or writes the relational database.
3. **Supporting services and storage:** PostgreSQL or SQLite for permanent application data, Hindsight for persistent creator memories, Google Gemini for structured AI generation, optional Groq Whisper for video/audio transcription, Microsoft Edge TTS for neural narration, Coverr for licensed stock-video search and clips, and FFmpeg for audio extraction, clip trimming, and final video assembly.

The key idea is **continuity**. A generic chat assistant starts every conversation with no knowledge of the creator. CreatorOS instead performs a memory cycle:

```text
Onboarding / feedback / decisions
        → stored as facts and lessons
        → recalled before new generation
        → injected into agent prompts
        → new drafts reflect the creator's preferences
        → new feedback is retained again
```

That loop is visible in the user interface. Every generated content item shows a **"How memory shaped this"** badge, and every multi-agent run shows an **Agent Execution Trace** with the agents that ran, their timing, token counts, and whether Hindsight recall and retain succeeded.

## 1.3 Problem statement

Independent content creators usually work across several platforms and tools. They must repeatedly explain the same context to AI assistants: who they are, who their audience is, what language and tone they use, what topics to avoid, what worked before, and what failed. This creates several practical problems:

- **Creative amnesia:** generic AI tools forget previous feedback, so the creator corrects the same issues again and again.
- **Generic output:** without audience and voice context, AI output sounds like corporate marketing instead of the creator's own style (for example, conversational Telugu-English for college students).
- **Platform mismatch:** copy-pasting the same caption to YouTube, Instagram, LinkedIn, and X produces poor results because each platform has a different format, length, and reader expectation.
- **Scattered content assets:** ideas, drafts, versions, schedules, feedback, and analytics live in different places, or not in any system at all.
- **Long-form video repurposing is slow:** finding short, high-value clip moments in a long video requires reading or listening to the whole transcript and choosing accurate timestamps.
- **Turning a script into a finished narrated video is multi-tool work:** recording voiceover, finding licensed footage, trimming clips to the script length, and exporting a correctly sized vertical or horizontal video usually requires several separate tools.
- **Dishonest AI demos:** some tools claim that content was published, that analytics are live, or that memory is stored when no such integration exists. This destroys trust.

CreatorOS addresses these problems with persistent per-user memory, an explicit multi-agent workflow, versioned content records, transcript-grounded video clips, and deliberate honesty rules. When an external service or external publication channel is not available, the system says so instead of pretending.

## 1.4 Why this project is needed

CreatorOS is needed because the value of an AI assistant for a creator depends on **context that survives time**. A creator's preferences are durable assets. The language they speak with their audience, the examples that resonate, and the topics they reject should not be retyped for every request.

The project also demonstrates a practical architecture for combining:

- deterministic application logic (authentication, ownership, SQL persistence, versioning, validation),
- probabilistic AI generation (structured JSON outputs from Gemini),
- external long-term memory (Hindsight banks per user), and
- honest fallback behavior when optional integrations are missing.

This combination is useful well beyond a hackathon demonstration. It is a template for any assistant that must remember a user across sessions while still giving the user control over what is remembered.

## 1.5 Main objectives

The project's objectives, as supported by the current implementation, are:

1. **Remember each creator separately.** Give every user a dedicated Hindsight bank named `{prefix}_user_{id}` and store matching relational profile and feedback records.
2. **Turn one idea into platform-native content.** Generate a core script and adapt it for Instagram, YouTube, LinkedIn, X, and Facebook with distinct hooks, formats, calls to action, and hashtags.
3. **Coordinate specialized agents instead of one giant prompt.** Use a state-machine orchestrator that selects only the agents needed for a workflow and passes structured JSON handoffs between them.
4. **Learn from feedback.** Store ratings, verdicts, and corrective directives, convert them into lessons, and recall them in later generations.
5. **Repurpose long-form video safely.** Base clip timestamps only on real transcript segments, let the creator edit boundaries, and export a real MP4 clip with FFmpeg when a source file and FFmpeg are available.
6. **Manage the content lifecycle.** Provide drafts, approval, version history, search and filters, duplicate warnings, reuse suggestions, internal scheduling, and labelled analytics.
7. **Turn scripts into narrated stock-footage videos.** Generate MP3 voiceover with Edge TTS, suggest scene queries, search Coverr for clips, and assemble a finished MP4 with background FFmpeg rendering and preserved attribution.
8. **Make memory transparent and governable.** Let the creator inspect stored memories, perform retain/recall/reflect operations, invalidate inaccurate memories, clear the memory bank, and see a before/after demonstration of adaptation.
9. **Be honest about capabilities.** Distinguish internal scheduling from external publication, label sample analytics, report Hindsight/Gemini/Groq/FFmpeg status truthfully, and avoid inventing timestamps or metrics.

## 1.6 Target users

| User type | Needs | How CreatorOS serves them |
|---|---|---|
| **Solo content creator** | Faster idea generation, scripts, and platform adaptations that match their voice | Onboarding profile, Studio generation, feedback loop, Library and Calendar |
| **Bilingual or regional creator** | Content in a specific language mix, such as Telugu-English or Hinglish, with local examples | Preferred language and tone fields, memory directives, language override in Studio |
| **Video creator or podcaster** | Turn long recordings into short clips without manually scanning the whole transcript | Video upload, Whisper transcription or transcript import, transcript-grounded clips, FFmpeg export |
| **Faceless or stock-footage creator** | Produce narrated videos with licensed visual footage without filming | Edge TTS narration, scene extraction, Coverr search, AI Video Producer background assembly |
| **Student or early-career creator** | Practical templates and examples without heavy jargon | Niche/audience fields, demo workspace built around a student AI creator |
| **Content team member or editor** | Review drafts, history, and brand consistency | Content Library versions, Brand Voice agent output, Agent traces |
| **Evaluator or judge** | Understand and test the memory claim quickly with realistic sample data | One-click demo account, seeded workspace, Before/After memory proof, reset control |
| **Developer or operator** | Clear setup, diagnostics, and safe configuration | Health endpoint, status endpoints, `.env.example`, Docker Compose, test suites |

There is **no admin role**, no team/organisation hierarchy, and no billing administrator in the current code. The only special account flag is `is_demo`, which allows the demo user to reset its own workspace.

## 1.7 Real-world applications

- **Creator coaching and personal brand management:** keep a consistent voice while producing more drafts.
- **Content repurposing agency:** convert a client's long videos and webinars into platform packages and short clips.
- **Student and educator creator workflows:** turn lectures, notes, and exam topics into short educational content.
- **Regional-language media:** preserve code-switching and local examples that generic tools flatten into formal English.
- **Marketing teams with multiple creators:** the data model isolates each user; a future team layer could be added without changing the core memory pattern.
- **Demonstration and teaching:** the project is a compact example of FastAPI, React, SQLAlchemy, multi-agent orchestration, external memory, and honest fallback design.

## 1.8 Major capabilities

| Capability | Status | Short description |
|---|---|---|
| Account registration, login, logout revocation | Implemented | Bcrypt passwords, HS256 JWT with `jti`, revoked-token check on every protected request |
| Four-step creator onboarding | Implemented | Saves profile, preferences, social targets, and retains an onboarding fact in Hindsight |
| Dashboard overview | Implemented | Shows profile, ideas, schedule, recent runs, recent content, memory status, usage, and integration status |
| Per-user Hindsight memory | Implemented; depends on Hindsight server | Bank isolation, retain, recall, reflect, list, curate/invalidate, clear, audit trail, credential sanitization |
| Before/After cross-session proof | Implemented | Runs a stateless baseline, stores feedback, recalls it, and generates a memory-adapted second answer |
| Memory-aware idea discovery | Implemented | Research and strategy agents create ideas; accept/reject decisions are retained in memory |
| Content generation and platform adaptation | Implemented | Gemini agents generate a script and platform-native packages saved as draft content items |
| Editing, section regeneration, version history | Implemented | Manual edits and regenerations create numbered `ContentVersion` snapshots |
| Feedback learning loop | Implemented | Ratings and directives stored as `ContentFeedback` and retained in Hindsight for later recall |
| Content Library | Implemented | Search, platform/status filters, detail view, duplicate warning, reuse suggestion, approve/archive/delete, schedule |
| Smart Calendar | Implemented (internal only) | Add, move by one day, delete, weekly/monthly horizon; blocks fake external publication states |
| Agent Control Center | Implemented | Agent catalog, workflow selection, manual orchestration, handoff details, run history |
| Video upload and transcription | Implemented; FFmpeg/Groq optional | Validated upload, duration probe, audio extraction, Whisper transcript or honest unavailable status |
| Timestamped transcript import | Implemented | Creates a transcript-ready video record without FFmpeg or a media file |
| Clip discovery and timeline editing | Implemented | Transcript-grounded clips with clamped timestamps, editable bounds, recomputed excerpt |
| Clip export and download | Implemented; needs FFmpeg and source file | Real MP4 trim via FFmpeg; download is gated on a ready exported file |
| Edge TTS audio narration | Implemented; needs outbound network | Select voice/rate, generate, regenerate, preview, and download MP3; linked to a content item and usable in video projects |
| Stock video search and scene extraction | Implemented; search needs `COVERR_API_KEY` | Gemini or keyword scene queries; Coverr clip search with attribution; browser displays Coverr previews |
| AI Video Producer and final MP4 assembly | Implemented; needs FFmpeg, audio, Coverr clips | Project drafts, selected clips, background render with progress, preview/download, preserved attribution |
| Growth analytics | Implemented | Real vs. sample data labeling, totals, platform distribution, trends, manual real-metric logging |
| Performance Learning Agent | Implemented | Synthesizes feedback and analytics into lessons and a revised strategy |
| Demo workspace | Implemented | Seeded creator with content, feedback, schedule, sample analytics, transcript, clips, and run; own-account reset |
| Offline preview fallback | Implemented (explicit toggle) | Uses clearly labelled structural preview output when Gemini is missing, only when the caller opts in |
| External social publishing | **Not implemented** | No OAuth or posting API integration exists |
| Billing and quota enforcement | **Not implemented** | Plans are seeded and shown, but no payment or quota enforcement code exists |

## 1.9 Technology stack and the role of each technology

| Layer | Technology found in the repository | Actual role in CreatorOS |
|---|---|---|
| Browser UI | **React 19** | Builds the interactive single-page interface (forms, tabs, lists, editors, charts); no server-side rendering |
| UI language | **TypeScript** (strict mode) | Adds static types to components and API payloads; `npm run build` runs `tsc` first |
| Build tool | **Vite 8** with `@vitejs/plugin-react` | Serves the app in development at port 5173, proxies `/api` to port 8000, and builds production assets into `dist/` |
| Styling | **Tailwind CSS v4** with `@tailwindcss/vite` | Utility-first styling and custom glass-panel classes defined in `index.css`; dark navy visual theme |
| UI motion and icons | **Framer Motion**, **Lucide React** | Entrance animations and icons on pages such as Auth and Dashboard |
| Routing | **React Router 7** | Client-side routes (`/auth`, `/onboarding`, `/dashboard`, `/studio`, `/memory`, `/agents`, `/video`, `/library`, `/calendar`, `/analytics`); unknown paths redirect to `/dashboard` |
| Charts | **Recharts** | Renders the views/saves area chart and platform distribution bar chart on the Growth & Learning page |
| HTTP client | **Axios** | Sends JSON and multipart requests, adds `Authorization: Bearer <token>` from `localStorage`, applies a 45-second timeout |
| Backend framework | **FastAPI** | Routes HTTP requests, validates payloads with Pydantic, injects database/auth dependencies, exposes OpenAPI docs at `/docs` |
| Backend server | **Uvicorn** (`uvicorn[standard]`) | Runs the ASGI app; Docker command runs migrations then Uvicorn on port 8000 |
| Data validation | **Pydantic v2** and **pydantic-settings** | Validates request bodies and query bounds; loads environment variables from `backend/.env` and root `.env`; rejects weak production JWT secrets |
| ORM | **SQLAlchemy 2.0** | Maps Python classes to relational tables and runs parameterised queries through sessions |
| Migrations | **Alembic** | Creates and upgrades schema revisions; Docker startup runs `alembic upgrade head` |
| Database | **PostgreSQL 18** (`pgvector/pgvector:pg18`) in Docker; **SQLite** fallback locally | Stores users, creator profile, content, versions, feedback, agent runs/messages, memory audit events, videos, clips, schedules, analytics, usage, plans, and revoked tokens |
| Authentication | **python-jose** HS256 JWT, **bcrypt** (cost 12), FastAPI `HTTPBearer` | Hashes passwords, issues and verifies tokens, checks revocation, protects routes |
| File upload parsing | **python-multipart** | Lets FastAPI accept multipart video/audio uploads |
| Primary AI | **`google-genai`** SDK → Google Gemini API, default `gemini-3.1-flash-lite` | Produces all structured agent outputs and section regenerations; model ID is configurable and can be validated against `models.list()` |
| Optional audio AI | **`groq`** SDK → Groq Whisper `whisper-large-v3-turbo` | Transcribes extracted audio (or uploaded audio) into timestamped segments; not used for agent text generation in current code |
| Persistent memory | **`hindsight-client`** → Hindsight server | Stores, recalls, reflects on, lists, edits, and clears creator memories in per-user banks |
| Edge TTS client | **`edge-tts`** SDK → Microsoft Edge online speech service | Lists neural voices, synthesizes narration MP3s with rate/pitch control and boundary timing; no API key |
| Coverr stock video | Coverr Stock Videos API via **`httpx`** (`x-api-key` header), Coverr/CDN-hosted previews in browser | Searches stock clips, normalizes resolution metadata, streams safe downloads with SSRF/host/size checks, sends non-fatal download telemetry, and records `Videos by Coverr` attribution. `httpx` is used only for this integration, not for Gemini, Groq, or Hindsight |
| Video processing | **FFmpeg / ffprobe** subprocesses | Reads duration, extracts MP3 audio, trims clips to MP4, and assembles narration plus stock clips into a final MP4; installed in the backend Docker image, optional on a local host |
| Frontend production server | **nginx 1.27 Alpine** | Serves built static files, falls back to `index.html`, proxies `/api/` to `backend:8000`, sets security headers and a 100 MB upload body limit |
| Containers | **Docker Compose** | Runs postgres, hindsight, backend, and frontend on a shared network with named volumes |
| Backend tests | **pytest**, **pytest-asyncio**, FastAPI `TestClient` | Runs 29 tests with isolated SQLite databases and mocked external SDKs |
| Frontend tests | **Vitest**, **React Testing Library**, **jsdom** | Runs 7 tests across 3 files (CreatorOSPages, Phase1, VideoProducer): auth/session page, memory badge/pages, agent pipeline graph, and Video Producer workspace |
| Evaluation script | Python script using Gemini and Hindsight directly | Compares stateless generation with the memory-enabled workflow on three tasks; exits with a skipped status when Gemini is not configured |

> **No library should be treated as proof of a feature.** For example, `httpx` is installed but is not the transport used by the Gemini or Hindsight SDKs; React Router exists, but there is no server-side route guard beyond the client `ProtectedRoute`; Alembic exists, but `Base.metadata.create_all()` also runs at startup. Each behavior is described from its actual implementation in later chapters.

## 1.10 What CreatorOS AI is not

To prevent wrong assumptions, note these boundaries of the current implementation:

- It is **not** a social media scheduler that publishes to real platforms. Calendar entries are internal plans only.
- It is **not** a live social analytics connector. Metrics are either manually entered by the creator or seeded demo samples.
- It is **not** a general autonomous agent with tool execution. The Gemini agents only generate structured text/JSON; they do not run external tools or take actions on the user's behalf. Separate backend services (not agents) call Edge TTS, Coverr, and FFmpeg when the creator explicitly requests narration, stock search, or video render.
- It is **not** a billing system. Subscription plans exist in the database and are displayed, but no payment flow or usage enforcement exists.
- It is **not** an admin console. There is no admin role, user management screen, or moderation interface.
- It is **not** a real-time streaming interface. All AI calls are request/response and the frontend waits for the full response.

# 2. Technology Stack and Why It Is Used Together

## 2.1 Stack at a glance

```text
Browser
  React 19 + TypeScript + Vite + Tailwind + React Router + Recharts + Axios
        │  HTTP/JSON or multipart, Authorization: Bearer JWT
        ▼
nginx (Docker, port 3000)  or  Vite dev server + proxy (port 5173)
        │  /api/ → backend:8000  or  localhost:8000/api
        ▼
FastAPI (port 8000)
  Routes → dependencies/security → Pydantic → services/orchestrator → SQLAlchemy
        │                         │                         │
        ▼                         ▼                         ▼
  PostgreSQL/SQLite       Hindsight server        Gemini API / Groq Whisper / FFmpeg
                          Edge TTS / Coverr API (media production)
```

## 2.2 Why this combination fits the problem

- **React SPA + FastAPI** gives a clear split between interface and business rules. The browser never holds API keys or database credentials.
- **Relational storage** fits structured ownership and lifecycle data: users own content items, items have versions and feedback, videos have transcripts and clips, and runs have ordered messages. Foreign keys and `user_id` filters make ownership explicit.
- **Hindsight** fits fuzzy, language-like memory (preferences, lessons, decisions) that does not map neatly to fixed columns. It is kept separate from the relational database and accessed through one adapter.
- **Gemini structured output** fits multi-step content generation where each agent must return a predictable JSON shape. Pydantic response models validate every output before it is stored or displayed.
- **Groq Whisper + FFmpeg** are isolated to the video pipeline. If they are absent, the user can still import a timestamped transcript and use analysis, editing, and scheduling features.
- **Docker Compose** bundles Postgres, Hindsight, backend, and the nginx-served frontend for repeatable setup; SQLite plus local Python/Node remains available for lightweight development.
- **Explicit status fields and audit tables** (`MemoryEvent`, `AgentRun`, `AgentMessage`, `ContentVersion`, `ContentFeedback`, `is_sample_demo`, `hindsight_synced`) make the system observable. A developer can reconstruct what happened instead of guessing.

## 2.3 Version notes

The dependency versions below come from the repository manifests. Ranges such as `>=` leave room for newer releases.

| Component | Declared version / range | Notes |
|---|---|---|
| Python (Docker) | `python:3.11-slim` | The README asks for Python 3.11+; the local machine's virtual environment reported Python 3.14.4 during this task |
| Backend dependencies | `fastapi>=0.115.0`, `sqlalchemy>=2.0.35`, `alembic>=1.13.0`, `pydantic>=2.9.0`, `google-genai>=1.0.0`, `groq>=0.11.0`, `hindsight-client>=1.0.0`, `httpx>=0.27.0`, `edge-tts>=7.0.0` | Installed versions on this machine are whatever the local virtual environment resolved; no lock file is present for pip |
| Node (Docker frontend build) | `node:22-alpine` | Local machine used Node 24.15.0 / npm 11.12.1 |
| Frontend libraries | React `^19.3.1`, Vite `^8.4.3`, TypeScript `~7.0.2`, Tailwind `^4.3.5`, React Router `^7.18.8`, Axios `^1.22.0`, Recharts `^3.11.3`, Vitest `^5.1.2` | `package-lock.json` is present, so `npm ci` is repeatable in Docker; local `npm install` was used per README |
| Database image | `pgvector/pgvector:pg18` | Hindsight stores its own data in a separate `hindsight` schema in the same Postgres instance |
| Hindsight image | `ghcr.io/vectorize-io/hindsight:latest` | Floating tag; pin a digest or version for production repeatability |
| nginx | `nginx:1.27-alpine` | Reverse proxy and static file server for the built frontend |
