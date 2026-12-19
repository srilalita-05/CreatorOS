# 11. Error Handling, Failure Modes, and Troubleshooting

This chapter explains how CreatorOS reports errors, what each status code means in this codebase, what happens to saved data when a call fails, and how to diagnose common setup and runtime problems. It follows the route handlers, exception classes, frontend `extractApiError`, and the service code as inspected in the current working tree.

## 11.1 Error-handling architecture

| Layer | Mechanism | What the user sees |
|---|---|---|
| Request validation | FastAPI / Pydantic v2 validates path, query, and JSON body. Invalid types, missing fields, wrong enum values, or pattern mismatches return `422` with FastAPI's `detail` array. | Frontend `extractApiError` turns validation arrays into readable messages or a toast. |
| Route checks | Routes raise `HTTPException(status_code=..., detail="...")` for ownership (`404`), active-render conflicts (`409`), missing configuration/preconditions (`503`, `422`, `400`), and rate limits (`429`). | Toast, inline error panel, or form alert, depending on the page. |
| LLM client errors | `GeminiServiceError` and Groq client exceptions have typed `status_code` values (`401`, `404`, `429`, `502`, `503`, `504`). Routes either map the status or surface a generic message. | Error banner/toast; some routes still return `200` with explicit fallback labels. |
| Background video render | The render route returns `202` before work completes. Later failures update `video_projects.status="failed"` and `error_message`; the frontend sees the failure on its next poll and shows a toast. | Error toast/message while selections remain for retry. |
| Unhandled exceptions | `main.py` registers a global `Exception` handler that logs the exception type and traceback for operators and returns `500 {"detail": "An internal server error occurred. Check server logs for details."}`. | Generic error text; no stack trace or secret in the response. |
| Frontend request errors | `extractApiError(err, fallback)` reads Axios error responses and normalizes strings, arrays, or `detail` objects; network failures use the fallback text. | Toast message or inline alert. |
| Missing optional integrations | Hindsight/Gemini/Groq/FFmpeg/Coverr availability is checked or caught; some features use labelled preview fallback or keyword fallback, or return explicit `503`/`422`. | Capability banner, offline badge, or explicit configuration message. |

**Important:** A failed HTTP request does not always mean nothing changed. `AgentRun` and `AgentMessage` rows commit step by step, upload rows can be created before transcription fails, and video assembly commits `queued` before returning `202`. Check the relevant list or trace before retrying.

## 11.2 Status codes used by CreatorOS

| Status | Typical meaning in this project | Examples |
|---|---|---|
| `200` | Success, sometimes with truthful failure flags | Memory operations with `hindsight_synced=false`; demo reset/fallback notes; health `status="degraded"`; download/preview files. |
| `201` | Resource created | Register, upload, transcript import, content generation, idea generation, generated audio, video project. |
| `202` | Background work accepted | `POST /video-studio/projects/{id}/render`. Work is not finished yet. |
| `400` | Logical or parameter error detected by route/service | Empty audio text, invalid TTS voice/rate/pitch, empty scene script, invalid clip URL/host/provider, missing/unready audio for render, no clips for render, Coverr rejecting parameters. |
| `401` | Missing/invalid/revoked token or invalid service key mapped from an LLM client | Protected route without a valid Bearer token; invalid Gemini key on some routes. |
| `403` | Authenticated but not allowed | Non-demo caller trying `POST /demo/reset`; calendar guard for unsupported external publication state. |
| `404` | Resource missing or not owned | Cross-user IDs on content, memory, audio, projects, or video; missing file on disk for download endpoints; missing content item for scene extraction. |
| `409` | State conflict | Duplicate email; unfinished audio/video download; editing/deleting/rendering a project while it is `queued`, `downloading_clips`, or `rendering`. |
| `413` | Upload too large | Multipart upload exceeds `MAX_UPLOAD_MB` while reading chunks. |
| `422` | Schema/request validation failure, or render precondition FFmpeg missing | Invalid request field/type; unsupported media upload validation; FFmpeg unavailable when starting a render; Edge TTS returned no audio for the text/voice. |
| `429` | Rate limit reached | Local in-memory limiter for selected routes, or Coverr API rate limit mapped from upstream `429` (`Retry-After` may be included in the message). |
| `500` | Unexpected server error | Unhandled exception caught by the global handler; response is generic. Check server logs. |
| `502` | Upstream service error | Gemini/Groq failures, Coverr authentication/upstream/invalid payload, Edge TTS synthesis failure, missing Hindsight upstream behavior in specific tools. |
| `503` | Service not configured/unavailable | Missing Gemini key with fallback off; missing `COVERR_API_KEY`; Coverr connection failure; Edge TTS voice catalog unavailable when no cache exists; Hindsight connection failures for some calls. |
| `504` | Upstream timeout | Gemini, Groq, Coverr, or Edge TTS timeout mapped by the client. |

