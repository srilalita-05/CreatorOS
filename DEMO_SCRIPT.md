# CreatorOS AI — 5-Minute Hackathon Demo Script

## Pre-Demo Checklist
1. Ensure Backend (`uvicorn app.main:app --port 8000`) and Frontend (`npm run dev` on port `5173`) are running.
2. Verify `.env` has `GEMINI_API_KEY` (`GEMINI_MODEL=gemini-3.1-flash-lite`) and `HINDSIGHT_API_URL` running (`http://localhost:8888` or Hindsight Cloud) for live LLM & memory sync.
3. Optional reset: click **Reset Demo** on Dashboard or `POST /api/v1/demo/reset` before presenting.

---

## Minute 1 — The Problem
- **Talking Point:** Ordinary AI assistants suffer from creative amnesia. Creators repeat their niche, audience, tone, language (e.g., Telugu-English), and avoided topics in every new chat, receiving generic corporate outputs.
- **On Screen:** Open `/auth` → highlight **CreatorOS AI** architecture cards, then either register a fresh creator or click **Launch Live Hackathon Demo Account** (`demo@creatoros.ai` / `DemoCreator123!`).

## Minute 2 — First Interaction (Baseline vs. Creator Profile)
- **Talking Point:** Show the Creator Dashboard (*"Your creator agent is learning about you and helping you grow"*), isolated Hindsight memory bank ID (`creatoros_user_<id>`), and Gemini model status.
- **On Screen:** Navigate to **Hindsight Memory (`/memory`)** → inspect the **Before vs. After: Cross-Session Memory Adaptation** panel. Click **Run Live Before & After Proof** with the prompt:
  - *"Create an Instagram Reel idea about using AI tools effectively"*
- Point out **Session 1 (Stateless Baseline)**: generic formal English AI productivity pitch.

## Minute 3 — Memory Learning (Retain)
- **Talking Point:** Instead of editing manually forever, the creator gives natural corrective feedback:
  - *"I prefer Telugu-English explanations. Avoid overly technical introductions. Give practical examples for college students."*
- **On Screen:** Show the retained memory record in **Memory Operations Audit Trail** / **Live Hindsight Bank Records**, highlighting bank isolation (`creatoros_user_<id>`) and secret-filtering safeguards.

## Minute 4 — Second Session Adaptation (Recall & Reflect)
- **Talking Point:** In a completely fresh session, CreatorOS calls **Hindsight Recall** (and **Reflect** for strategic synthesis) before invoking Gemini agents.
- **On Screen:** Show **Session 2 (Memory-Adapted)** directly next to Session 1: conversational Telugu-English hook, zero technical jargon intro, practical college exam/PDF example, plus the transparent **Retrieved Memory** and **What Changed & Why** explanation.

## Minute 5 — Autonomous Multi-Agent Workflow & Creator Workspace
- **Talking Point:** CreatorOS goes beyond ideas into end-to-end execution:
  1. Open **AI Content Studio (`/studio`)** → generate a cross-platform package (`Instagram`, `YouTube`, `LinkedIn`, `X`) and show the **Agent Execution Trace** (`Creator Request → Hindsight Recall → CreatorIntelligence → ScriptWriter → PlatformAdaptation → BrandVoice → Hindsight Retain`).
  2. Open **Video Intelligence (`/video`)** → show transcript segments strictly anchoring clip start/end boundaries on the editable timeline.
  3. Open **Smart Calendar (`/calendar`)** and **Growth & Learning (`/analytics`)** → emphasize honest status boundaries (`scheduled_internal` vs verified publication, and clearly labeled `Sample Demo Analytics` vs real logged metrics).
