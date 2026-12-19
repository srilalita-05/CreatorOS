# 12. Security Review

This chapter summarizes the security controls that exist in the current code, the residual risks that remain, and the security-relevant behavior of the newer narration, stock-footage, and video-assembly features. It is based on the repository code, `frontend/nginx.conf`, `backend/Dockerfile`, `docker-compose.yml`, and the existing `SECURITY_AUDIT_REPORT.md` (audit date 2026-12-18). It is not a penetration test, and no live external services were attacked or called with real credentials during this documentation task.

![Security layers](diagrams/d12_security_layers.png)

*Figure 12-1. Security controls from browser to database and external services. Diagram source: Appendix A, D12.*

## 12.1 Security model at a glance

| Area | Current control | Evidence / location | Residual risk |
|---|---|---|---|
| Authentication | Email/password with bcrypt (cost 12); HS256 JWT with `sub`, `email`, `jti`, `iat`, `exp`; default 24-hour lifetime | `services/auth_service.py`, `core/security.py`, `core/config.py` | Token stored in `localStorage`; long lifetime; no refresh rotation; no MFA/password reset/email verification. |
| Logout revocation | Logout inserts `jti`/expiry into `revoked_tokens`; `get_current_user` rejects revoked or inactive users; expired rows pruned at logout | `routes/auth.py`, `core/security.py`, `models/user.py` | Database failure during revocation is swallowed, so logout can return success while token remains valid until expiry. Tokens without `jti` would bypass revocation. |
| Authorization | Every user-facing query filters by `user_id == current_user.id`; cross-user IDs usually return `404`; demo reset requires authenticated `is_demo` user (`403` for others) | Route/service code; `routes/demo.py` | No roles, teams, admin, or sharing. Ownership checks must be repeated in every new route; one missing filter would be an IDOR. |
| Secrets in production | Settings validator rejects production `JWT_SECRET_KEY` shorter than 32 characters or matching known weak defaults | `core/config.py` | Root `.env`/Compose must actually supply a strong secret. No secret manager or key rotation. |
| Transport | Local dev and Compose use HTTP; CORS restricted to configured origins | `vite.config.ts`, `docker-compose.yml`, `main.py` | No TLS/HSTS locally. `connect-src` CSP still allows browser connections to `http://localhost:8000` and `http://127.0.0.1:8000`. |
| Rate limiting | In-memory sliding-window limiter (60 s) on 16 routes; auth/demo/AI/render 30/min, TTS/stock 60/min; per-process memory, reset on restart, key is `scope:request.client.host` | `core/rate_limit.py`, route dependencies | Not shared across workers/restarts; behind nginx all clients share the proxy peer address; no account lockout/backoff; many routes (files, project/audio CRUD, logout, upload, memory tools, feedback) are unthrottled. |
| Input validation | Pydantic v2 bounded strings, enums, query limits (e.g., `limit` 1–200/100; search page 1–50, per_page 1–30; project titles 2–255; clips max 15; scene max 8) | Route schemas and query declarations | Validation is not a substitute for authorization; output/URL validation still depends on service code. |
| SQL injection | SQLAlchemy ORM/parameterized queries; no raw SQL string concatenation found | Models, routes, services | Low risk as long as raw SQL is not added later. |
| XSS | React escapes text by default; nginx sends `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`; `server_tokens off` | `frontend/nginx.conf` | CSP allows `style-src 'unsafe-inline'` and Google Fonts; `localStorage` JWT would be exposed by any XSS; no `ErrorBoundary`. |
| File uploads | Extension allowlist, MIME prefix check, UUID stored filename, resolved-path containment, `MAX_UPLOAD_MB` (100 MB), bounded 1 MB read loop returning `413` early | `routes/video.py`, `services/video_service.py`, `nginx.conf` (`client_max_body_size 100m`) | Upload bytes are still accumulated in memory up to the 100 MB limit before writing; no magic-byte signature validation or malware scan. |
| Local file serving | File responses verify ownership and readiness; download filenames sanitized from titles; file paths are not returned in JSON; output deletion checks the path is inside export directories | `routes/audio.py`, `routes/video_studio.py`, `routes/video.py`, `video_assembly_service.py`, `tts_service.py` | Files on disk/volumes are not encrypted by the application; no retention/cleanup for uploads or old clips. |
| External AI/media | Gemini, Groq, Hindsight, Edge TTS, Coverr, and FFmpeg are called only from backend code (the browser loads Coverr preview media under CSP). API keys live in backend env, never in frontend code | Backend services; `frontend/src` | Third-party data processing (scripts, feedback, transcripts, voice text); prompt injection; Coverr/Coverr CDN availability; Edge TTS requires outbound internet. |
| Logging hygiene | `SecretRedactingFilter` scrubs `Bearer ...`, Google `AIza...`, Groq `gsk_...`, Hindsight `hsk_...`, and URL parameters named `api_key`, `key`, or `token`; configured secrets (Gemini, Groq, Hindsight, JWT, Coverr) are replaced with `[REDACTED_SECRET]` in log messages/args | `core/logging_utils.py`, `main.py` | Redaction applies to record message/args; formatted exception tracebacks are not guaranteed to be scrubbed if a secret appears inside an exception string. Do not log raw request bodies/headers. |
| Error responses | Generic `500` message; planned errors use explicit `detail`; Coverr connection errors do not print request URLs containing the key | `main.py`, `services/stock_video_service.py` | Some `detail` strings include upstream error text (for example Coverr 400 body or truncated FFmpeg stderr in project error message); review before exposing to untrusted users. |
| Public health endpoint | `/api/v1/health` is public and shows app name, database dialect/status, Gemini/Groq model names and configured flags, Hindsight URL/status, `ffmpeg_available`, `edge_tts_available: true`, `coverr_configured` | `routes/health.py` | Reveals configuration metadata and internal Hindsight URL to unauthenticated callers. |
| Demo account | Demo credentials are public by design; reset requires the demo user's token and is rate-limited; `GET /demo/info` no longer returns a password | `routes/demo.py`, `services/demo_service.py` | Shared demo workspace can be reset by anyone holding the public demo login; keep real data out of it. |
| Container/infra | nginx binds frontend `3000` and Hindsight `8888`/`9999` to loopback in Compose; backend Docker image installs FFmpeg; nginx proxies `/api/` with 180 s timeouts | `docker-compose.yml`, `Frontend nginx.conf`, `backend/Dockerfile` | Postgres `5432` and backend `8000` are published on all host interfaces; Postgres password defaults to `creatoros_pass` if `POSTGRES_PASSWORD` is unset; backend container runs as root; **no `.dockerignore`**, so `COPY . .` can copy stray local files (including `backend/.env` if present) into the image; Hindsight image tag is floating (`latest`). |

