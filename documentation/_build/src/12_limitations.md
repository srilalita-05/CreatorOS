# 13. Limitations, Technical Debt, and Future Improvements

This chapter states what CreatorOS does **not** do, where the current implementation has deliberate shortcuts or rough edges, and what should be improved next. Each limitation is based on code or configuration inspected in the current working tree; it is not a roadmap promise.

## 13.1 Product scope limitations

| Area | Current limitation | Evidence | Possible improvement |
|---|---|---|---|
| External publishing | No OAuth or posting API integration for YouTube, Instagram, LinkedIn, X, or Facebook. Calendar entries are internal plans only; routes reject fake external publication states. | `routes/calendar.py`, Feature F14 | Add platform OAuth, publishing jobs, and status webhooks with real verification. |
| Real analytics | No social platform analytics sync. Metrics are manually logged or demo samples marked `is_sample_demo=true`. | `routes/analytics.py`, `services/demo_service.py` | Add official analytics connectors and data-refresh scheduling. |
| Billing and quotas | Plans (`free`, `creator_pro`, `studio`) and usage records exist, but no payment flow, subscription management, or quota enforcement exists. "Monthly" dashboard counts are actually all-time. | `services/plan_seed.py`, `services/dashboard_service.py`, routes | Add billing provider integration and enforce limits server-side. |
| Admin and teams | No admin role, user management, moderation, organisations, or sharing. Only `is_demo` exists. | `models/user.py`, routes | Add explicit role/permission model only if multi-user teams are needed. |
| Account recovery | No password reset, email verification, MFA, refresh tokens, or logout-all-sessions. JWT lifetime defaults to 24 hours. | `routes/auth.py`, `core/security.py`, `AuthContext.tsx` | Add verification/reset/refresh flows and shorter-lived access tokens. |
| Real-time UI | No WebSocket/SSE streams. Agent calls are request/response; only video render status uses polling (1.2 s interval). | Frontend pages, `VideoProducerStudio.tsx` | Add SSE/WebSocket progress with backoff and reconnect handling if needed. |
| General agent tools | Agents generate structured text/JSON; they do not call tools or perform actions. Media generation is done by dedicated backend services on explicit user requests. | `agents/`, `workflows/orchestrator.py` | If tool use is added, require explicit allowlists, human approval, sandboxing, and audit logs. |

## 13.2 Media pipeline limitations

### 13.2.1 Narration

- **Online dependency:** Edge TTS requires outbound internet access to Microsoft's service. There is no offline/local TTS fallback. `GET /health` and `/video-studio/capabilities` always report `edge_tts_available: true` without testing connectivity; failures appear on voice listing or synthesis.
- **Static default voice name:** `EDGE_TTS_DEFAULT_VOICE` exists in settings and Compose, but runtime code does not read it. The frontend defaults to `en-US-AriaNeural`; changing the env variable currently does not change the UI default.
- **Limited UI controls:** the UI exposes locale, voice, speech speed slider (`-30%` to `+40%`, step 5), title (non-compact mode only), and text. It always sends `pitch: "+0Hz"`. The API allows pitch `-50Hz` to `+50Hz` and rate `-50%` to `+100%`.
- **No delete/reuse management UI:** `DELETE /audio/{id}` and `GET /audio/{id}` are API-only. The compact Studio panel hides the saved-narration selector and title field. The Producer shows up to 50 recent narrations; there is no pagination or search.
- **Text/filename limits:** narration text is capped at 15,000 characters (`EDGE_TTS_MAX_CHARS`), title at 255, and generated MP3 filenames are UUID-based on disk with sanitized download names. Very long scripts must be split manually.
- **Editing projects after regenerating audio:** regenerating replaces the MP3 and updates the row; any project linked to that audio uses the new file/duration on the next render. There is no version history for narrations.
- **No captions/subtitles:** narration audio is not transcribed back into caption files, and the renderer does not burn in text or subtitles.

### 13.2.2 Stock video and scenes