## 11.3 New media pipeline error behavior

### 11.3.1 Edge TTS narration

| Failure | HTTP result | Data effect | Recovery |
|---|---|---|---|
| Content item not owned/missing | `404` "Referenced script/content item not found." | No audio row or file | Use an owned content item or send `text`. |
| Text empty after fallback composition | `400` | No row/file | Add a hook/body/CTA or explicit text. |
| Text exceeds `EDGE_TTS_MAX_CHARS` (15,000) | Schema `422` if >15,000 at request; service `400` if validation still triggers | No row/file | Shorten text. |
| Invalid voice format or not in available voice catalog | `400` | No row/file | Choose a voice from `GET /audio/voices`. |
| Rate outside `-50%` to `+100%`, or pitch outside `-50Hz` to `+50Hz` | `400` (format mismatch is `422`) | No row/file | Use the UI slider (`-30%` to `+40%`) or valid values. |
| Voice catalog refresh times out/fails but stale cache exists | Request continues with cached voices | No catalog loss | None needed. |
| Voice catalog fails with no cache | `503`/`504` from `/audio/voices` | Panel shows toast; no generate | Check backend outbound internet/proxy and retry. |
| Edge TTS produces no audio (`NoAudioReceived`) | `422` | No row/file | Try different text/voice. |
| Edge TTS upstream failure, empty file, or unexpected error | `502` | Temporary file removed; no row created (generate) or old row/file kept (regenerate) | Retry later. |
| Edge TTS exceeds `EDGE_TTS_TIMEOUT_SECONDS` (45 s) | `504` | Temporary file cleaned | Retry with shorter text. |
| Missing file at preview/download | `409` if status/path not ready; `404` if file missing on disk | `audio_ready=false` at serialization if file missing | Regenerate audio or check `AUDIO_EXPORT_DIR` volume. |
| Rate limit exceeded (`media_tts`, 60/min) | `429` from the local limiter | No new request handled | Wait for the 60-second window. |

Notes:
- `Generate` creates the database row only after successful synthesis and duration probing. `Regenerate` updates the existing row only after synthesis succeeds and deletes the old MP3 only when the new path differs.
- Usage records (`tts_audio`, `tts_audio_regen`) are written only on success.
- Voice-list failures are distinct from synthesis failures; the UI loads `/audio/voices` on mount and shows an error toast if it fails.

### 11.3.2 Coverr stock video and scene extraction

| Failure | HTTP result | Data effect | Recovery |
|---|---|---|---|
| `COVERR_API_KEY` empty | `503` "COVERR_API_KEY is not configured..." | No search call made | Add key to backend env/root `.env` and restart. |
| Unknown provider name in query/body | `400` "Stock video provider ... is not enabled. Active provider: coverr." | No project/clip save | Omit `provider` or use `coverr`. |
| Coverr rejects query/page parameters (400/422) | `400` with truncated body text | No results | Adjust query/filters. |
| Coverr auth failure (401/403) | `502` "Coverr API authentication failed. Verify COVERR_API_KEY in .env." | No results | Replace invalid/revoked key. |
| Coverr rate limit | `429` "Coverr API rate limit exceeded. Retry after ..." | No results | Wait for `Retry-After` or quota reset. |
| Coverr timeout | `504` "Coverr API request timed out." | No results | Retry; check network. |
| Coverr connection/DNS error | `503` "Could not connect to Coverr API." (request details sanitized) | No results | Check backend internet access/DNS. |
| Coverr upstream HTTP error or invalid JSON/schema | `502` | No results | Retry; check Coverr service status. |
| Local `media_stock` limiter | `429` | No search/extraction | Wait 60 seconds. |
| Scene extraction with no script or empty content fields | `400` | No LLM call | Provide `script_text` or non-empty owned content item. |
| Scene extraction with content item missing/not owned | `404` | No LLM call | Use owned content item. |
| Gemini failure during scene extraction | Request still succeeds (`200`) with `extraction_source="keyword_extractor"` | Local keyword queries returned | None needed; optionally fix Gemini for AI scenes. |
| Clip URL not HTTPS/allowed host on project save | `400` with validation message | Project create/update rejected | Use clips returned by Coverr search or allowed Coverr URLs. |
| More than 15 clips in project | Schema `422` | Project create/update rejected | Keep 15 or fewer clips. |