## 12.2 Security controls for the new media pipeline

### 12.2.1 Narration (Edge TTS)

- **Authentication:** every audio route requires a valid JWT via `get_current_user`. `audio_id` lookups filter by `user_id`, and `content_item_id` fallback text reads only an owned content item.
- **Input bounds:** text is limited to `EDGE_TTS_MAX_CHARS` (15,000), voice to 3–120 chars matching a locale-voice pattern and checked against the catalog when available, rate/pitch by regex and numeric range (`-50%` to `+100%`, `-50Hz` to `+50Hz`).
- **Storage safety:** output is written to a temporary dot-file inside `AUDIO_EXPORT_DIR`, checked to remain inside that directory, atomically replaced, and only then linked to a database row. Deletion (`tts_service.delete_audio_file`) only unlinks paths that resolve inside `AUDIO_EXPORT_DIR`.
- **File access:** streaming/download uses `FileResponse` with sanitized attachment filename; server paths are not serialized.
- **Rate limit:** `POST /audio/generate` and `POST /audio/{id}/regenerate` use bucket `media_tts` (60/min default). `GET /audio/voices` and file routes are not rate-limited.
- **Data leaving the system:** narration script text, voice, rate, and pitch are sent to Microsoft's online Edge TTS service. Do not narrate secrets or regulated personal data without reviewing the provider's data handling. No project API key is used for Edge TTS.
- **Rendering/cleanup risk:** deleting an audio row via `DELETE /audio/{id}` is **not** blocked while a video project is rendering; the linked project's `audio_id` becomes null and the MP3 file is removed, which can fail the active render. Deleting audio while a render uses it is an operational hazard, not an authorization bypass.

### 12.2.2 Stock video search and scene extraction (Coverr)