- **Single provider and key requirement:** only the Coverr provider is registered. Without `COVERR_API_KEY`, stock search fails with `503` and the Producer cannot add clips through the UI. Building a modular provider registry exists, but no second provider is implemented.
- **Search normalization limits:** the backend requests `urls=true`, `filter=is_premium:false`, zero-based page, page size up to 100, and sort `popular|trending|date`. The UI does not expose sort; it sends query, orientation (when not `all`), page, and `per_page=9`. Search filters `square` and durations client-side; portrait/landscape use server filters plus local re-checks. Results depend on Coverr metadata shape and may be fewer than `per_page` when filters remove local hits.
- **Cache is in-memory:** search cache TTL defaults to 1 hour with up to 200 entries per backend process; it resets on restart and is not shared across workers. It is keyed by hashed API key, query, orientation, sort, page, per-page, and duration filters.
- **Browser-hosted previews:** the backend returns metadata only; thumbnails/videos are loaded from Coverr/CDN origins under CSP. If Coverr/CDN is blocked by a corporate proxy or its URLs expire, previews break even though metadata exists. The CSP allowlist includes shared Google Storage domains (`storage.googleapis.com`, `storage.cloud.google.com`) in addition to Coverr domains.
- **Limited selection:** a project holds at most 15 clips. There is no local stock library, favorites, collections, custom upload into the Producer, or trim-before-select editing. Clip ordering uses move-earlier/move-later buttons, not drag-and-drop.
- **Attribution is stored as text:** `Videos by Coverr` and per-source URLs are stored and displayed in the Video Credits panel. The backend does not verify that rendered output includes on-video attribution; credit display is in the UI/summary and metadata, not burned into the MP4.
- **Clip source URL validation:** project save only accepts HTTPS URLs on initial Coverr hosts. Download redirects allow Google storage suffixes and up to four hops. See Chapter 12 for SSRF/DNS-rebinding residual risk.
- **Download telemetry:** a successful clip download sends a non-fatal PATCH to Coverr's download-stats endpoint with a 5 s timeout. If that fails, the render continues and no retry/telemetry record is kept locally.

### 13.2.3 AI Video Producer and rendering

- **In-process background task:** rendering uses `asyncio.create_task` inside the backend process with an in-memory per-project lock and active-task map. A restart/crash loses active work; the project row can remain `queued`, `downloading_clips`, or `rendering`, which blocks edit, re-render, and delete with `409`. There is no automatic recovery, durable queue, or external worker.
- **No cancel or retry controls:** the UI has **Generate Final Video**, a progress bar, preview, and download, but no cancel button, retry button, project delete, or duplicate-project action. Delete project/audio endpoints are API-only. Deleting audio is not blocked during active rendering.
- **No concurrency/resource quotas:** the render route is rate-limited at 30 requests/min per client host, but a user can start multiple projects rendering concurrently. Each render can download up to 15 clips of 80 MB each, use temporary disk, and run FFmpeg up to 240 seconds. There is no per-user concurrency cap, global queue, disk quota, or CPU/memory limit.
- **FFmpeg required:** rendering returns `422` without FFmpeg. Docker installs it; local hosts need FFmpeg and ffprobe. Without FFmpeg, narration duration falls back to Edge TTS boundary estimates and clips cannot be exported or assembled.
- **Automatic editing only:** the timeline plan automatically trims clips proportionally (water-filling) when total footage covers narration, or loops them in order when footage is shorter. Per-clip start/end trimming, manual timing, speed changes, Ken Burns/zoom effects, and audio ducking are not supported.
- **Limited output styles:** aspect ratios are only `9:16` (1080×1920), `16:9` (1920×1080), and `1:1` (1080×1080). Transitions are only `crossfade` (0.5 s or reduced when segments are short) and `none` (concat). Output is always H.264/AAC MP4 at 30 fps (`libx264`, veryfast, CRF 22, AAC 192k, 44.1 kHz, `+faststart`). There is no background music track, text overlay, logo/watermark, or caption option.
- **Project list and schema limits:** `GET /video-studio/projects` returns the latest 40 projects with no pagination. Title must be 2–255 chars (UI falls back to `Untitled Narrated Video` if blank); script text max 15,000 chars; clips max 15; audio/track titles max 255. `PATCH` cannot explicitly clear `content_item_id` (only `clear_audio` exists for audio).
- **Preview/download mechanics:** download/preview files require Bearer auth, so the UI fetches blobs with `fetchAuthorizedBlobUrl`/`downloadAuthorizedFile`. Object URLs are revoked on cleanup. Axios/request timeouts are 45 s; polling ignores transient errors and has no maximum duration, so a stuck active row keeps polling until the page closes.
- **Secrets/error detail:** coverr parameter errors and FFmpeg stderr (last 280 chars) can be included in error messages/`error_message`, which may expose upstream details to the project owner.

## 13.3 Existing workspace and platform limitations

