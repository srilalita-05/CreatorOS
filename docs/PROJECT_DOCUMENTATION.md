# CreatorOS AI — Technical Documentation

Unified engineering reference for **CreatorOS AI**, consolidating system architecture, multi-agent orchestration, Hindsight persistent memory, Google Gemini & Groq Whisper integrations, Video & Event Reel pipelines, database schema, API routes, security controls, and test verification.

---

## 1. System Architecture

CreatorOS AI is a full-stack, memory-powered autonomous workspace for content creators and event teams:

- **Frontend:** React 19, TypeScript, Vite, Tailwind CSS v4, Axios, React Router v7 (`frontend/src/App.tsx`). Serves 10 lazy/protected application views (`/auth`, `/onboarding`, `/dashboard`, `/studio`, `/memory`, `/agents`, `/video`, `/library`, `/calendar`, `/analytics`) behind `ProtectedRoute` and `AppShell`, proxied by Nginx (`frontend/nginx.conf`) in Docker.
- **Backend API:** Python 3.11+ FastAPI application (`backend/app/main.py`) exposing **89 REST operations across 75 URL paths** in 15 route modules under `/api/v1`.
- **AI & Memory Core:**
  - **Google Gemini (`google-genai`):** Primary text, structured JSON, and multimodal image-frame reasoning (`GEMINI_MODEL=gemini-3.1-flash-lite`).
  - **Hindsight Memory (`hindsight-client`):** Per-creator persistent memory banks (`{HINDSIGHT_BANK_ID_PREFIX}_user_{user_id}`) with relational SQL preference fallback when Hindsight is offline.
  - **Groq Whisper (`groq`):** Optional speech-to-text transcription (`whisper-large-v3-turbo`) for uploaded videos/audio.
  - **Media Stack:** FFmpeg / FFprobe, Microsoft `edge-tts`, Coverr API (stock video search), and Pillow (event title/outro cards & watermarks).
- **Persistence:** SQLAlchemy 2.0 ORM with **25 mapped tables** managed by 4 Alembic revisions (`PostgreSQL 18 / pgvector` in Docker, SQLite WAL fallback for local development).

```mermaid
flowchart LR
    SPA["React 19 + TS SPA"] -->|Bearer JWT + JSON / Multipart| API["FastAPI REST API (/api/v1)"]
    API --> AUTH["JWT (HS256 + jti) + Rate Limiter"]
    API --> ORCH["Workflow Orchestrator & 10 Agents"]
    ORCH --> GEMINI["GeminiClient (google-genai)"]
    ORCH --> MEM["HindsightMemoryService"]
    MEM -->|prefix_user_id| HS["Hindsight Server (:8888)"]
    API --> VIDEO["Video Repurpose + Video Producer (Edge TTS / Coverr)"]
    API --> EVENT["Event Reel Pipeline (Scene Extractor + FFmpeg + Whisper)"]
    EVENT --> RUNNER["LocalDBJobRunner (event_jobs)"]
    API --> DB["SQLAlchemy 2.0 + Alembic (PostgreSQL / SQLite)"]
```

---

## 2. Multi-Agent System & Orchestration

CreatorOS coordinates specialized agents built on `BaseAgent` (`backend/app/agents/base.py`) rather than isolated prompt wrappers.

### Content & Growth Orchestrator (`app/workflows/orchestrator.py`)
Tracks state-machine executions (`pending` -> `running` -> `completed` / `failed` / `needs_review`) via `AgentRun` and `AgentMessage` using structured `AgentHandoff` payloads and pre/post Hindsight memory integration:

1. **Creator Intelligence Agent** (`creator_intelligence.py`): Synthesizes onboarding profile, `CreatorPreference`, recent `ContentFeedback`, and Hindsight memory into audience and strategy constraints.
2. **Research & Trend Agent** (`research_trend.py`): Generates topic opportunities avoiding rejected ideas; explicitly labels outputs `source_type="ai_generated_suggestions"` when no live external feed is attached.
3. **Content Strategy Agent** (`content_strategy.py`): Builds content pillars, themes, and anti-repetition plans checked against memory.
4. **Script Writer Agent** (`script_writer.py`): Writes hooks, storytelling beats, and CTAs honoring preferred creator voice, bilingual style, and language.
5. **Platform Adaptation Agent** (`platform_adaptation.py`): Adapts a core idea natively across YouTube, Instagram, LinkedIn, X, and Facebook (no copy-paste captions).
6. **Brand Voice Agent** (`brand_voice.py`): Scores voice, vocabulary, repetitiveness, and audience alignment (`0–100`) and recommends fixes.
7. **Video Intelligence Agent** (`video_intelligence.py`): Analyzes verified timestamped transcripts (`VideoTranscript.segments_json`) to propose transcript-anchored clip candidates without inventing timestamps.
8. **Performance Learning Agent** (`performance_learning.py`): Extracts durable rules (`what_works`, `needs_improvement`, `durable_memory_lesson`) from feedback ratings and analytics while labeling `Sample Demo Analytics` separately from logged real records.

### Event / Hackathon Video Production Agents
9. **Scene Understanding Agent** (`scene_understanding.py`): Consumes FFmpeg-extracted keyframes (`<= MAX_KEYFRAMES_PER_VIDEO`), timestamps, optional Whisper transcript excerpts, and event context via multimodal Gemini calls to label activities (`opening_venue`, `participants_working`, `team_collaboration`, `project_demo`, `judging`, `awards_climax`), clamp scene timestamps strictly to source bounds, and recommend `fit_blur` for code/demo screens in portrait reels.
10. **Event Director Agent** (`event_director.py`): Sequences multi-video scenes into a validated storyboard EDL (`EventDirectorOutput` / `DirectorTimelineClip`) tailored to natural-language instructions, `target_duration_seconds`, `style_preset`, `aspect_ratio`, and `audio_mode` (suppressing narration scripts in `music_only` and `silent` modes or when a voiceover is uploaded).

---

## 3. AI & Memory Integrations

### Google Gemini (`backend/app/llm/gemini_client.py`)
- Uses official `google-genai` async SDK (`client.aio.models.generate_content`) with `response_mime_type="application/json"` and Pydantic `response_schema` validation.
- Supports text generation and multimodal frame+text inputs (`generate_structured_multimodal`).
- Note on schema generation: `google-genai` rejects JSON Schema `exclusiveMinimum` (`gt=0.0`); Pydantic schemas passed to Gemini use inclusive bounds (`ge=0.1` / `ge=0.0`).
- Runtime model checks via `models.list()` (`GET /api/v1/memory/gemini-status`).
- Exact HTTP error propagation (`401` auth, `404` model missing, `429` rate limit, `502` malformed JSON, `503` unconfigured key, `504` timeout) with bounded retries (`GEMINI_MAX_RETRIES`, `GEMINI_TIMEOUT_SECONDS`).
- Secret-redacting log filter (`SecretRedactingFilter`) masks `AIza...` / `gsk_...` tokens and configured keys.

### Hindsight Persistent Memory (`backend/app/memory/hindsight_service.py`)
- Uses official `hindsight-client` against `HINDSIGHT_API_URL` (`http://localhost:8888` or Hindsight Cloud) isolated per user via `{HINDSIGHT_BANK_ID_PREFIX}_user_{user_id}`.
- Operations:
  - `create_bank`: Configures creator-scoped `retain_mission` and `reflect_mission`.
  - `retain`: Stores onboarding profile, feedback lessons, and topic accept/reject decisions after sanitizing secrets/passwords.
  - `recall` & `reflect`: Grounds generations in recalled preferences and cross-session synthesis.
  - `list_memories`, `update_memory`, `clear_bank_memories`: Backs the Memory Inspector UI (`MemoryEvent` audit table).