- **Authentication and key handling:** all stock routes require JWT. `COVERR_API_KEY` is read only in backend settings and sent in the `x-api-key` header (not in the URL query string). Connection errors are replaced with a static message so httpx request details are not exposed. The key is included in the logging redactor's configured secret list.
- **Rate limits:** `GET /stock-videos/search` and `POST /stock-videos/extract-scenes` use bucket `media_stock` (60/min). `GET /stock-videos/capabilities` is not rate-limited. Search responses are cached in memory per key digest/query/filters for `COVERR_CACHE_TTL_SECONDS` (1 h default, min 60 s, max 200 entries); the cache key hashes the API key.
- **Scene extraction:** the content item is scoped to the current user. Gemini is called only server-side; failures fall back to local keyword extraction. No tools are executed from model output.
- **Outbound request limits:** Coverr requests use fixed `COVERR_API_BASE_URL`; users can only influence query/filter/sort/page parameters validated by schema. Search supports a modular provider registry, but only `coverr` is registered; other provider names return `400`.
- **Browser content:** the browser displays Coverr/CDN-hosted previews. nginx CSP allows `img-src`/`media-src` from `coverr.co`, `*.coverr.co`, `storage.googleapis.com`, and `storage.cloud.google.com`. Allowing all of `storage.googleapis.com` is broader than the Coverr domains; it permits images/media from any Google Cloud Storage bucket under the app's origin if embedded by app content. No script execution from those origins is allowed (`script-src 'self'`).
- **External data:** search queries and filenames/URLs sent to Coverr reveal creator topic interests; scripts sent to Gemini for scene extraction are third-party processed. The Coverr download telemetry PATCH sends the clip ID to Coverr on successful download (5 s timeout, errors ignored).

### 12.2.3 Clip download and FFmpeg assembly (SSRF and file safety)

The new download path is the main new attack surface because the server fetches user-selected external URLs. Current controls in `validate_external_video_url`, `verify_public_hostname_dns`, and `download_stock_clip_safely`:

1. **Provider and URL scheme:** the clip's `provider` must be an enabled provider (`coverr`); `download_url` must use `https`, have a valid hostname, contain no embedded username/password, and use no port other than `443` (or default).
2. **Host allowlist:** initial hosts are `coverr.co`, `cdn.coverr.co`, and `storage.coverr.co`. On project save and initial download the redirect-host suffixes (`storage.googleapis.com`, `storage.cloud.google.com`) are **not** allowed. During download redirects, up to four hops are followed manually (`follow_redirects=False`); each redirected URL is re-validated with the broader list that adds `storage.googleapis.com` and `storage.cloud.google.com`.
3. **DNS/IP checks:** every hop calls `verify_public_hostname_dns(hostname)` in a worker thread. Literal IP or resolved addresses in private, loopback, link-local, multicast, reserved, or unspecified ranges are rejected. DNS resolution failure raises a stock error.
4. **Content checks and size cap:** responses with status `429` map to a rate-limit error; `>=400` map to a download failure; content type must be empty, `video/*`, or `application/octet-stream`; `Content-Length` and streamed byte count are limited by `MAX_STOCK_CLIP_MB` (80 MB); empty downloads fail. Downloads stream in 256 KB chunks while counting bytes.
5. **Temporary storage:** clips go into a fresh OS temporary directory created per render, named by index and external ID, and the directory is removed when the render context exits. Final outputs use `VIDEO_EXPORT_DIR / project_{uuid}.mp4` with resolved-path containment checks; old output deletion only unlinks files under `VIDEO_EXPORT_DIR`.
6. **Subprocess safety:** FFmpeg and ffprobe run via argument lists (`subprocess.run`/`asyncio.create_subprocess_exec` style, no shell); filter strings use numeric/validated durations and target dimensions from fixed `ASPECT_DIMENSIONS` map.
7. **Selected clip JSON:** project save validates each clip URL; the client cannot point `download_url` at arbitrary hosts or at internal IP literals.

**Residual SSRF weaknesses:**
- DNS is checked before the HTTP request, then httpx resolves the hostname again. A DNS-rebinding attacker controlling a record in the allowlisted suffix (or a compromised CDN DNS) could theoretically return a public IP for the check and a private IP for the connection. The host allowlist and TLS certificate validation reduce practical exploitability, but the code does not pin the checked IP. A stronger design would resolve the IP once and connect to that IP with the original Host/SNI.
- Redirects allow `storage.googleapis.com` and `storage.cloud.google.com` (shared cloud storage domains, not Coverr-only buckets). An allowed Coverr URL that redirects to an attacker-chosen public Google Cloud Storage object would pass host validation. Content is still constrained by type/size and never executed, but it is embedded into rendered video.
- The redirect loop allows up to four hops; it rejects loops only by hop count. Host/DNS validation is applied to every hop.
- Downloaded clips are not malware-scanned or decoded in a sandbox; FFmpeg processes untrusted media and could be exposed to parser vulnerabilities. Keep FFmpeg updated.