### 11.3.3 AI Video Producer save, render, and download

| Failure | HTTP result | Data effect | Recovery |
|---|---|---|---|
| Project not owned/missing | `404` | None | Use own project ID. |
| Referenced content item or audio not owned/missing | `404` | Create/update rejected | Select own resource or clear the reference. |
| Edit project while active | `409` "Cannot edit project while video rendering is in progress." | Project unchanged | Wait for completion/failure. |
| Render while active | `409` "Video assembly is already running for this project." | Project unchanged | Wait; there is no cancel endpoint. |
| Delete while active | `409` "Cannot delete a project while rendering is active." | Project and output kept | Wait. |
| Render without FFmpeg | `422` "FFmpeg is not installed on this host..." | Project unchanged | Install FFmpeg / use Docker image. |
| Render without attached audio | `400` "Generate and attach an Edge TTS narration audio track before rendering." | Project unchanged | Generate/select audio and save. |
| Attached audio not `ready` or file missing | `400` "Attached narration audio file is missing or not ready." | Project unchanged | Regenerate audio or reattach. |
| Render without selected clips | `400` "Select at least one stock video clip before assembling the final video." | Project unchanged | Add at least one clip. |
| Render request rate limit (`media_render`, 30/min) | `429` | Project unchanged | Wait. |
| Background download fails (DNS/SSRF block, host, HTTP error, content type, size >80 MB, empty download, too many redirects) | Render already returned `202`; project becomes `failed` at 0% | `error_message` describes the failing clip; selections preserved; temp clips cleaned | Try another clip or check network/FFmpeg. |
| Downloaded clip has no valid video stream | Background failure → project `failed` | `error_message`; selections preserved | Choose another clip. |
| Audio duration cannot be determined or FFmpeg assembly fails/non-zero exit | Background failure → project `failed` | Truncated FFmpeg stderr in `error_message` (last 280 chars) | Inspect error message/logs; retry after fixing. |
| Unexpected exception in background task | Background failure → project `failed` at 0% | Generic `Video assembly failed (ExceptionType).` message; traceback in server logs | Check logs. |
| File download before completion | `409` "Final video has not finished assembling yet." | None | Wait for `completed`. |
| Output file missing on disk | `404` "Assembled video file is missing on disk." | `output_ready=false` | Re-render. |
| Backend restarts during render | No HTTP error directly; polling may fail or keep seeing active status | Row can stay `queued`/`downloading_clips`/`rendering`; edit/render/delete blocked with `409` | Operator must correct the row manually; no automatic recovery exists. |
| Delete project after completion | `200 {deleted: true, id}` | Row and final MP4 removed | — |
| Delete generated audio during active render | Audio API does not check render status | Audio row/MP3 removed; project `audio_id` set null by FK; render may fail | Avoid deleting audio during render. |

## 11.4 Other error domains