- **Video upload memory use:** the upload route reads 1 MB chunks and aborts at the size limit, but still collects accepted bytes in memory before writing. Concurrent uploads up to 100 MB each can pressure memory. No antivirus or media content scanning.
- **No video management/cleanup:** there is no delete endpoint for uploaded videos, transcripts, or clips; re-analysis replaces clip rows but not old exported files. Uploads and clips persist on disk volumes.
- **Memory editing UI gaps:** some memory/API capabilities have no UI controls (editing memory text, setting some flags, viewing all raw fields). Content ideas have no delete endpoint. Analytics records cannot be edited or deleted after logging. `updated_strategy` from Performance Learning is stored/returned at the API layer but not displayed on the Analytics page.
- **Pagination:** many lists use fixed limits (content/ideas, memory inspect, agent runs, audio 50, projects 40) rather than full pagination. The Library search fires on each keystroke without debounce.
- **Frontend robustness:** no `ErrorBoundary`; no global 401 redirect interceptor; `localStorage` JWT; CSP allows inline styles and Google Fonts; `connect-src` allows localhost backend URLs in the nginx config.
- **Rate limiting:** in-memory per-process, keyed by socket peer; behind nginx all users share the proxy address bucket. Resets on restart, not shared across workers, no account lockout. Some routes are not limited (file streaming, project/audio CRUD, logout, upload, memory tools, feedback).
- **Docker and infrastructure:** no `.dockerignore`; backend runs as root; Postgres and backend ports are published on all host interfaces; Postgres password fallback exists; Hindsight image uses `latest`; no TLS/HSTS locally. No automated backup/restore, health-based restart orchestration beyond Compose's Postgres health dependency, or monitoring.
- **Browser/API timeouts:** Axios 45 s; nginx proxy 180 s; Gemini/Groq/Edge TTS 45 s; FFmpeg trim 120 s; assembly 240 s; Hindsight 20 s; Coverr 20 s. Long multi-agent requests can time out in the browser while still completing on the server. A 240 s FFmpeg render runs in the background, so it avoids browser request timeout, but a server restart still loses it.
- **Internationalization/accessibility:** UI text is English only; language preferences flow into prompts (for example Telugu-English). No automated accessibility audit was done; compact panels use small text sizes.
- **Testing scope:** backend tests (29) and frontend tests (7) mock external SDKs/services. They do not prove live Gemini, Groq, Hindsight, Edge TTS, Coverr, real FFmpeg media processing, multi-user concurrency, or Docker Compose behavior. FFmpeg and Docker were unavailable on the documentation host; live external services were not called.
- **Documentation and legacy code drift:** older notes mention Groq for text generation, 18 models, or Pixabay stock media; current working-tree code is `Edge TTS + Coverr + FFmpeg` with 21 mapped tables. See Appendix C for the discrepancy list.

## 13.4 Priority improvements

| Priority | Improvement | Why |
|---|---|---|
| P1 | Durable render queue/worker with cancel, retry, stale-job recovery, and per-user concurrency/disk limits | Prevents lost renders, permanently blocked projects, and resource exhaustion. |
| P1 | Persistent/shared rate limiting with trusted client IP, account lockout, and enforced plan quotas | Current limiter is easy to bypass with restarts/workers and shared-proxy issues; costly AI/media calls have no user budget enforcement. |
| P1 | Production hardening: TLS/HSTS, `.dockerignore`, non-root containers, restricted ports, no default DB password, pinned image tags | Closes deployment-level gaps before shared/public use. |
| P2 | Add per-clip trim/reordering UX, subtitles/captions, optional background music, more transition/aspect options, and project delete/cancel/retry UI | Brings the Producer closer to a usable creator workflow. |
| P2 | Snapshot or lock narration audio during render; block audio deletion while a render uses it | Prevents mid-render failures and data races. |
| P2 | Harden outbound media downloads with IP pinning, narrow redirect hosts, malware/media scanning, and CPU/memory limits for FFmpeg | Reduces SSRF/DNS-rebinding and media-parser risk. |
| P2 | Frontend `ErrorBoundary`, centralized 401 handling, debounced search, pagination/load-more | Improves reliability and usability. |
| P3 | Add more stock providers or a local licensed asset library; expose sort/filter controls and attribution export file | Increases footage choice and compliance convenience. |
| P3 | Add refresh tokens/short-lived access tokens, password reset/MFA, and account deletion | Improves account security and control. |
| P3 | Add CI dependency/image scans, live integration tests (mocked vs real gated), and restore/backup procedures | Makes quality and operations repeatable. |

<!-- END-LIMITS -->