### 12.2.4 Video project lifecycle and background tasks

- **State and ownership:** project create/list/get/patch/delete/file/render filter by owned project IDs and verify referenced content/audio ownership. Active renders block edit, re-render, and delete on that project (`409`).
- **Background tasks:** renders run via `asyncio.create_task` inside the backend process with an in-memory `_project_locks` map and `_active_tasks` map. There is no persistent job queue, no worker isolation, no global concurrency cap per user/process beyond the 30/min request limiter, and no cancel endpoint. A user can start multiple renders for different projects, each consuming temp disk and CPU up to 240 seconds. A backend crash/restart loses tasks and can leave rows in active states.
- **Resource limits:** selected clips max 15; each clip max 80 MB; FFmpeg timeout 240 s; output inside export directory; final file size not explicitly capped. Multiple concurrent renders can exhaust disk/CPU.
- **Usage/quotas:** `video_assembly` usage rows are recorded after completion; plan limits are not enforced anywhere, so there is no billing/quota stop for heavy rendering.
- **Delete semantics:** `DELETE /video-studio/projects/{id}` removes the row and final MP4 when not active; it does not delete narration audio or content items. `DELETE /audio/{id}` removes the audio and sets project `audio_id` null even during a render.

## 12.3 Existing audit findings and current status

The repository's `SECURITY_AUDIT_REPORT.md` identified six issues that were fixed before/around the audit and several residual recommendations. The table below combines that report with current code verification.

| ID | Issue | Current status in code (verified) |
|---|---|---|
| V01 | Unauthenticated demo reset + demo password disclosure | **Fixed in code:** `GET /demo/info` no longer exposes password; `POST /demo/reset` requires authenticated demo user (403 for non-demo) and is rate-limited. |
| V02 | JWT valid after logout | **Fixed in code:** `revoked_tokens` table, `jti` claim, revocation check in `get_current_user`; logout not rate-limited. Residual: revocation DB failure is swallowed. |
| V03 | Unbounded `limit` params | **Fixed in code:** memory inspect and agent run list use bounded `Query(ge=..., le=...)`. |
| V04 | Weak JWT secret defaults | **Fixed in code:** production validator rejects weak/short secrets; `.env.example` uses placeholder; Compose uses empty fallback. Operators must still set a real secret. |
| V05 | Missing security headers / nginx version | **Fixed in code:** `server_tokens off` plus CSP and other headers in `frontend/nginx.conf`. |
| V06 | nginx 1 MB body limit blocked uploads | **Fixed in code:** `client_max_body_size 100m`, proxy timeouts 180 s. |
| V07 | Full upload buffered before size check | **Fixed in code:** route reads 1 MB chunks and aborts at the limit. It still accumulates accepted bytes in memory up to the limit. |
| V08 | Exposed infra ports / default Postgres password | **Residual:** `5432` and `8000` are still published on all interfaces in Compose; `POSTGRES_PASSWORD` still defaults to `creatoros_pass`; frontend/Hindsight are loopback-bound. |
| V09 | JWT in `localStorage` | **Residual/best practice:** unchanged; no XSS sink found, CSP added, but HttpOnly cookie + CSRF would be stronger. |
| V10 | `/health` exposes internal config | **Accepted/residual:** public health still exposes model names, DB dialect, Hindsight URL, readiness flags, and new `edge_tts_available`/`coverr_configured` flags. |
| V11 | Email existence disclosure on register | **Accepted:** duplicate email returns `409`; login stays generic `401`. |
| V12 | In-memory per-host rate limiting / shared proxy bucket | **Residual:** unchanged and extended to media routes. No Redis/shared store, no trusted forwarded-IP parsing, no account lockout. |
| V13 | No password reset/MFA/complexity beyond min 8 | **Residual:** unchanged. |
| V14 | Public demo credentials | **Accepted:** intended demo account; reset gated. |
| V15 | No TLS/HSTS locally | **Residual:** HTTP on localhost; no HSTS header. |
| V16 | Prompt-influenced AI output / untrusted media | **Monitor:** model output is validated by schemas and not auto-executed. New third-party inputs (Coverr metadata/clips, Edge TTS output, FFmpeg parsing) must be treated as untrusted. |