- Honest fallback: When Hindsight is unreachable, endpoints record `hindsight_synced=False` and read structured SQL `CreatorPreference` / `ContentFeedback` (`local_db_only` attribution) without fabricating sync success.

### Groq Whisper Audio Transcription (`backend/app/llm/groq_client.py`)
- Groq is **no longer used for text/agent generation** (superseded by Google Gemini); it is used exclusively for audio transcription (`GROQ_WHISPER_MODEL=whisper-large-v3-turbo`) via `verbose_json` segment timestamps.
- In Event Reel analysis (`scene_extractor_service.py`), FFmpeg inspects streams first: videos with no audio stream or silent tracks (`max_volume < -55 dB` via `volumedetect`) skip Whisper automatically, avoiding wasted API calls and preventing spurious noise failures. Audio >20 MB is compressed to 16 kHz mono 48k MP3 and chunked.

---

## 4. Video Workflows & Event Reel Rendering Pipeline

CreatorOS provides three distinct video workflows inside `/video`:

1. **Event Reel Agent (`event_projects.py`, `event_pipeline_service.py`):**
   - **Ingest (`media_ingest_service.py`):** Chunked disk streaming supporting up to `MAX_PROJECT_VIDEOS=12` videos (`250 MB` each), optional voiceover/music (`50 MB` each), and PNG/JPG logo (`10 MB`), validated with `ffprobe` and rendered into JPEG thumbnails. Preserves silent videos properly.
   - **Scene Extraction (`scene_extractor_service.py`):** FFmpeg `blackdetect=d=0.3:pix_th=0.10,scdet=t=10` filters skip black frames, subdivide long shots (`>10s`), and extract up to `MAX_KEYFRAMES_PER_VIDEO` keyframes. Unchanged `file_hash` assets reuse stored scene analysis unless `force_reanalyze=true`.
   - **Async Runner (`job_runner.py`):** Database-backed `LocalDBJobRunner` (`event_jobs`) enforces bounded analysis/render semaphores, retries transient failures, marks non-retryable errors (`NonRetryableJobError`), and automatically recovers interrupted active jobs during FastAPI startup lifespan. (`REDIS_URL` reserved for future distributed ARQ/Redis worker scaling.)
   - **Rendering (`event_renderer_service.py`):** Supports `9:16`, `16:9`, and `1:1`; per-slot `crop` or dual-stream `fit_blur`; Pillow PNG title/outro cards & top-right watermark pill badge (`caption_branding_service.py`); and strictly non-overlapping `.srt`/`.ass` subtitles clamped cleanly before outro cards.
     - *FFmpeg 9.1 compatibility notes verified live:* Builds inline `-filter_complex` (avoiding removed `-filter_complex_script`), runs FFmpeg with `cwd=tmp_dir` using relative `ass=captions.ass` to avoid Windows colon-escaping issues, normalizes frame timebase (`settb=AVTB`) before `xfade`, and adds `aresample=44100` + `asetpts=PTS-STARTPTS` after `loudnorm` plus `anullsrc` + `concat` instead of `adelay` so mixed AAC streams match video duration exactly.
   - **4 Audio Modes (`audio_mix_service.py`):**
     - `narration_only`: Uploaded voiceover or `edge-tts` synthesis (`atempo` <= `1.32x` alignment if needed before outro).
     - `music_only`: Uploaded music or bundled CC0 stems (`assets/music/{uplifting_tech,ambient_focus,energetic_highlight}.mp3`); zero narration generated.
     - `narration_and_music`: `loudnorm` (`-16` LUFS speech, `-18` LUFS music) with FFmpeg `sidechaincompress` ducking and fade-in/out.
     - `silent`: Enforced `-an` (`0` audio streams verified by `ffprobe`).
