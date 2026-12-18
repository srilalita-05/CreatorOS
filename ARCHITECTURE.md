# CreatorOS AI — System Architecture

> **Tagline:** Your AI creator partner that learns and grows with you.

## 1. Architectural Overview

CreatorOS AI is a full-stack, memory-powered autonomous creator operating system built around **Google Gemini inference** and **Hindsight persistent memory**. Instead of behaving as a stateless prompt wrapper, CreatorOS AI maintains isolated, per-creator long-term memory banks in Hindsight, orchestrates specialized agents via structured JSON handoffs, persists content lifecycles in a relational database (PostgreSQL primary, SQLite local fallback), and surfaces transparent agent execution traces and memory attributions in a modern dark-navy SaaS workspace.

```mermaid
flowchart LR
    UI["React + TypeScript + Vite SPA"] -->|JWT Bearer / JSON| API["FastAPI REST API (/api/v1)"]
    API --> AUTH["JWT + Bcrypt Auth & Rate Limiter"]
    API --> ORCH["Creator Orchestrator Workflow"]
    ORCH --> MEM["Hindsight Memory Service (Retain / Recall / Reflect)"]
    ORCH --> AGENTS["8 Specialized Agents (Structured JSON)"]
    AGENTS --> GEMINI["Centralized Gemini Client (google-genai)"]
    MEM -->|Per-Creator Bank: prefix_user_id| HINDSIGHT["Hindsight Memory Server"]
    GEMINI --> GEMINIAPI["Google Gemini API"]
    API --> DB["SQLAlchemy 2.0 + Alembic (PostgreSQL / SQLite)"]
    API --> VIDEO["Video Service (FFmpeg + Whisper / Transcript Fallback)"]
```

## 2. Core User Journeys

1. **Account Registration, Security & Onboarding**
   - Creator registers (`POST /api/v1/auth/register`) or logs in (`POST /api/v1/auth/login`), receiving an HS256 JWT token.
   - 4-step Onboarding Wizard collects creator name, content niche, sub-niches, target audience, audience age range, preferred language, secondary languages, content tone, preferred formats, main platforms, posting frequency, growth goals, experience level, topics to avoid, and optional inspiration accounts.
   - Backend saves relational profile/preferences/social targets and retains durable creator onboarding facts in Hindsight under the isolated creator bank.
2. **Memory-Powered Content Studio & Cross-Platform Adaptation**
   - Creator enters a topic, selects target platforms (`YouTube`, `Instagram`, `LinkedIn`, `Facebook`, `X`), format, language, and tone.
   - Orchestrator triggers **Hindsight Recall** (or **Reflect** for deep strategy synthesis), coordinates relevant specialized agents via Google Gemini structured JSON, validates brand voice alignment, and returns tailored platform packages plus a transparent `"Memory used"` explanation and live Agent Execution Trace.
   - Creator edits, regenerates sections, saves drafts (`ContentItems` + `ContentVersions`), approves, or submits feedback.
3. **Feedback & Cross-Session Learning Loop**
   - Creator rates generated content (`1–5`), notes what worked or didn't (e.g., *"I prefer Telugu-English explanations for college students, avoid overly technical intros, give practical examples"*).
   - **Performance Learning Agent** extracts durable lessons; **Hindsight Retain** stores the lesson into the creator's isolated memory bank.
   - In subsequent sessions, Hindsight Recall surfaces those preferences so **Script Writer** and **Content Strategy** agents automatically adapt. The **Memory Before/After Proof** view makes this measurable and demonstrable live.
4. **Long-Form Video Intelligence & Repurposing**
   - Creator uploads a video (validated for extension, MIME type, file size, and UUID-sanitized path) or submits a timestamped transcript.
   - If FFmpeg and `GROQ_API_KEY` are configured, audio is extracted and transcribed using Groq Whisper (`whisper-large-v3-turbo`, `verbose_json` with segment timestamps). If FFmpeg or Groq is unavailable, the studio clearly reports the limitation and provides a working timestamped transcript workflow without fabricating timestamps.
   - **Video Intelligence Agent** selects clip candidates grounded strictly in actual transcript segment timestamps and enables boundary editing and real FFmpeg clip export when available.
5. **Content Library, Smart Calendar & Growth Analytics**
   - Full CRUD & versioning across drafts, approved items, archived items, duplicate detection, and reuse suggestions.
   - Smart Calendar clearly distinguishes `planned`, `scheduled_internal`, `submitted_external`, and `published_verified` states (never faking external social publication).
   - Analytics Dashboard clearly labels `Real DB Metrics` vs `Sample Demo Analytics`.
6. **Memory Governance & Privacy**
   - Creators can inspect their memory status, view retained memory history, distinguish stored facts vs AI-inferred observations, edit/invalidate inaccurate memories, or clear their memory bank.

## 3. Database Entities & Relationships (18 Models)

All creator-owned entities reference `users.id` (`ON DELETE CASCADE`) and enforce `user_id == current_user.id` at every API boundary.