| Area | Common failures | Practical troubleshooting |
|---|---|---|
| Auth | `401` invalid/expired/revoked token; `409` duplicate email; `422` validation; `429` auth limiter; login generic invalid credentials | Check `Authorization: Bearer` token, expiry (`ACCESS_TOKEN_EXPIRE_MINUTES`, default 1440), logged-in storage, and backend clock. If production startup fails immediately, check `JWT_SECRET_KEY` strength/length (32+). |
| Onboarding/content | `503` missing Gemini key (unless fallback enabled); `404` cross-user IDs; `502/504` upstream; `429`; `400` bad state transitions | Check `/memory/gemini-status`, model name/key, and `allow_preview_fallback` behavior. Failed runs still create `AgentRun` rows. |
| Memory/Hindsight | Hindsight offline often yields `200` with `hindsight_synced=false`; health reports `hindsight_connected=false`; some endpoints return `502/503` | Verify `HINDSIGHT_API_URL` (Compose uses `http://hindsight:8888`), service health, API key; local fallback uses profile/preferences/recent feedback. |
| Uploaded video | `400` extension/MIME/empty; `413` size; `422` analyze without transcript; `409` download before export; FFmpeg unavailable (`422`/failed clip) | Check file type and `MAX_UPLOAD_MB` vs nginx `client_max_body_size` (100m); check FFmpeg/ffprobe availability; Groq key and Whisper model for automatic transcription; otherwise use transcript import. |
| Calendar | `403` blocked fake publication transition; `404` own item missing; `422` validation | Use internal lifecycle states only; external publication is not implemented. |
| Database | Startup failure, `500`, `/health` `status="degraded"` | Check `DATABASE_URL`, Postgres health, volume, permissions; for schema changes run `alembic upgrade head`. |
| Docker / proxy | Frontend loads but API errors; `413` at nginx; CORS errors; SSE not used | Check Vite proxy (local) or nginx `/api/` proxy; if using custom `VITE_API_BASE_URL`, add origin to `CORS_ORIGINS` and CSP `connect-src`. |
| Frontend build/tests | Vitest/jsdom failures, TypeScript errors, chunk-size warning | Run `npm test` and `npm run build`; the Vite warning about chunks >500 kB is a warning, not a build failure. |

## 11.5 How to read a failure in the UI

1. **Toast or inline message:** read the text. `extractApiError` prefers backend `detail` messages for strings and validation arrays; otherwise it shows the fallback message.
2. **Browser Network tab:** inspect the failing request URL, status, and response JSON. Confirm the token header on blob/file requests (`fetchAuthorizedBlobUrl`, `downloadAuthorizedFile`).
3. **Backend terminal / container logs:** the logger is `creatoros.*`; secrets and common token patterns are scrubbed. Search for the failing route, exception type, or service logger (`creatoros.stock_video`, `creatoros.video_studio`, etc.).
4. **Database state:** for failed agent or render work, inspect the run or project row; a browser timeout does not prove the server did nothing.
5. **Capabilities endpoint:** `GET /api/v1/video-studio/capabilities`, `GET /api/v1/video/capabilities`, `GET /api/v1/memory/gemini-status`, `GET /api/v1/memory/groq-status`, and `GET /api/v1/health` show configuration and dependency flags. `edge_tts_available` is a static true flag; it does not test live connectivity.

## 11.6 Fast triage checklist

| Symptom | First checks |
|---|---|
| Backend does not start in Docker | `JWT_SECRET_KEY` set and at least 32 chars; Postgres healthy; `alembic upgrade head` succeeds; read `docker compose logs backend`. |
| All API calls fail from browser | Backend running on port 8000; Vite proxy/nginx `/api/` working; CORS origin allowed; token valid. |
| Upload rejected with `413` | File over 100 MB or `client_max_body_size`/`MAX_UPLOAD_MB` smaller than file. |
| Stock search shows "API key required" or returns `503` | `COVERR_API_KEY` non-empty in backend env or root `.env`; restart backend; check `/video-studio/capabilities` (`coverr_configured`). |
| Stock previews show blank cards | Browser blocked Coverr/CDN resources; check nginx CSP `img-src`/`media-src` includes `coverr.co`, `*.coverr.co`, `storage.googleapis.com`, `storage.cloud.google.com`. |
| Render button disabled or returns `422` | No audio or no clips attached; FFmpeg unavailable in `/video-studio/capabilities`; install FFmpeg or use Docker. |
| Render stuck in queued/rendering | Check backend logs; if backend restarted, row may be stale and blocks edits (`409`). No automatic cleanup exists. |
| Narration fails with `502`/`504` | Backend cannot reach Microsoft Edge TTS; check outbound internet/proxy. `400` means invalid text/voice/rate. |
| Hindsight shows offline | Hindsight service not running or URL/key wrong; app continues with local fallback. |
| Performance looks slow | Normal for multi-agent calls; browser Axios timeout is 45 s and may fire before backend finishes. Refresh to see saved state. |

<!-- END-ERRORS -->