2. **AI Video Producer (`video_studio.py`, `stock_video.py`, `audio.py`):**
   - Synthesizes narration MP3s via `edge-tts`, searches stock footage exclusively through the **Coverr API** (`COVERR_API_KEY`) with domain/SSRF and download-size guards (`MAX_STOCK_CLIP_MB`), and stitches footage + narration with FFmpeg (`video_assembly_service.py`).
3. **Repurpose Video (`video.py`, `video_service.py`):**
   - Single upload with Groq Whisper transcription or timestamped transcript import, transcript-grounded clip extraction (`VideoIntelligenceAgent`), boundary editing, and FFmpeg trimmed downloads.

---

## 5. Database Schema & Migrations

All user-owned tables enforce `user_id` ownership (`ON DELETE CASCADE`):

- **Auth & Plans (3):** `users`, `subscription_plans`, `revoked_tokens`, `usage_records` *(4 tables total including `revoked_tokens` for logout JWT `jti` invalidation)*
- **Creator & Strategy (3):** `creator_profiles`, `creator_preferences`, `social_accounts`
- **Content & Learning (6):** `content_ideas`, `content_items`, `content_versions`, `content_feedback`, `content_schedules`, `analytics_records`
- **Agents & Memory (3):** `agent_runs`, `agent_messages`, `memory_events`
- **Repurpose & Video Producer (5):** `uploaded_videos`, `video_transcripts`, `video_clips`, `generated_audio`, `video_projects`
- **Event Reel Agent (4):** `event_projects`, `project_media_assets`, `project_detected_scenes`, `event_jobs`

**Alembic Revisions (`backend/alembic/versions/`):**
1. `4fa6bb0bdfd2_initial_schema.py` — Core CreatorOS tables
2. `9c1f2a7b3d4e_add_revoked_tokens.py` — Server-side JWT logout revocation
3. `b4d2e8a1c7f0_add_audio_and_video_projects.py` — Edge TTS (`generated_audio`) & AI Video Producer (`video_projects`)
4. `c8f1d2e3a4b5_add_event_reel_models.py` — Event Reel projects, media assets, detected scenes & background jobs (verified up/down in SQLite and PostgreSQL DDL compilation)

---

## 6. REST API Surface Summary (`89` Operations)

Interactive OpenAPI schemas are served at `/docs`. Endpoint groups under `/api/v1`:

| Group | Ops | Key Endpoints |
|---|---|---|
| `/auth` | 4 | `POST /register`, `POST /login`, `POST /logout` (revokes `jti`), `GET /me` |
| `/onboarding` | 2 | `GET`, `PUT /onboarding` |
| `/dashboard` | 1 | `GET /dashboard` |
| `/demo` | 3 | `GET /info`, `POST /login`, `POST /reset` (auth-protected demo-only) |
| `/health` | 1 | `GET /health` |
| `/memory` | 10 | `/status`, `/gemini-status`, `/groq-status`, `/inspect`, `/retain`, `/recall`, `/reflect`, `PATCH /{memory_id}`, `DELETE /bank`, `POST /before-after-demo` |
| `/content` | 12 | `POST /generate`, `/ideas/generate`, `PATCH /ideas/{id}`, CRUD `/{id}`, `/{id}/feedback`, `/{id}/regenerate-section`, `/learning/history` |
| `/agents` | 4 | `GET /catalog`, `POST /orchestrate`, `GET /runs`, `GET /runs/{run_id}` |
| `/calendar` | 4 | `GET`, `POST`, `PATCH /{id}`, `DELETE /{id}` (blocks unverified `published_verified`) |
| `/analytics` | 3 | `GET /overview`, `POST /records`, `POST /learn` |
| `/audio` | 7 | `GET /voices`, `POST /generate`, `GET/DELETE /{id}`, `GET /{id}/file`, `POST /{id}/regenerate` |
| `/stock-videos` | 3 | `GET /capabilities`, `GET /search` (Coverr), `POST /extract-scenes` |
| `/video-studio` | 8 | `GET /capabilities`, CRUD `/projects/{id}`, `POST /{id}/render`, `GET /{id}/file` |
| `/video` | 9 | `GET /capabilities`, `POST /upload`, `POST /transcript-import`, `/{id}/analyze`, `/clips/{id}` edit/export/download |
| `/event-projects` | 18 | `/capabilities`, `/music-tracks`, CRUD `/{id}`, `/assets` upload/delete/thumbnail/file, `/analyze`, `POST/PATCH /storyboard`, `/render`, `/file`, `/subtitles.srt`, `/jobs` |

