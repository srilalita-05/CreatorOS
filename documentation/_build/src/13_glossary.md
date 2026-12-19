# 14. Glossary

| Term | Meaning in CreatorOS AI |
|---|---|
| **Agent** | One of eight specialized backend classes that builds a prompt, calls Gemini for structured output, validates it with Pydantic, and returns an `AgentHandoff`. Examples: ScriptWriterAgent, BrandVoiceAgent, VideoIntelligenceAgent. |
| **AgentRun / AgentMessage** | Database records of one orchestrated workflow and each step/agent handoff inside it. Used by the Agent Control Center and trace UI. |
| **Alembic** | Database migration tool. Three revisions exist: initial schema (`4fa6bb0bdfd2`), revoked tokens (`9c1f2a7b3d4e`), and generated audio/video projects (`b4d2e8a1c7f0`). |
| **API prefix** | All application routes are mounted under `/api/v1`; shorter paths in the document omit this prefix. |
| **Background render** | In-process asyncio task started by `POST /video-studio/projects/{id}/render`. It downloads stock clips, builds the timeline, runs FFmpeg, and updates `video_projects`. It is not a durable queue and is lost on backend restart. |
| **Bank (Hindsight)** | Per-user memory container named `{HINDSIGHT_BANK_ID_PREFIX}_user_{user_id}` (for example `creatoros_user_12`). |
| **Before/After proof** | Memory page demonstration that runs a stateless answer, stores feedback, recalls it, and generates a memory-adapted answer. |
| **Capabilities endpoint** | Readiness endpoints such as `GET /health`, `/video/capabilities`, `/video-studio/capabilities`, `/stock-videos/capabilities`, and memory model-status endpoints that report configuration/dependency flags. |
| **Clip (video)** | Either an uploaded-video suggested segment (`video_clips`) in Repurpose Video or a selected stock clip object stored in `video_projects.selected_clips_json` in AI Video Producer. |
| **ContentItem** | Saved draft/approved/archived content record (script or platform package) in `content_items`; owned by a user and optionally linked to an idea and agent run. |
| **ContentVersion** | Immutable snapshot appended whenever a ContentItem is saved, edited, or regenerated. |
| **Coverr** | External stock video provider integrated through its Stock Videos API (`x-api-key` header). Search results carry `Videos by Coverr` attribution and resolution metadata. |
| **CSP** | Content-Security-Policy response header set by nginx; restricts scripts, styles, images, media, and connections, and allows Coverr/CDN preview media. |
| **Demo user** | Seeded account with `is_demo=true`; can reset its own workspace via `/demo/reset`. Demo login is public by design. |
| **Edge TTS** | Microsoft Edge online neural text-to-speech service used through the `edge-tts` SDK to synthesize narration MP3s. No project API key is used. |
| **FFmpeg / ffprobe** | Local media executables invoked by the backend for duration probing, audio extraction, clip trimming, and final video assembly. FFmpeg is required for clip export and video render. |
| **GeneratedAudio** | Row in `generated_audio` describing one narration MP3 (title, source text, voice, language, rate, pitch, file path, size, duration, status, error). Linked optionally to a content item and to video projects. |
| **Hindsight** | External persistent-memory service accessed through `hindsight-client`; stores facts, decisions, and lessons per user. Local fallback uses relational profile/preferences/recent feedback when unavailable. |
| **JWT / `jti`** | JSON Web Token used for authentication. `jti` is a unique token ID stored in `revoked_tokens` on logout to revoke it before expiry. |
| **Live mode vs preview fallback** | Live mode calls Gemini. Preview/offline fallback (`allow_preview_fallback`) produces clearly labelled structural placeholder output when Gemini is missing or fails, only when the caller opts in. |
| **MemoryEvent** | Local audit row in `memory_events` recording memory operations and whether Hindsight synced. It is not a full copy of remote memory contents. |
| **Orchestrator** | `workflows/orchestrator.py`, which selects a workflow pipeline, runs agents sequentially, manages memory recall/reflect/retain, persists run/message rows, and records usage. |
| **Plan** | Seeded subscription row (`free`, `creator_pro`, `studio`) with display limits/prices. No billing or quota enforcement exists. |
| **Provider (stock)** | Modular stock video provider class. Only `coverr` is registered in the current code. |
| **Repurpose Video** | The `/video?tab=repurpose` tab for uploading media or importing a transcript, analyzing clips, editing bounds, and exporting clips. `/video` defaults to **AI Video Producer** unless `tab=repurpose` is set. |
| **Scene extraction** | `POST /stock-videos/extract-scenes`: splits a script/content item into up to 8 scene texts and produces short Coverr search queries via Gemini, with local keyword fallback. |
| **SSRF** | Server-Side Request Forgery. The stock clip downloader restricts URLs to HTTPS Coverr hosts, checks DNS results against non-public IP ranges, disables automatic redirects, limits hops, and caps download size to reduce SSRF risk. |
| **UsageRecord** | Row in `usage_records` recording actions such as `agent_run`, `llm_tokens`, `tts_audio`, `tts_audio_regen`, `video_assembly`, and `video_process`. Some dashboard totals are all-time even when labelled monthly. |
| **VideoProject** | Row in `video_projects` holding title, script, optional content/audio links, aspect ratio, transition, selected clip JSON, attribution summary, status/progress, output metadata, and error message. |
| **VideoProducerStudio** | Frontend component implementing the AI Video Producer: script/audio/project controls, scene suggestions, Coverr search, clip selection, render polling, final preview/download, and Video Credits. |
| **Worker / queue** | A separate process that consumes jobs from a durable queue. CreatorOS has **no external worker or queue**; only agent requests and an in-process asyncio render task. |
| **`allow_preview_fallback`** | Request flag on generation endpoints that permits clearly labelled preview output when Gemini is missing/fails; when off, missing Gemini returns `503`. |

<!-- END-GLOSSARY -->