| Entity | Table | Purpose & Key Relationships |
|---|---|---|
| `User` | `users` | Auth identity (`email`, `hashed_password`), `plan_id` FK -> `subscription_plans`, `is_demo` flag |
| `SubscriptionPlan` | `subscription_plans` | Shared plan tiers (`Free`, `Creator Pro`, `Studio`), monthly generation/video limits |
| `UsageRecord` | `usage_records` | Per-user token, agent run, and video processing counters (`user_id`, `plan_id`) |
| `CreatorProfile` | `creator_profiles` | Creator name, niche, sub-niches (JSON), target audience, age range, experience level |
| `CreatorPreference` | `creator_preferences` | Preferred/secondary languages, tone, formats, posting frequency, goals, avoided topics, inspiration accounts |
| `SocialAccount` | `social_accounts` | Target platforms (`youtube`, `instagram`, `linkedin`, `facebook`, `x`), handle, connection status (`planned_only` unless real OAuth configured) |
| `ContentIdea` | `content_ideas` | Recommended topics, relevance rationale, format, source label (`ai_suggested` / `memory_adapted`), status (`suggested`, `accepted`, `rejected`, `converted`) |
| `ContentItem` | `content_items` | Core content piece (`title`, `platform`, `content_type`, `body`, `hook`, `cta`, `hashtags`, `status`, `is_demo`) |
| `ContentVersion` | `content_versions` | Version snapshots linked to `content_items.id` (`version_number`, `body`, `change_summary`, `created_by_agent`) |
| `ContentFeedback` | `content_feedback` | Creator ratings (`1–5`), liked/disliked notes, corrective directives, `retained_in_memory` flag |
| `AgentRun` | `agent_runs` | Orchestration workflow execution (`workflow_type`, `status`, `input_summary`, `output_summary`, `memory_used_summary`, `total_duration_ms`, `error_message`) |
| `AgentMessage` | `agent_messages` | Per-agent structured handoffs (`agent_run_id`, `step_order`, `agent_name`, `status`, `input_payload`, `output_payload`, `evidence_refs`, `validation_warnings`, `duration_ms`) |
| `MemoryEvent` | `memory_events` | Audit log of Hindsight operations (`operation`: `retain`/`recall`/`reflect`/`curate`/`delete`, `bank_id`, `status`, `hindsight_synced`, `fact_type`, `summary`, `metadata_json`) |
| `UploadedVideo` | `uploaded_videos` | Validated upload metadata (`safe_filename`, `original_filename`, `mime_type`, `size_bytes`, `duration_seconds`, `processing_status`, `pipeline_notes`) |
| `VideoTranscript` | `video_transcripts` | Linked to `uploaded_videos.id`: `full_text`, `segments_json` (`start`, `end`, `text`), `language`, `transcription_source` |
| `VideoClip` | `video_clips` | Linked to `uploaded_videos.id`: `title`, `start_seconds`, `end_seconds`, `hook`, `caption`, `platform`, `clip_file_path`, `export_status` |
| `ContentSchedule` | `content_schedules` | Calendar scheduling (`content_item_id`, `platform`, `scheduled_for`, `lifecycle_status`: `planned` / `scheduled_internal` / `submitted_external` / `published_verified`) |
| `AnalyticsRecord` | `analytics_records` | Performance metrics (`content_item_id`, `platform`, `views`, `likes`, `comments`, `shares`, `saves`, `watch_time_seconds`, `ctr_percent`, `is_sample_demo`) |

## 4. Phased Implementation Checklist

- **Phase 1 — Foundation:** Project structure, `.env.example`, PostgreSQL/SQLite config, 18 SQLAlchemy models + Alembic migration, Bcrypt + JWT auth, 15-field Onboarding wizard, Dashboard UI, Phase 1 tests.
- **Phase 2 — Hindsight + Groq Core:** Centralized Groq client (model validation, JSON mode, retries, telemetry), Hindsight service (`retain`, `recall`, `reflect`, `list_memories`, `update_memory`, `clear_bank_memories`), per-user bank isolation, Memory Inspector & Before/After Proof UI, Phase 2 tests.
- **Phase 3 — Autonomous Multi-Agent System:** State-machine Orchestrator (`pending` -> `running` -> `completed` / `failed` / `needs_review`), 8 specialized agents with structured JSON schemas, Agent Control Center live pipeline view, Phase 3 tests.
- **Phase 4 — Creator Workspace, Video & Growth:** AI Content Studio, Cross-Platform Generator, Video Intelligence Studio (FFmpeg + Groq Whisper + honest timestamped transcript fallback), Content Library (search/filter/versioning/duplicate check), Smart Calendar, Growth Analytics, Feedback Learning Loop, Phase 4 tests.
- **Phase 5 & Final — Polish, Security, Evaluation & Hackathon Readiness:** Security hardening, rate limiting, Demo account (`demo@creatoros.ai`) + Reset button, Stateless vs Memory-Enabled reproducible evaluation suite, complete hackathon docs (`README.md`, `DEMO_SCRIPT.md`, `TEST_REPORT.md`, `THIRD_PARTY_NOTICES.md`), clean end-to-end verification.