---

## 7. Security Posture & Residual Deployment Considerations

### Verified Security Controls
- **Authentication & Revocation:** Bcrypt password hashing (12 rounds), HS256 JWT tokens carrying unique `jti` claims, server-side `revoked_tokens` revocation on `/auth/logout`, production startup validation blocking weak/default `JWT_SECRET_KEY`.
- **Authorization & Isolation:** Every data/media endpoint scopes queries by `user_id == current_user.id` and returns `404` on cross-user access (`403`/`401` on unauthorized demo reset). Isolated Hindsight banks prevent cross-tenant memory leakage.
- **Upload, Injection & Proxy Safety:** Chunked upload streaming enforces size bounds without full-RAM buffering; extensions, MIME types, filenames (UUID-generated), and resolved file paths guard against traversal; FFmpeg/FFprobe execute via argument lists (`shell=False`); SSRF checks protect external stock downloads; SQLAlchemy parameterized ORM queries block SQLi; Nginx (`frontend/nginx.conf`) adds CSP, `X-Frame-Options: DENY`, `nosniff`, `Referrer-Policy`, `server_tokens off`, and `client_max_body_size 300m` (`300s` proxy timeouts).
- **Honest UI & Error Boundaries:** Generic `500` error handler hides tracebacks, `allow_preview_fallback` labels structural previews transparently, Calendar rejects false external publishing claims, and Analytics distinguishes real vs sample metrics.

### Residual Production Operational Checklist
- Use TLS / HTTPS (`Strict-Transport-Security`) at your reverse proxy or ingress (Docker Compose defaults to local HTTP).
- Override default `POSTGRES_PASSWORD` in `.env` and restrict ports `5432` and `8000` via firewall / loopback binding in shared environments.
- Replace in-memory `rate_limit.py` and single-process `LocalDBJobRunner` with Redis-backed shared storage (`REDIS_URL`) when running multiple backend workers, and consider `HttpOnly` cookie sessions with CSRF tokens for internet-facing deployments.
- Add periodic token expiry pruning or `pip-audit` checks in CI/CD.

---

## 8. Testing & Quality Verification

Current test coverage verified in the workspace:
- **Backend Existing Phases 1–8 (`29 passed`):** `app/tests/test_phase1_auth_onboarding.py` through `app/tests/test_phase8_video_assembly.py` (covers auth/revocation, Hindsight & Gemini error handling, orchestrator workflows, library/video/calendar/analytics ownership, Edge TTS, Coverr search/SSRF checks, and FFmpeg video assembly).
- **Backend Event Reel Phases 9A–9E (`11 passed`):** `app/tests/test_phase9a_event_infrastructure.py`, `test_phase9b_video_understanding.py`, `test_phase9c_event_rendering.py`, `test_phase9e_scenarios_and_security.py` (covers multi-upload validation, silent video handling, crash job recovery, Alembic up/down, live `gemini-3.1-flash-lite` multimodal scene understanding, `EventDirectorAgent`, all 4 audio modes, 3 aspect ratios, caption/branding rendering, Scenarios 1–6 including live end-to-end Microsoft Hackathon highlight reel generation, and `ffprobe` stream validation).
- **Frontend (`tsc && vite build` + `9 passed` Vitest):** Covers `Phase1.test.tsx`, `CreatorOSPages.test.tsx`, `VideoProducer.test.tsx`, and `EventReelStudio.test.tsx`.