## 12.4 Additional new risks and technical gaps

| Risk | Notes | Suggested mitigation |
|---|---|---|
| Container hygiene | No `.dockerignore`; backend image runs as root; `COPY . .` may copy local `.env`, runtime DB, uploads, or clips into the image; FFmpeg increases attack surface | Add `.dockerignore`, run as non-root user, copy only needed files, pin base/Hindsight image versions. |
| Outbound network trust | Backend requires internet access for Edge TTS and Coverr; a compromised or misbehaving upstream can return large or malformed media | Enforce egress policy/proxy allowlist; keep 80 MB cap and timeouts; monitor outbound traffic; pin DNS/IP for downloads. |
| FFmpeg/ffprobe exposure | Media parsing happens in-process via subprocesses with timeouts (trim 120 s, probe 20 s, assembly 240 s); no CPU/memory cgroup limits in the backend service | Run media jobs in a restricted worker/container with CPU/memory limits and updated FFmpeg; cap concurrent renders. |
| Background task durability/concurrency | In-process tasks, no queue, no cancel, no recovery after restart; stale active rows block project operations; per-user concurrent renders not capped | Use a durable job queue/worker, idempotency keys, stale-job recovery/cancel, and per-user concurrency limits. |
| Account/plan abuse | Usage records exist but plans/quotas are not enforced; expensive AI/assembly work is only rate-limited per client host | Enforce plan quotas and per-user budgets; persistent rate limits/audit alerts. |
| File retention | Uploaded videos, old exported clips, audio, assembled videos, and temp files have limited or no cleanup; audio delete is not blocked during renders | Add retention/cleanup jobs; block audio deletion during active renders or snapshot the audio file before rendering. |
| CA/secret handling in errors | Coverr 400 body and FFmpeg stderr are included in messages/errors; logs redact message/args but not guaranteed traceback contents | Limit upstream error detail in production; review log access. |
| CSP breadth | `img-src`/`media-src` allow all of `storage.googleapis.com`/`storage.cloud.google.com`; `connect-src` allows localhost backend origins in production builds if this nginx config is used | Serve media through a narrow proxy/allowed Coverr hosts if possible; remove localhost origins from production CSP; add HSTS/TLS. |
| Frontend error isolation | No `ErrorBoundary`; an unexpected render error can blank a page; no global 401 redirect (AuthContext handles restore only) | Add error boundaries and centralized session-expiry handling. |
| Dependency currency | Backend requirements use ranges, no pip lock file; Hindsight uses `latest` tag; no CI CVE scan configured in repository | Pin/lock dependencies and run `pip-audit`, `npm audit`, and image scans in CI. |

## 12.5 Pre-deployment security checklist

1. Set strong unique `JWT_SECRET_KEY`, `POSTGRES_PASSWORD`, and external API keys in a root `.env`; never commit `.env`.
2. Put the stack behind TLS (reverse proxy) and enable HSTS; remove HTTP localhost origins from `connect-src` in production.
3. Restrict Postgres and backend ports to loopback/private network or firewall them; keep Hindsight UI port 9999 unexposed.
4. Add `.dockerignore`, run containers as non-root, and pin image tags. Ensure no `backend/.env` is in the build context.
5. Replace the in-memory limiter with a shared store (for example Redis) and trusted client-IP handling; add account lockout/backoff. Add per-user render concurrency/quota limits.
6. Replace or harden the background render mechanism for production (durable queue, cancel, stale-job recovery, resource limits).
7. Consider moving JWTs to HttpOnly Secure SameSite cookies with CSRF protection; shorten access-token lifetime and add refresh rotation.
8. Narrow CSP media/img origins where feasible; add `ErrorBoundary` and global session-expiry handling.
9. Add `pip-audit`/`npm audit` and container scanning to CI; pin dependencies.
10. Review data-processing terms for Gemini, Groq, Hindsight, Edge TTS, and Coverr; do not send secrets/regulated data to narration or scene prompts.

<!-- END-SECURITY -->
