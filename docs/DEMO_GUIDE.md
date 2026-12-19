# CreatorOS AI — Demo Script & Judging Presentation Guide

Walkthrough and slide outline for demonstrating **CreatorOS AI** by **Team Hope**.

---

## Pre-Demo Setup
1. Start services locally (`uvicorn app.main:app --port 8000` + `npm run dev` on `5173`) or via Docker Compose (`http://localhost:3000`).
2. Confirm `.env` includes `GEMINI_API_KEY` (`GEMINI_MODEL=gemini-3.1-flash-lite`) and optionally `GROQ_API_KEY`, `COVERR_API_KEY`, and a running Hindsight server (`HINDSIGHT_API_URL=http://localhost:8888`).
3. Click **Launch Live Hackathon Demo Account** (`demo@creatoros.ai`) or reset state cleanly via **Reset Demo** on the Dashboard.

---

## Part 1: 5-Minute Live Demo Script

### Minute 1 — The Problem & Onboarding Context
- **Narrative:** Standard AI assistants forget your niche, tone, language, and rejected formats after every chat.
- **On Screen:** Open `/auth`, log into the Demo account (or register a new creator), and show the **Creator Dashboard** (`creatoros_user_<id>` memory bank isolation and live integration status).

### Minute 2 — Stateless Baseline ("Before")
- **On Screen:** Open **Hindsight Memory (`/memory`)** -> **Before vs. After: Cross-Session Memory Adaptation**.
- Run: *"Create an Instagram Reel idea about using AI tools effectively"*.
- Point out **Session 1 (Stateless Baseline):** Generic formal English productivity pitch.

### Minute 3 — Feedback Learning (`Retain`)
- **Talking Point:** Instead of pasting boilerplate constraints on every future prompt, the creator leaves natural feedback:
  *"I prefer Telugu-English explanations. Avoid overly technical introductions. Give practical examples for college students."*
- **On Screen:** Inspect the persisted entry in **Memory Operations Audit Trail / Live Bank Records** alongside credential sanitization.

### Minute 4 — Cross-Session Adaptation (`Recall` & `Reflect`)
- **On Screen:** Trigger **Session 2 (Memory-Adapted)** and show the conversational Telugu-English hook, college exam/PDF example, **Retrieved Memory** badge, and **What Changed & Why** explanation.

### Minute 5 — Multi-Agent Execution & Event Reel Studio
- **AI Content Studio (`/studio`):** Generate a multi-platform campaign (`YouTube`, `Instagram`, `LinkedIn`, `X`) and highlight the transparent Agent Execution Trace (`Hindsight Recall -> CreatorIntelligence -> ScriptWriter -> PlatformAdaptation -> BrandVoice -> Hindsight Retain`).
- **Video Studio (`/video`):**
  - Show **Event Reel Agent**: drop 5 raw hackathon/event clips + optional voiceover/logo, inspect Gemini Vision scene analysis + `EventDirectorAgent` storyboard, toggle `fit_blur` framing and audio modes, and preview/download rendered MP4 + SRT.
  - Mention **AI Video Producer** (Edge TTS + Coverr) and **Repurpose Video** (timestamp-anchored clipping).
- **Calendar & Analytics (`/calendar`, `/analytics`):** Highlight engineering honesty (`scheduled_internal` vs external publication, and explicit `Sample Demo Analytics` vs real logged metrics).

---

## Part 2: 10-Slide Judging Presentation Outline

1. **Problem & Motivation:** Creators waste hours re-explaining style and voice to amnesiac chatbots; event organizers sit on unedited raw clips.
2. **Gaps in Existing Tools:** Prompt stuffing decays across sessions; copy-paste AI blasts identical posts across platforms; naïve clippers guess timestamps or blind-crop coding demos.
3. **CreatorOS AI Solution:** Full-stack memory-driven multi-agent studio combining **Hindsight**, **Google Gemini**, **Edge TTS**, **Coverr**, **Groq Whisper**, and **FFmpeg**.
4. **Orchestration Architecture:** Central state-machine orchestrator coordinating 10 specialized Pydantic-typed agents (8 content/growth + `SceneUnderstandingAgent` & `EventDirectorAgent`).
5. **Hindsight Memory Architecture:** Isolated per-creator banks (`{prefix}_user_{id}`) with explicit `Retain`, `Recall`, `Reflect`, inspect/curate controls, and SQL fallback when offline.
6. **Multimodal AI & Audio Stack:** `gemini-3.1-flash-lite` structured JSON & image-frame understanding, conditional Groq Whisper speech transcription (auto-skipping silent clips), and `edge-tts` voice synthesis.
7. **Live Memory Adaptation Proof:** Side-by-side Session 1 vs Session 2 comparison with traceable `"Memory used"` badges.
8. **Event Reel Production Agent:** Automated keyframe extraction, intelligent EDL sequencing, `fit_blur` demo framing, intro/outro branding cards, synchronized `.ass`/`.srt` captions, and 4 strict FFmpeg audio modes.
9. **Architecture Integrity & Security:** 25 SQLAlchemy tables (`4` Alembic migrations), JWT logout revocation (`revoked_tokens`), strict per-user `404` isolation, chunked streaming uploads, and secret redaction.
10. **Verification & Roadmap:** Verified across backend Pytest suites (`40` tests across Phases 1–9E) and frontend Vitest/Vite build (`9` tests, `0` TS errors), ready for OAuth publishing & Redis multi-worker scaling.
