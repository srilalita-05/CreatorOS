# 9. Complete API Reference

This chapter documents all **71 API operations** exposed by the FastAPI application. The method, path, authentication flag, parameter list, request schema name, and response schema names come from the generated OpenAPI metadata in `facts.json`. The purpose, validation summary, behavior, error mapping, frontend usage, and implementation notes come from reading the route, schema, service, and orchestrator code. All endpoints are mounted under the `/api/v1` prefix.

## 9.1 Conventions used by every endpoint

- **Base URL:** `/api/v1` on the backend host (default `http://localhost:8000`; in development the Vite server proxies `/api` to port 8000, and in Compose nginx proxies `/api/` to the backend container).
- **Authentication:** Protected routes require `Authorization: Bearer <JWT>`. The token comes from register, login, or demo login. Tokens are HS256, expire after 1,440 minutes by default, and are rejected if their `jti` appears in `revoked_tokens`. Public routes are `GET /health`, `POST /auth/register`, `POST /auth/login`, `GET /demo/info`, and `POST /demo/login`.
- **Body format:** JSON (`application/json`) unless the request schema is `multipart/form-data` (only `POST /video/upload`). Dates/times are ISO 8601 strings.
- **Validation errors:** FastAPI returns `422` with `{"detail": [...]}`. Required-field, enum, range, and length constraints are enforced by Pydantic before route logic runs.
- **Authentication errors:** missing/invalid/expired/revoked token → `401`. The only `403` in current routes is `/demo/reset` for a non-demo caller (login also returns `403` for an inactive account).
- **Ownership:** Resource lookups include `user_id == current_user.id`. Other users' IDs normally produce `404`, not `403`.
- **Rate limiting:** 16 routes use the in-memory sliding-window limiter (60-second window). The bucket name and client host form the key. Auth, demo, and AI buckets default to 30 requests/minute; media buckets default to 60/minute for TTS and stock search, while video render uses the AI limit (30/minute). Reaching the limit returns `429`. Counters are per backend process and reset on restart.
- **Response schemas:** generated OpenAPI label `Successful Response` is used for several endpoints whose actual dictionary shape is described in each entry. Exact field lists for shared schemas are in Appendix D (Schema Reference).
- **Frontend coverage:** all pages and media components call only a subset of the 71 operations. Entries marked "not called by the frontend" are still live API endpoints. Known API-only operations include `/demo/info`, `/memory/status`, `/memory/gemini-status`, `/memory/groq-status`, `/content/learning/history`, `POST /content` (manual create), `/agents/runs/{id}`, `/health`, `GET /video/{id}`, `GET /audio/{id}`, `DELETE /audio/{id}`, and `DELETE /video-studio/projects/{id}`.

## 9.2 Endpoint index (71 operations)

| ID | Group | Method | Path | Auth | Rate-limited | Request schema/params | Response |
|---|---|---|---|---|---|---|---|
| API-01 | Authentication | `POST` | `/api/v1/auth/register` | Public | Yes (auth) | `UserRegisterRequest` | 201: TokenResponse; 422: HTTPValidationError |
| API-02 | Authentication | `POST` | `/api/v1/auth/login` | Public | Yes (auth) | `UserLoginRequest` | 200: TokenResponse; 422: HTTPValidationError |
| API-03 | Authentication | `GET` | `/api/v1/auth/me` | JWT | No | — | 200: UserResponse |
| API-04 | Authentication | `POST` | `/api/v1/auth/logout` | JWT | No | — | 200: LogoutResponse |
| API-05 | Onboarding | `GET` | `/api/v1/onboarding` | JWT | No | — | 200: OnboardingResponse |
| API-06 | Onboarding | `PUT` | `/api/v1/onboarding` | JWT | No | `OnboardingUpsertRequest` | 200: OnboardingResponse; 422: HTTPValidationError |
| API-07 | Dashboard | `GET` | `/api/v1/dashboard` | JWT | No | — | 200: DashboardOverviewResponse |
| API-08 | Demo | `GET` | `/api/v1/demo/info` | Public | No | — | 200: Successful Response |
| API-09 | Demo | `POST` | `/api/v1/demo/login` | Public | Yes (demo) | — | 200: TokenResponse |
| API-10 | Demo | `POST` | `/api/v1/demo/reset` | JWT | Yes (demo) | — | 200: TokenResponse |
| API-11 | Health | `GET` | `/api/v1/health` | Public | No | — | 200: Successful Response |
| API-12 | Memory | `GET` | `/api/v1/memory/status` | JWT | No | — | 200: Successful Response |
| API-13 | Memory | `GET` | `/api/v1/memory/gemini-status` | JWT | No | — | 200: Successful Response |
| API-14 | Memory | `GET` | `/api/v1/memory/groq-status` | JWT | No | — | 200: Successful Response |
| API-15 | Memory | `GET` | `/api/v1/memory/inspect` | JWT | No | limit | 200: Successful Response; 422: HTTPValidationError |
| API-16 | Memory | `POST` | `/api/v1/memory/retain` | JWT | No | `MemoryRetainRequest` | 200: Successful Response; 422: HTTPValidationError |
| API-17 | Memory | `POST` | `/api/v1/memory/recall` | JWT | No | `MemoryRecallRequest` | 200: Successful Response; 422: HTTPValidationError |
| API-18 | Memory | `POST` | `/api/v1/memory/reflect` | JWT | No | `MemoryReflectRequest` | 200: Successful Response; 422: HTTPValidationError |
| API-19 | Memory | `PATCH` | `/api/v1/memory/{memory_id}` | JWT | No | `MemoryCurateRequest` | 200: Successful Response; 422: HTTPValidationError |
| API-20 | Memory | `DELETE` | `/api/v1/memory/bank` | JWT | No | — | 200: Successful Response |
| API-21 | Memory | `POST` | `/api/v1/memory/before-after-demo` | JWT | Yes (ai_memory) | `BeforeAfterDemoRequest` | 200: BeforeAfterDemoResponse; 422: HTTPValidationError |
| API-22 | Content Studio and Library | `POST` | `/api/v1/content/ideas/generate` | JWT | Yes (ai_content) | `GenerateIdeasRequest` | 200: Successful Response; 422: HTTPValidationError |
| API-23 | Content Studio and Library | `GET` | `/api/v1/content/ideas` | JWT | No | — | 200: array[ContentIdeaResponse] |
| API-24 | Content Studio and Library | `PATCH` | `/api/v1/content/ideas/{idea_id}` | JWT | No | `UpdateIdeaRequest` | 200: ContentIdeaResponse; 422: HTTPValidationError |
| API-25 | Content Studio and Library | `POST` | `/api/v1/content/generate` | JWT | Yes (ai_content) | `GenerateContentRequest` | 200: Successful Response; 422: HTTPValidationError |
| API-26 | Content Studio and Library | `POST` | `/api/v1/content/{item_id}/regenerate-section` | JWT | Yes (ai_content) | `RegenerateSectionRequest` | 200: ContentItemResponse; 422: HTTPValidationError |
| API-27 | Content Studio and Library | `GET` | `/api/v1/content` | JWT | No | q, platform, status | 200: array[ContentItemResponse]; 422: HTTPValidationError |
| API-28 | Content Studio and Library | `GET` | `/api/v1/content/learning/history` | JWT | No | — | 200: array[ContentFeedbackResponse] |
| API-29 | Content Studio and Library | `GET` | `/api/v1/content/{item_id}` | JWT | No | item_id* | 200: ContentDetailResponse; 422: HTTPValidationError |
| API-30 | Content Studio and Library | `POST` | `/api/v1/content` | JWT | No | `CreateContentRequest` | 201: ContentItemResponse; 422: HTTPValidationError |
| API-31 | Content Studio and Library | `PATCH` | `/api/v1/content/{item_id}` | JWT | No | `UpdateContentRequest` | 200: ContentItemResponse; 422: HTTPValidationError |
| API-32 | Content Studio and Library | `DELETE` | `/api/v1/content/{item_id}` | JWT | No | item_id* | 200: Successful Response; 422: HTTPValidationError |
| API-33 | Content Studio and Library | `POST` | `/api/v1/content/{item_id}/feedback` | JWT | No | `ContentFeedbackRequest` | 200: ContentFeedbackResponse; 422: HTTPValidationError |
| API-34 | Agents | `GET` | `/api/v1/agents/catalog` | JWT | No | — | 200: Successful Response |
| API-35 | Agents | `POST` | `/api/v1/agents/orchestrate` | JWT | Yes (ai_agents) | `OrchestratorRunRequest` | 200: AgentRunResponse; 422: HTTPValidationError |
| API-36 | Agents | `GET` | `/api/v1/agents/runs` | JWT | No | limit | 200: array[AgentRunResponse]; 422: HTTPValidationError |
| API-37 | Agents | `GET` | `/api/v1/agents/runs/{run_id}` | JWT | No | run_id* | 200: AgentRunResponse; 422: HTTPValidationError |
| API-38 | Analytics and Learning | `GET` | `/api/v1/analytics/overview` | JWT | No | — | 200: Successful Response |
| API-39 | Analytics and Learning | `POST` | `/api/v1/analytics/records` | JWT | No | `CreateAnalyticsRecordRequest` | 201: AnalyticsRecordResponse; 422: HTTPValidationError |
| API-40 | Analytics and Learning | `POST` | `/api/v1/analytics/learn` | JWT | Yes (ai_analytics) | `LearningTriggerRequest` | 200: Successful Response; 422: HTTPValidationError |
| API-41 | Smart Calendar | `GET` | `/api/v1/calendar` | JWT | No | start, end | 200: Successful Response; 422: HTTPValidationError |
| API-42 | Smart Calendar | `POST` | `/api/v1/calendar` | JWT | No | `CreateScheduleRequest` | 201: ScheduleResponse; 422: HTTPValidationError |
| API-43 | Smart Calendar | `PATCH` | `/api/v1/calendar/{schedule_id}` | JWT | No | `UpdateScheduleRequest` | 200: ScheduleResponse; 422: HTTPValidationError |
| API-44 | Smart Calendar | `DELETE` | `/api/v1/calendar/{schedule_id}` | JWT | No | schedule_id* | 200: Successful Response; 422: HTTPValidationError |
| API-45 | Video Intelligence | `GET` | `/api/v1/video/capabilities` | JWT | No | — | 200: Successful Response |
| API-46 | Video Intelligence | `POST` | `/api/v1/video/upload` | JWT | No | `Body_upload_video_api_v1_video_upload_post` | 201: UploadedVideoResponse; 422: HTTPValidationError |
| API-47 | Video Intelligence | `POST` | `/api/v1/video/transcript-import` | JWT | No | `TranscriptImportRequest` | 201: UploadedVideoResponse; 422: HTTPValidationError |
| API-48 | Video Intelligence | `GET` | `/api/v1/video` | JWT | No | — | 200: array[UploadedVideoResponse] |
| API-49 | Video Intelligence | `GET` | `/api/v1/video/{video_id}` | JWT | No | video_id* | 200: UploadedVideoResponse; 422: HTTPValidationError |
| API-50 | Video Intelligence | `POST` | `/api/v1/video/{video_id}/analyze` | JWT | Yes (ai_video) | `AnalyzeVideoRequest` | 200: UploadedVideoResponse; 422: HTTPValidationError |
| API-51 | Video Intelligence | `PATCH` | `/api/v1/video/clips/{clip_id}` | JWT | No | `UpdateClipRequest` | 200: VideoClipResponse; 422: HTTPValidationError |
| API-52 | Video Intelligence | `POST` | `/api/v1/video/clips/{clip_id}/export` | JWT | No | clip_id* | 200: VideoClipResponse; 422: HTTPValidationError |
| API-53 | Video Intelligence | `GET` | `/api/v1/video/clips/{clip_id}/download` | JWT | No | clip_id* | 200: Successful Response; 422: HTTPValidationError |
| API-54 | Audio Narration (Edge TTS) | `GET` | `/api/v1/audio/voices` | JWT | No | locale, q | 200: array[TTSVoiceInfo]; 422: HTTPValidationError |
| API-55 | Audio Narration (Edge TTS) | `POST` | `/api/v1/audio/generate` | JWT | Yes (media_tts) | `GenerateAudioRequest` | 201: GeneratedAudioResponse; 422: HTTPValidationError |
| API-56 | Audio Narration (Edge TTS) | `POST` | `/api/v1/audio/{audio_id}/regenerate` | JWT | Yes (media_tts) | `RegenerateAudioRequest` | 200: GeneratedAudioResponse; 422: HTTPValidationError |
| API-57 | Audio Narration (Edge TTS) | `GET` | `/api/v1/audio` | JWT | No | content_item_id | 200: array[GeneratedAudioResponse]; 422: HTTPValidationError |
| API-58 | Audio Narration (Edge TTS) | `GET` | `/api/v1/audio/{audio_id}` | JWT | No | audio_id* | 200: GeneratedAudioResponse; 422: HTTPValidationError |
| API-59 | Audio Narration (Edge TTS) | `GET` | `/api/v1/audio/{audio_id}/file` | JWT | No | audio_id*, download | 200: Successful Response; 422: HTTPValidationError |
| API-60 | Audio Narration (Edge TTS) | `DELETE` | `/api/v1/audio/{audio_id}` | JWT | No | audio_id* | 200: Successful Response; 422: HTTPValidationError |
| API-61 | Stock Video Search (Coverr) | `GET` | `/api/v1/stock-videos/capabilities` | JWT | No | — | 200: Successful Response |
| API-62 | Stock Video Search (Coverr) | `GET` | `/api/v1/stock-videos/search` | JWT | Yes (media_stock) | query*, orientation, sort, page, per_page, min_duration, max_duration, provider | 200: StockVideoSearchResponse; 422: HTTPValidationError |
| API-63 | Stock Video Search (Coverr) | `POST` | `/api/v1/stock-videos/extract-scenes` | JWT | Yes (media_stock) | `ExtractScenesRequest` | 200: ExtractScenesResponse; 422: HTTPValidationError |
| API-64 | AI Video Production | `GET` | `/api/v1/video-studio/capabilities` | JWT | No | — | 200: Successful Response |
| API-65 | AI Video Production | `GET` | `/api/v1/video-studio/projects` | JWT | No | — | 200: array[VideoProjectResponse] |
| API-66 | AI Video Production | `POST` | `/api/v1/video-studio/projects` | JWT | No | `CreateVideoProjectRequest` | 201: VideoProjectResponse; 422: HTTPValidationError |
| API-67 | AI Video Production | `GET` | `/api/v1/video-studio/projects/{project_id}` | JWT | No | project_id* | 200: VideoProjectResponse; 422: HTTPValidationError |
| API-68 | AI Video Production | `PATCH` | `/api/v1/video-studio/projects/{project_id}` | JWT | No | `UpdateVideoProjectRequest` | 200: VideoProjectResponse; 422: HTTPValidationError |
| API-69 | AI Video Production | `POST` | `/api/v1/video-studio/projects/{project_id}/render` | JWT | Yes (media_render) | project_id* | 202: VideoProjectResponse; 422: HTTPValidationError |
| API-70 | AI Video Production | `GET` | `/api/v1/video-studio/projects/{project_id}/file` | JWT | No | project_id*, download | 200: Successful Response; 422: HTTPValidationError |
| API-71 | AI Video Production | `DELETE` | `/api/v1/video-studio/projects/{project_id}` | JWT | No | project_id* | 200: Successful Response; 422: HTTPValidationError |

`*` in the request column marks a required path or query parameter. Path parameters are always required.

## 9.3 Authentication

### 9.3.1 API-01 — POST `/api/v1/auth/register`

**Auth:** Public. **Rate limit:** Rate-limited (bucket `auth`, 30/min default).

**Request schema:** `UserRegisterRequest` (`application/json`).

**Purpose.** Create a creator account, assign the Free plan, and return a JWT.

**Request.** JSON body `UserRegisterRequest`: normalized email, full name, password (8–128 characters).

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `email` | `string` | Yes | min len 5; max len 255 |
| `full_name` | `string` | Yes | min len 2; max len 150 |
| `password` | `string` | Yes | min len 8; max len 128 |

**Behavior and side effects.** Checks duplicate email, ensures default plans, hashes password with bcrypt (12 rounds), inserts the user with `onboarding_completed=false`, signs a JWT with `sub`, `email`, `jti`, `iat`, `exp`.

**Response.** OpenAPI responses: `201` TokenResponse; `422` HTTPValidationError. `201 TokenResponse`: `access_token`, `token_type="bearer"`, `user` (id, email, full_name, is_active, is_demo, onboarding_completed, plan_slug, created_at).

**Errors.** `409` duplicate email; `422` validation (email must contain `@` and a dot in the domain, full name 2–150, password 8–128); `429` rate limit (30/min bucket `auth`); `500` database error.

**Frontend mapping.** `AuthPage` Register form → `AuthContext.register()`; on success saves token and navigates to `/onboarding`.

**Notes.** Public route. Email is trimmed and lowercased by the schema validator. The response never includes the password hash.

### 9.3.2 API-02 — POST `/api/v1/auth/login`

**Auth:** Public. **Rate limit:** Rate-limited (bucket `auth`, 30/min default).

**Request schema:** `UserLoginRequest` (`application/json`).

**Purpose.** Authenticate an existing creator and issue a new JWT.

**Request.** JSON body `UserLoginRequest`: email (normalized), password.

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `email` | `string` | Yes | min len 3; max len 255 |
| `password` | `string` | Yes | min len 1; max len 128 |

**Behavior and side effects.** Looks up email, verifies bcrypt hash, rejects inactive accounts, then creates a fresh JWT with new `jti`.

**Response.** OpenAPI responses: `200` TokenResponse; `422` HTTPValidationError. `200 TokenResponse` (same shape as register).

**Errors.** `401` invalid email or password (same message for both); `403` inactive account; `422` validation; `429` rate limit (bucket `auth`).

**Frontend mapping.** `AuthPage` Sign In form → `AuthContext.login()`; navigates to `/onboarding` when `onboarding_completed` is false, else `/dashboard`.

**Notes.** Public route. No refresh token; expiry uses `ACCESS_TOKEN_EXPIRE_MINUTES` (default 1,440).

### 9.3.3 API-03 — GET `/api/v1/auth/me`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Return the authenticated user so the browser can restore a saved session.

**Request.** No body or parameters; Bearer token required.

**Behavior and side effects.** `get_current_user` validates token signature/expiry, rejects revoked `jti` and inactive/missing users, then returns the user response.

**Response.** OpenAPI responses: `200` UserResponse. `200 UserResponse`: id, email, full_name, is_active, is_demo, onboarding_completed, plan_slug, created_at.

**Errors.** `401` missing, invalid, expired, revoked token, or inactive user.

**Frontend mapping.** `AuthContext.refreshUser()` on app load; on any error the token is removed and the user is cleared.

**Notes.** Called both on reload and after onboarding completes. No rate limit.

### 9.3.4 API-04 — POST `/api/v1/auth/logout`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Revoke the presented JWT for its remaining lifetime and report success.

**Request.** No body; Bearer token required.

**Behavior and side effects.** Decodes the token, inserts `(jti, expires_at)` into `revoked_tokens` if not already present, and prunes expired revocation rows. A database exception is rolled back and swallowed.

**Response.** OpenAPI responses: `200` LogoutResponse. `200 LogoutResponse`: `{message: "Logged out successfully."}`.

**Errors.** `401` missing/invalid/expired/revoked token from the auth dependency. Revocation write failures still return `200` because of the catch block.

**Frontend mapping.** `AuthContext.logout()` from the sidebar Sign Out button; the browser clears localStorage in `finally` regardless of network result.

**Notes.** Not rate-limited. Tokens without a `jti` claim are not revoked by this route. Expired rows are only pruned when a logout revocation write occurs.

## 9.4 Onboarding

### 9.4.1 API-05 — GET `/api/v1/onboarding`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Load the saved creator profile, preferences, and social handles to prefill the onboarding/profile form.

**Request.** No body or parameters.

**Behavior and side effects.** Looks up the user's profile and preferences; returns `OnboardingResponse` if both exist.

**Response.** OpenAPI responses: `200` OnboardingResponse. `200 OnboardingResponse`: onboarding_completed, all profile/preference fields, `social_accounts[]`, `memory_sync_status`, timestamps.

**Errors.** `404` when onboarding has not been completed (no profile/preferences); `401` unauthenticated.

**Frontend mapping.** `OnboardingPage` on mount; it ignores the expected `404` and shows defaults. Used for both onboarding and Creator Profile editing.

**Notes.** Returns every `social_accounts` row for the user, including any stale rows for platforms removed from `main_platforms`.

### 9.4.2 API-06 — PUT `/api/v1/onboarding`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `OnboardingUpsertRequest` (`application/json`).

**Purpose.** Create or update the creator profile, voice preferences, social handles, onboarding flag, and initial memory fact.

**Request.** JSON body `OnboardingUpsertRequest`: 18 fields; requires `creator_name`, `niche`, `target_audience`, and at least one `main_platforms` entry.

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `creator_name` | `string` | Yes | min len 1; max len 150 |
| `niche` | `string` | Yes | min len 2; max len 150 |
| `sub_niches` | `array<string>` | No | — |
| `target_audience` | `string` | Yes | min len 2; max len 1000 |
| `audience_age_range` | `string` | No | max len 64; default `18-30` |
| `preferred_language` | `string` | No | max len 80; default `English` |
| `secondary_languages` | `array<string>` | No | — |
| `content_tone` | `string` | No | max len 120; default `Practical & engaging` |
| `preferred_formats` | `array<string>` | No | — |
| `main_platforms` | `array<string>` | Yes | min items 1 |
| `posting_frequency` | `string` | No | max len 80; default `3x per week` |
| `growth_goals` | `array<string>` | No | — |
| `experience_level` | `string` | No | max len 64; default `intermediate` |
| `topics_to_avoid` | `array<string>` | No | — |
| `inspiration_accounts` | `array<string>` | No | — |
| `preferred_video_length` | `string` | No | max len 80; default `45-90 seconds` |
| `bio_summary` | `string` | No | max len 2000; default empty |
| `social_handles` | `array<SocialAccountInput>` | No | — |

**Behavior and side effects.** Builds a profile fact and calls Hindsight retain first (best effort), then upserts profile and preferences, marks the user onboarded, and syncs social accounts by platform (first platform primary, new rows `planned_only`).

**Response.** OpenAPI responses: `200` OnboardingResponse; `422` HTTPValidationError. `200 OnboardingResponse` with `memory_sync_status` such as `Synced to Hindsight bank ...` or `Saved in DB (Hindsight ...)`.

**Errors.** `422` validation; `401`; `500` database error. Hindsight failure does not fail the request.

**Frontend mapping.** `OnboardingPage` final step **Save & Activate Creator Memory**; profile editing uses the same form.

**Notes.** Existing social accounts for platforms omitted from `main_platforms` are not deleted. `memory_sync_status` is a response note, not a stored column.

## 9.5 Dashboard

### 9.5.1 API-07 — GET `/api/v1/dashboard`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Return the aggregated landing-page summary for the signed-in creator.

**Request.** No body or parameters.

**Behavior and side effects.** Checks Hindsight health, reads profile/preferences, latest ideas, upcoming schedules, recent runs/content, memory event counts, usage sums, video count, and integration flags.

**Response.** OpenAPI responses: `200` DashboardOverviewResponse. `200 DashboardOverviewResponse`: user_full_name, is_demo, profile_summary, recommended_ideas, upcoming_schedule, recent_agent_activity, recent_content, memory_status, usage_summary, integrations.

**Errors.** `401`; `500` database or unexpected error.

**Frontend mapping.** `DashboardPage` on load; cards and lists render from this single request.

**Notes.** Usage labels say monthly but count all-time `AgentRun` rows and all-time token units. Limits come from the plan but are not enforced. If no future schedule exists, the response returns the latest five schedules instead.

## 9.6 Demo

### 9.6.1 API-08 — GET `/api/v1/demo/info`

**Auth:** Public. **Rate limit:** Not rate-limited.

**Purpose.** Expose public demo metadata (demo email and description) without a password.

**Request.** None.

**Behavior and side effects.** Returns constants from the demo service.

**Response.** OpenAPI responses: `200` Successful Response. `200 {demo_email, description}`.

**Errors.** None expected (public, no external calls).

**Frontend mapping.** Not called by any frontend page in current code; the login button calls `/demo/login` directly.

**Notes.** Public route. The demo password is documented separately in the README and demo account source.

### 9.6.2 API-09 — POST `/api/v1/demo/login`

**Auth:** Public. **Rate limit:** Rate-limited (bucket `demo`, 30/min default).

**Purpose.** Sign in to the seeded demo creator workspace, creating it on first use.

**Request.** No body.

**Behavior and side effects.** `seed_or_reset_demo_user(reset_existing=False)` returns the existing demo user as-is or creates the full demo dataset (profile, preferences, handles, ideas, content, versions, feedback, schedules, 4 sample analytics, transcript video + clip, agent run/message) and attempts Hindsight retention; returns a JWT.

**Response.** OpenAPI responses: `200` TokenResponse. `200 TokenResponse` with `is_demo=true` user.

**Errors.** `429` rate limit (bucket `demo`); database errors `500`. Hindsight failure does not block login.

**Frontend mapping.** `AuthPage` **Launch Live Hackathon Demo Account**; stores session and navigates to `/dashboard`.

**Notes.** Public route. Repeated calls reuse existing demo data until `/demo/reset`. Demo password is intentionally public.

### 9.6.3 API-10 — POST `/api/v1/demo/reset`

**Auth:** JWT required. **Rate limit:** Rate-limited (bucket `demo`, 30/min default).

**Purpose.** Reset the demo workspace to its initial seeded state and issue a new token.

**Request.** No body; Bearer token of the demo user required.

**Behavior and side effects.** Verifies `is_demo`, attempts to clear the existing user's Hindsight bank, deletes the demo user (cascades), recreates the seeded account and rows, retains the demo fact, and signs a fresh JWT.

**Response.** OpenAPI responses: `200` TokenResponse. `200 TokenResponse` for the recreated demo user.

**Errors.** `401` unauthenticated; `403` caller is not the demo user; `429` rate limit (bucket `demo`); `500` database error.

**Frontend mapping.** Dashboard **Reset Demo** button shown only when `data.is_demo`; `setSessionFromToken` replaces the saved session.

**Notes.** The recreated user gets a new ID and a new Hindsight bank ID. If remote clear fails, local reset still proceeds; the old remote bank may remain.

## 9.7 Health

### 9.7.1 API-11 — GET `/api/v1/health`

**Auth:** Public. **Rate limit:** Not rate-limited.

**Purpose.** Public liveness/readiness summary of the database and integrations.

**Request.** None.

**Behavior and side effects.** Runs `SELECT 1`; calls Hindsight health (3-second timeout); checks Gemini/Groq key presence; checks FFmpeg availability via `shutil.which`.

**Response.** OpenAPI responses: `200` Successful Response. `200`: status (`ok` or `degraded`), app_name, database_connected, database_dialect, Gemini flags/model, Groq flags/model, Hindsight configured/connected/url/message, ffmpeg_available.

**Errors.** Returns `200` with `degraded` when the database check fails; external failures are reported as false flags/messages rather than HTTP errors.

**Frontend mapping.** Not called by the frontend; developers may call it directly or from monitoring. `/docs` is also public.

**Notes.** Public route. Exposes configuration metadata (model names, URLs) and can take up to about 3 seconds when Hindsight is offline. No authentication or rate limit.

## 9.8 Memory

### 9.8.1 API-12 — GET `/api/v1/memory/status`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Report the user's bank ID and Hindsight configuration/connection status.

**Request.** None.

**Behavior and side effects.** Calls Hindsight health and derives the user's bank ID from the configured prefix and user ID.

**Response.** OpenAPI responses: `200` Successful Response. `200 {bank_id, configured, connected, api_url, message}`.

**Errors.** `401` unauthenticated; Hindsight failures are returned as `connected=false` with a message.

**Frontend mapping.** Not called directly; the Memory page uses `/memory/inspect`, which includes similar connection fields.

**Notes.** No rate limit.

### 9.8.2 API-13 — GET `/api/v1/memory/gemini-status`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Report whether Gemini is configured and whether the configured model appears in the available model list.

**Request.** None.

**Behavior and side effects.** Calls `gemini_service.validate_configured_model()`, which uses a cached `models.list()` result in the client instance (five-minute TTL).

**Response.** OpenAPI responses: `200` Successful Response. `200 {configured, configured_model, model_available, available_models (up to 25), message}`.

**Errors.** `401` unauthenticated; API/key errors are returned inside the payload with `model_available=false` and a message.

**Frontend mapping.** Not called by the frontend in current code.

**Notes.** No rate limit; the SDK call happens only when a key is configured and cache is stale.

### 9.8.3 API-14 — GET `/api/v1/memory/groq-status`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Report whether Groq is configured and whether the configured Groq model is listed.

**Request.** None.

**Behavior and side effects.** Calls `groq_service.validate_configured_model()`, checking models through the Groq SDK.

**Response.** OpenAPI responses: `200` Successful Response. `200 {configured, configured_model, model_available, available_models, message}` (same shape as Gemini status).

**Errors.** `401` unauthenticated; upstream failures are carried in the payload.

**Frontend mapping.** Not called by the frontend; video capability reads only configure flags.

**Notes.** The configured text model (`GROQ_MODEL`) is checked here; actual transcription uses `GROQ_WHISPER_MODEL`.

### 9.8.4 API-15 — GET `/api/v1/memory/inspect`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Show valid Hindsight memories and the local memory audit trail for the Memory page.

**Request.** Optional query `limit` (integer, default 50, allowed 1–200).

| Parameter | In | Required | Type |
|---|---|---|---|
| `limit` | query | No | `integer` |

**Behavior and side effects.** If Hindsight is configured, ensures the bank and lists valid memories (`state="valid"`), classifying observation items as `ai_inference` and others as `stored_fact`. Always loads the latest `MemoryEvent` rows for the user.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200 {bank_id, hindsight_configured, hindsight_connected, error_message, hindsight_memories[], audit_events[]}`.

**Errors.** `401`; `422` invalid limit; Hindsight errors are reported inside a `200` response with `hindsight_connected=false`.

**Frontend mapping.** `MemoryPage` header, connection banner, **Live Hindsight Bank Records**, and **Memory Operations Audit Trail**; Refresh Status reloads it.

**Notes.** Only `state="valid"` memories are listed, so invalidated items disappear from the live list. Audit events are local rows, not a full remote mirror.

### 9.8.5 API-16 — POST `/api/v1/memory/retain`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `MemoryRetainRequest` (`application/json`).

**Purpose.** Manually store a creator fact or preference in persistent memory.

**Request.** JSON body `MemoryRetainRequest`: `content` (3–2,000 characters), `context` (default `creator_preference`), optional `tags[]`, `memory_kind` (default `stored_fact`).

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `content` | `string` | Yes | min len 3; max len 2000 |
| `context` | `string` | No | max len 120; default `creator_preference` |
| `tags` | `array<string>` | No | — |
| `memory_kind` | `string` | No | max len 40; default `stored_fact` |

**Behavior and side effects.** Sanitizes text, derives the bank ID, tries to create the bank and retain the memory with tags, and always writes a `MemoryEvent` audit row with the sync result.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200 {bank_id, hindsight_synced, status, items_count, operation_id, error_message, event_id}`.

**Errors.** `401`; `422` validation. When Hindsight is unavailable, returns `200` with `hindsight_synced=false`, `status="unavailable"` (or failure status), and an error message.

**Frontend mapping.** `MemoryPage` **Retain New Preference** card → **Retain to Hindsight**; toast reports synced or unavailable.

**Notes.** Not rate-limited. Local database tables are not changed by this call; only Hindsight and the audit table.

### 9.8.6 API-17 — POST `/api/v1/memory/recall`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `MemoryRecallRequest` (`application/json`).

**Purpose.** Query persistent memory for facts relevant to a prompt, with local database fallback.

**Request.** JSON body `MemoryRecallRequest`: `query` (2–500 characters), `budget` (default `mid`), optional `tags[]`.

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `query` | `string` | Yes | min len 2; max len 500 |
| `budget` | `string` | No | default `mid` |
| `tags` | `array<string> | null` | No | — |

**Behavior and side effects.** Calls Hindsight recall when configured; also builds relational fallback facts from profile, avoided topics, and the latest four feedback rows. Logs a `recall` audit event.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200 {bank_id, hindsight_connected, memory_used_summary, error_message, hindsight_memories[], relational_fallback_facts[]}`.

**Errors.** `401`; `422` validation. Hindsight failures return fallback facts with `hindsight_connected=false`.

**Frontend mapping.** `MemoryPage` **Recall Memories** card → **Query Recall**; results are tagged `[Hindsight]` or `[Local DB Fallback]`.

**Notes.** The fallback list is independent of remote memory and may still return data after **Clear Bank**.

### 9.8.7 API-18 — POST `/api/v1/memory/reflect`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `MemoryReflectRequest` (`application/json`).

**Purpose.** Ask Hindsight to synthesize patterns from stored memories into a reflective answer.

**Request.** JSON body `MemoryReflectRequest`: `query` (3–500 characters), `budget` (default `mid`), optional `context`.

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `query` | `string` | Yes | min len 3; max len 500 |
| `budget` | `string` | No | default `mid` |
| `context` | `string | null` | No | — |

**Behavior and side effects.** If Hindsight is configured, calls reflect with `include_facts=True`, returns synthesis text and the facts used, and logs a `reflect` audit event. If unconfigured, returns an unavailable result without an audit event.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200 {bank_id, hindsight_synced, synthesis_text, based_on_facts[], error_message}`.

**Errors.** `401`; `422` validation. Hindsight unavailability is reported in the payload, not as an HTTP failure.

**Frontend mapping.** `MemoryPage` synthesis question and **Run Hindsight Reflect** button.

**Notes.** CreatorOS itself does not call Gemini for this endpoint; synthesis is performed by Hindsight.

### 9.8.8 API-19 — PATCH `/api/v1/memory/{memory_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `MemoryCurateRequest` (`application/json`).

**Purpose.** Curate one Hindsight memory: invalidate/restore it or update its text.

**Request.** Path `memory_id` (string); JSON body `MemoryCurateRequest`: optional `new_text`, `invalidate` (default false), `reason` (max 255, default `Creator correction`).

| Parameter | In | Required | Type |
|---|---|---|---|
| `memory_id` | path | Yes | `string` |

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `new_text` | `string | null` | No | — |
| `invalidate` | `boolean` | No | default `false` |
| `reason` | `string` | No | max len 255; default `Creator correction` |

**Behavior and side effects.** Delegates to Hindsight update_memory with state (`invalidated` when true, otherwise `valid`) and optional sanitized text. Returns the service result object.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200` service result with success/message plus memory details; exact keys vary by success/failure branch.

**Errors.** `401`; `422`; Hindsight failure returns a `200` body with `success=false` and a message.

**Frontend mapping.** `MemoryPage` **Invalidate** button on live records sends `invalidate=true`; no UI for editing text.

**Notes.** Not rate-limited. Curate does not write a `MemoryEvent` row through this route; the local audit trail is unchanged.

### 9.8.9 API-20 — DELETE `/api/v1/memory/bank`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Clear valid memories in the user's Hindsight bank.

**Request.** No body.

**Behavior and side effects.** When Hindsight is configured, calls `clear_bank_memories(bank_id)` and logs a `delete` audit event; when unconfigured, reports not cleared.

**Response.** OpenAPI responses: `200` Successful Response. `200 {bank_id, hindsight_cleared, message}` (from `clear_user_memories`).

**Errors.** `401`; Hindsight failure is reported in the response fields.

**Frontend mapping.** `MemoryPage` **Clear Bank** button in the banner; there is no confirmation dialog.

**Notes.** Not rate-limited. Remote clear does not delete local profile, preferences, or feedback; local fallback recall can still return them.

### 9.8.10 API-21 — POST `/api/v1/memory/before-after-demo`

**Auth:** JWT required. **Rate limit:** Rate-limited (bucket `ai_memory`, 30/min default).

**Request schema:** `BeforeAfterDemoRequest` (`application/json`).

**Purpose.** Run the two-session memory proof: generic Session 1, store feedback, recall, adapted Session 2.

**Request.** JSON body `BeforeAfterDemoRequest`: `topic_prompt` (default Reel idea request, 5–400 characters), `feedback_text` (default Telugu-English directive, 5–1,000 characters), `allow_preview_fallback` (default false).

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `topic_prompt` | `string` | No | min len 5; max len 400; default `Create an Instagram Reel idea about using AI tools effectively` |
| `feedback_text` | `string` | No | min len 5; max len 600; default `I prefer Telugu-English explanations. Avoid overly technical introductions. Give practical examples for college students.` |
| `allow_preview_fallback` | `boolean` | No | default `false` |

**Behavior and side effects.** If Gemini is missing and fallback false → `503`. Session 1 calls Gemini without memory (or offline baseline). Stores a rating-2 rejected `ContentFeedback` (no content item) and sets `preferred_language="Telugu-English"` when feedback contains `telugu`. Retains feedback in Hindsight, recalls memories, forces feedback into the prompt list if missing, then runs Session 2 with memory (or offline example).

**Response.** OpenAPI responses: `200` BeforeAfterDemoResponse; `422` HTTPValidationError. `200 BeforeAfterDemoResponse`: session_1_baseline, feedback_stored, hindsight_retain_synced, hindsight_recall_synced, recalled_memories[], memory_used_summary, session_2_adapted, what_changed_and_why, hindsight_status_note.

**Errors.** `503` missing Gemini key (fallback off); mapped Gemini `401/404/429/502/504`; `429` own AI rate limit; `422` validation; `401`.

**Frontend mapping.** `MemoryPage` first panel **Run Live Before & After Proof**; fallback checkbox defaults to checked on this page.

**Notes.** Rate-limited (`ai_memory`). This demonstration writes real feedback and can overwrite the saved preferred language. Gemini failure with fallback on switches to preview examples, including Session 2.

## 9.9 Content Studio and Library

### 9.9.1 API-22 — POST `/api/v1/content/ideas/generate`

**Auth:** JWT required. **Rate limit:** Rate-limited (bucket `ai_content`, 30/min default).

**Request schema:** `GenerateIdeasRequest` (`application/json`).

**Purpose.** Run memory-aware idea discovery and save the resulting topic opportunities.

**Request.** JSON body `GenerateIdeasRequest`: `topic_focus` (default `Weekly high-retention creator ideas`, 3–400 chars), optional `platforms[]`, `allow_preview_fallback` (default false).

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `topic_focus` | `string` | No | min len 3; max len 400; default `Weekly high-retention creator ideas` |
| `platforms` | `array<string>` | No | — |
| `allow_preview_fallback` | `boolean` | No | default `false` |

**Behavior and side effects.** Rate-limited (`ai_content`). Runs orchestrator workflow `idea_discovery` (CreatorIntelligence → ResearchTrend → ContentStrategy) with recall and reflect. Maps each `topic_opportunities` item to a `ContentIdea` with status `suggested`; no opportunities yields an empty list.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200 {ideas: ContentIdeaResponse[], agent_run: AgentRunResponse}`.

**Errors.** `503` missing Gemini key (fallback off); mapped Gemini `401/404/429/502/504`; `429` own limiter; `422` validation; `401`.

**Frontend mapping.** `StudioPage` **Discover Memory-Aware Ideas**; prepends returned ideas to the list and shows the run graph.

**Notes.** Failed runs remain in history. With preview fallback on, returned ideas are structural previews even though `source_label` is still the generic generated label; inspect the run trace.

### 9.9.2 API-23 — GET `/api/v1/content/ideas`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** List the creator's ideas for the Studio idea pipeline and Dashboard recommendations.

**Request.** No parameters.

**Behavior and side effects.** Returns the latest 40 ideas for the user ordered by creation time descending.

**Response.** OpenAPI responses: `200` array[ContentIdeaResponse]. `200 ContentIdeaResponse[]`: id, title, angle, platform, suggested_format, relevance_explanation, source_label, memory_used_summary, status, is_demo, created_at.

**Errors.** `401`.

**Frontend mapping.** `StudioPage` load and `DashboardPage` recommended ideas (dashboard uses `/dashboard` summary, not this endpoint directly).

**Notes.** No pagination beyond the fixed limit of 40.

### 9.9.3 API-24 — PATCH `/api/v1/content/ideas/{idea_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `UpdateIdeaRequest` (`application/json`).

**Purpose.** Update an idea's decision status and record accepted/rejected decisions in memory.

**Request.** Path `idea_id` (integer); JSON body `UpdateIdeaRequest`: `status` in `suggested|accepted|rejected|converted`, optional `rejection_reason`.

| Parameter | In | Required | Type |
|---|---|---|---|
| `idea_id` | path | Yes | `integer` |

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `status` | `string` | Yes | enum: `suggested`, `accepted`, `rejected`, `converted` |
| `rejection_reason` | `string | null` | No | — |

**Behavior and side effects.** Checks ownership, updates status. For `accepted` or `rejected`, calls Hindsight retain with the decision; rejected uses `memory_kind="feedback_lesson"`, accepted uses `stored_fact`. Hindsight failure is non-blocking.

**Response.** OpenAPI responses: `200` ContentIdeaResponse; `422` HTTPValidationError. `200 ContentIdeaResponse` with updated status.

**Errors.** `404` idea not found/not owned; `422` invalid status; `401`.

**Frontend mapping.** `StudioPage` **Accept & Use** (status accepted, then loads title into the topic field) and **Reject** (status rejected with fixed reason); `converted` is not sent by the UI.

**Notes.** Studio does not pass `idea_id` to `/content/generate`, so accepted ideas stay `accepted` rather than becoming `converted`.

### 9.9.4 API-25 — POST `/api/v1/content/generate`

**Auth:** JWT required. **Rate limit:** Rate-limited (bucket `ai_content`, 30/min default).

**Request schema:** `GenerateContentRequest` (`application/json`).

**Purpose.** Generate a memory-aware script and optional cross-platform adaptations, save them as draft content with versions.

**Request.** JSON body `GenerateContentRequest`: `topic` (required, 3–500 chars), `platforms[]` (default Instagram, YouTube, LinkedIn, X), `content_format` (default `Reel Script`), optional `language`, `tone`, `include_platform_adaptation` (default true), `idea_id`, `allow_preview_fallback`.

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `topic` | `string` | Yes | min len 3; max len 500 |
| `platforms` | `array<string>` | No | — |
| `content_format` | `string` | No | max len 80; default `Reel Script` |
| `language` | `string | null` | No | — |
| `tone` | `string | null` | No | — |
| `include_platform_adaptation` | `boolean` | No | default `true` |
| `idea_id` | `integer | null` | No | — |
| `allow_preview_fallback` | `boolean` | No | default `false` |

**Behavior and side effects.** Rate-limited (`ai_content`). Chooses `cross_platform_campaign` if adaptation is true and more than one platform is selected, else `script_generation`. Runs the orchestrator. On success, saves the ScriptWriter item for the first platform and one item per PlatformAdaptation package, each with version 1. Sets `generation_source` to `offline_structural_preview` if any message used preview, else `gemini_llm`. Marks an owned `idea_id` as `converted`. Commits all items at the end.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200 {items: ContentItemResponse[], brand_voice: object, agent_run: AgentRunResponse}`. `duplicate_warning` and `reuse_suggestion` are null in this response.

**Errors.** `503` missing Gemini key (fallback off); mapped Gemini `401/404/429/502/504`; `429` own limiter; `422` validation; `401`. A run with status `needs_review` still returns `200` with saved items.

**Frontend mapping.** `StudioPage` **Generate Tailored Content Package**; frontend sets `include_platform_adaptation = selectedPlatforms.length > 1` and never sends `idea_id`.

**Notes.** Multi-platform runs can produce a core script for the first platform plus a package for that same platform. Failed runs stop before any content items are saved.

### 9.9.5 API-26 — POST `/api/v1/content/{item_id}/regenerate-section`

**Auth:** JWT required. **Rate limit:** Rate-limited (bucket `ai_content`, 30/min default).

**Request schema:** `RegenerateSectionRequest` (`application/json`).

**Purpose.** Regenerate one section (hook, body, CTA, hashtags) of an existing item and append a version.

**Request.** Path `item_id`; JSON body `RegenerateSectionRequest`: `section` in `hook|body|cta|hashtags`, `instruction` (max 400, default `Make it sharper and better aligned with my audience`), `allow_preview_fallback` (default false).

| Parameter | In | Required | Type |
|---|---|---|---|
| `item_id` | path | Yes | `integer` |

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `section` | `string` | Yes | enum: `hook`, `body`, `cta`, `hashtags` |
| `instruction` | `string` | No | max len 400; default `Make it sharper and better aligned with my audience` |
| `allow_preview_fallback` | `boolean` | No | default `false` |

**Behavior and side effects.** Rate-limited (`ai_content`). Recalls memory with `budget="low"` and logs a recall audit row. If Gemini is not configured and fallback off → `503`; if key is missing and fallback on, builds a bracketed placeholder (`[{language} Revised SECTION] ... tailored per: ...`). Otherwise calls Gemini with `_SectionRegenOut`. Hashtags are split on commas/whitespace. Appends `ContentVersion` (`created_by_agent="ScriptWriterAgent"`) and commits.

**Response.** OpenAPI responses: `200` ContentItemResponse; `422` HTTPValidationError. `200 ContentItemResponse` (updated fields; duplicate/reuse fields null).

**Errors.** `404` item not owned/missing; `503` missing Gemini key without fallback; mapped Gemini `401/404/429/502/504`; `429` own limiter; `422` invalid section/long instruction; `401`.

**Frontend mapping.** `StudioPage` regenerate buttons; instruction is fixed to `Make this sharper, more conversational, and aligned with my recalled creator preferences`.

**Notes.** A configured-but-failing Gemini call raises the mapped error even when fallback is on. No `AgentRun` or token `UsageRecord` is created by this direct call.

### 9.9.6 API-27 — GET `/api/v1/content`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** List and filter the creator's Content Library with duplicate warnings and reuse tips.

**Request.** Optional query `q` (title/body/topic search), `platform` (case-insensitive partial), `status` (exact).

| Parameter | In | Required | Type |
|---|---|---|---|
| `q` | query | No | `string | null` |
| `platform` | query | No | `string | null` |
| `status` | query | No | `string | null` |

**Behavior and side effects.** Filters by `user_id`; orders by `updated_at` descending; limits to 100 items. For each returned item, compares lowercase title with other returned titles (`SequenceMatcher` ratio ≥ 0.78 adds `duplicate_warning`) and adds a `reuse_suggestion` for YouTube/Instagram draft or approved items.

**Response.** OpenAPI responses: `200` array[ContentItemResponse]; `422` HTTPValidationError. `200 ContentItemResponse[]` with all content fields plus `duplicate_warning` and `reuse_suggestion`.

**Errors.** `401`; database errors `500`.

**Frontend mapping.** `LibraryPage` search/filter list; a request fires on every filter or query change.

**Notes.** Duplicate checks only compare items present in the current filtered response, not the entire library. Search is case-insensitive via `ILIKE`/`ilike` in SQLAlchemy and has no debounce in the UI.

### 9.9.7 API-28 — GET `/api/v1/content/learning/history`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Return recent creator feedback and learned lessons.

**Request.** None.

**Behavior and side effects.** Returns the latest 50 `ContentFeedback` rows for the authenticated user, newest first.

**Response.** OpenAPI responses: `200` array[ContentFeedbackResponse]. `200 ContentFeedbackResponse[]` with item link, rating, verdict, text fields, lesson, retention flag/note, created_at.

**Errors.** `401`.

**Frontend mapping.** Not called directly by a page; Analytics overview includes feedback patterns, and Library detail embeds feedback for one item.

**Notes.** Useful for API clients and debugging the learning loop.

### 9.9.8 API-29 — GET `/api/v1/content/{item_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Return one content item with its full version history and feedback entries.

**Request.** Path `item_id` (integer).

| Parameter | In | Required | Type |
|---|---|---|---|
| `item_id` | path | Yes | `integer` |

**Behavior and side effects.** Loads the owned item with versions sorted by version number descending and feedback entries.

**Response.** OpenAPI responses: `200` ContentDetailResponse; `422` HTTPValidationError. `200 ContentDetailResponse` = item fields + `versions[]` + `feedback_entries[]`.

**Errors.** `404` not found/not owned; `401`.

**Frontend mapping.** `LibraryPage` **Versions & Detail** and title click; detail panel shows title, memory badge, body, version list.

**Notes.** Duplicate warning/reuse suggestion are not computed by this detail route (they remain null).

### 9.9.9 API-30 — POST `/api/v1/content`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `CreateContentRequest` (`application/json`).

**Purpose.** Manually create a content item and initial version without AI.

**Request.** JSON body `CreateContentRequest`: required `title` (2–255) and `body` (min 3); optional `topic`, `platform`, `content_type`, `language`, `tone`, `hook`, `cta`, `hashtags[]`.

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `title` | `string` | Yes | min len 2; max len 255 |
| `topic` | `string` | No | max len 255; default empty |
| `platform` | `string` | No | max len 40; default `Instagram` |
| `content_type` | `string` | No | max len 64; default `reel_script` |
| `language` | `string` | No | max len 80; default `English` |
| `tone` | `string` | No | max len 120; default `Practical` |
| `hook` | `string` | No | default empty |
| `body` | `string` | Yes | min len 3 |
| `cta` | `string` | No | default empty |
| `hashtags` | `array<string>` | No | — |

**Behavior and side effects.** Inserts a `ContentItem` with status `draft`, `contributing_agents=["manual"]`, `memory_used_summary="Created manually in Content Studio"`, `generation_source="manual"`; topic defaults to title if omitted. Adds `ContentVersion` v1 (`change_summary="Initial manual draft"`, `created_by_agent="user"`).

**Response.** OpenAPI responses: `201` ContentItemResponse; `422` HTTPValidationError. `201 ContentItemResponse`.

**Errors.** `422` validation; `401`; `500` database error.

**Frontend mapping.** Not called by the frontend in current code; the Studio creates content through `/content/generate`.

**Notes.** API-only creation path. It does not set `idea_id` or `agent_run_id`; the caller receives no duplicate/reuse fields.

### 9.9.10 API-31 — PATCH `/api/v1/content/{item_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `UpdateContentRequest` (`application/json`).

**Purpose.** Edit content fields and/or status, always saving a new version snapshot.

**Request.** Path `item_id`; JSON body `UpdateContentRequest`: optional `title` (2–255), `hook`, `body`, `cta`, `hashtags[]`, `status` in `draft|approved|archived`; `change_summary` (default `Edited in Content Studio`, max 255).

| Parameter | In | Required | Type |
|---|---|---|---|
| `item_id` | path | Yes | `integer` |

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `title` | `string | null` | No | — |
| `hook` | `string | null` | No | — |
| `body` | `string | null` | No | — |
| `cta` | `string | null` | No | — |
| `hashtags` | `array<string> | null` | No | — |
| `status` | `string | null` | No | — |
| `change_summary` | `string` | No | max len 255; default `Edited in Content Studio` |

> Manual correction from source review: in `schemas/content.py`, `status` is `Optional[Literal["draft", "approved", "archived"]]`; the flattened schema in `facts.json` omits that Literal. The route accepts only those three values.

**Behavior and side effects.** Checks ownership, applies provided fields, computes highest existing version number + 1, and inserts a `ContentVersion` with `created_by_agent="user"`.

**Response.** OpenAPI responses: `200` ContentItemResponse; `422` HTTPValidationError. `200 ContentItemResponse`.

**Errors.** `404`; `422` invalid title/status; `401`.

**Frontend mapping.** `StudioPage` Save Draft / Approve; `LibraryPage` Approve/Archive with change summary `Status updated to {status}`.

**Notes.** A status-only change still creates a version. `published_verified` is not accepted by the schema. The response does not compute duplicate/reuse fields.

### 9.9.11 API-32 — DELETE `/api/v1/content/{item_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Delete a content item and its dependent versions/feedback.

**Request.** Path `item_id` (integer).

| Parameter | In | Required | Type |
|---|---|---|---|
| `item_id` | path | Yes | `integer` |

**Behavior and side effects.** Checks ownership, deletes the item; `content_versions` and linked `content_feedback` cascade; linked schedules and analytics have `content_item_id` set to null.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200 {deleted: true, id: item_id}`.

**Errors.** `404`; `401`.

**Frontend mapping.** `LibraryPage` **Delete** button; no confirmation dialog in current code.

**Notes.** Hindsight memories derived from the item are not deleted. Related schedule and analytics rows remain with a null item link.

### 9.9.12 API-33 — POST `/api/v1/content/{item_id}/feedback`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `ContentFeedbackRequest` (`application/json`).

**Purpose.** Record creator feedback for an item and retain the derived lesson in memory.

**Request.** Path `item_id`; JSON body `ContentFeedbackRequest`: required `rating` (1–5); optional `verdict` (default `accepted`: accepted|edited|rejected), `what_worked`, `what_to_improve`, `directive_text` (each max 1,000).

| Parameter | In | Required | Type |
|---|---|---|---|
| `item_id` | path | Yes | `integer` |

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `rating` | `integer` | Yes | min 1.0; max 5.0 |
| `verdict` | `string` | No | enum: `accepted`, `edited`, `rejected`; default `accepted` |
| `what_worked` | `string` | No | max len 1000; default empty |
| `what_to_improve` | `string` | No | max len 1000; default empty |
| `directive_text` | `string` | No | max len 1000; default empty |

**Behavior and side effects.** Checks ownership; builds `learned_lesson` from directive/improvement/keep-doing notes, or a rating fallback when all are empty; inserts and commits feedback; calls Hindsight retain as `feedback_lesson`; updates `retained_in_memory` and `memory_status_note`; commits again.

**Response.** OpenAPI responses: `200` ContentFeedbackResponse; `422` HTTPValidationError. `200 ContentFeedbackResponse`.

**Errors.** `404`; `422` rating outside 1–5 or invalid verdict; `401`. Hindsight failure does not fail the request; `retained_in_memory=false` and the error is in `memory_status_note`.

**Frontend mapping.** `StudioPage` **Teach Your Creator Agent** form → **Save Feedback & Retain in Hindsight**; clears the three text fields after success.

**Notes.** No rate limit and no AI call. Repeated submissions create duplicate feedback rows and Hindsight memories. Local fallback recall uses the latest four rows.

## 9.10 Agents

### 9.10.1 API-34 — GET `/api/v1/agents/catalog`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Return the specialized agent roster and the workflow-to-agent pipeline map.

**Request.** None.

**Behavior and side effects.** Serializes the eight agents and `WORKFLOW_PIPELINES` from the orchestrator registry.

**Response.** OpenAPI responses: `200` Successful Response. `200` object with agent catalog entries and workflow pipelines for the six workflow types.

**Errors.** `401`.

**Frontend mapping.** `AgentsPage` roster and pipeline reference.

**Notes.** The catalog includes `video_repurposing`, although the Agent Control Center dropdown excludes that option.

### 9.10.2 API-35 — POST `/api/v1/agents/orchestrate`

**Auth:** JWT required. **Rate limit:** Rate-limited (bucket `ai_agents`, 30/min default).

**Request schema:** `OrchestratorRunRequest` (`application/json`).

**Purpose.** Run a selected multi-agent workflow manually and return the full trace.

**Request.** JSON body `OrchestratorRunRequest`: `workflow_type` in `idea_discovery|script_generation|cross_platform_campaign|full_autonomous_pipeline|performance_learning` (default full pipeline); `request_text` (3–2,000 chars); `target_platforms[]`; `content_format`; optional language/tone overrides; `allow_preview_fallback`.

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `workflow_type` | `string` | No | enum: `idea_discovery`, `script_generation`, `cross_platform_campaign`, `full_autonomous_pipeline`, `performance_learning`; default `full_autonomous_pipeline` |
| `request_text` | `string` | Yes | min len 3; max len 2000 |
| `target_platforms` | `array<string>` | No | — |
| `content_format` | `string` | No | default `Reel Script` |
| `language_override` | `string | null` | No | — |
| `tone_override` | `string | null` | No | — |
| `allow_preview_fallback` | `boolean` | No | default `false` |

**Behavior and side effects.** Rate-limited (`ai_agents`). Runs the orchestrator (recall, optional reflect, agents sequentially, summary retention, usage rows). On success returns the run. On failure raises the mapped HTTP error with the failed run message.

**Response.** OpenAPI responses: `200` AgentRunResponse; `422` HTTPValidationError. `200 AgentRunResponse` with status, selected agents, summaries, memory operations/summary, duration, error fields, final outputs by agent, ordered messages.

**Errors.** `503` missing Gemini key; `401` bad key; `404` model missing; `429` Gemini or own limiter; `504` timeout; `502` malformed output; `422` validation. Failed runs are saved in history.

**Frontend mapping.** `AgentsPage` workflow select, prompt, fallback checkbox, **Execute Autonomous Workflow**; displays graph, handoffs, and recent runs.

**Notes.** `video_repurposing` is not accepted by this request schema; it runs only through the video analyze route. Usage: one `agent_run` unit per run, plus `llm_tokens` when tokens were used (including completed steps of a failed run).

### 9.10.3 API-36 — GET `/api/v1/agents/runs`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** List recent agent runs for the creator, with ordered messages.

**Request.** Optional query `limit` (integer, default 20, allowed 1–100).

| Parameter | In | Required | Type |
|---|---|---|---|
| `limit` | query | No | `integer` |

**Behavior and side effects.** Returns the user's runs newest first up to `limit`, serialized with all messages.

**Response.** OpenAPI responses: `200` array[AgentRunResponse]; `422` HTTPValidationError. `200 AgentRunResponse[]`.

**Errors.** `401`; `422` invalid limit.

**Frontend mapping.** `AgentsPage` recent runs list; after an action the page reloads it.

**Notes.** Response size grows with messages per run; there is no pagination beyond the limit.

### 9.10.4 API-37 — GET `/api/v1/agents/runs/{run_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Fetch one owned agent run trace.

**Request.** Path `run_id` (integer).

| Parameter | In | Required | Type |
|---|---|---|---|
| `run_id` | path | Yes | `integer` |

**Behavior and side effects.** Loads the run with messages by ID and `user_id`.

**Response.** OpenAPI responses: `200` AgentRunResponse; `422` HTTPValidationError. `200 AgentRunResponse`.

**Errors.** `404` not found/not owned; `401`.

**Frontend mapping.** `AgentsPage` run selection uses the list data; this endpoint is available to API clients and not required by the page.

**Notes.** Failed runs and review-needed runs are returned normally with their status and error summary.

## 9.11 Analytics and Learning

### 9.11.1 API-38 — GET `/api/v1/analytics/overview`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Return the analytics dashboard aggregates, trends, distributions, feedback patterns, and records.

**Request.** None.

**Behavior and side effects.** Loads all content items, schedules, analytics records (ascending by date), and feedback for the user. Splits records by `is_sample_demo`; computes counts (created, approved, scheduled, published_verified), engagement totals across **all** records, platform/format distributions from content items, trend points per record, feedback patterns, and a data-integrity label.

**Response.** OpenAPI responses: `200` Successful Response. `200` object with `counts`, `engagement_totals`, `data_integrity` (label, real/sample counts, explanation), `platform_distribution`, `format_distribution`, `performance_trends`, `feedback_patterns`, `records`.

**Errors.** `401`; `500` database error.

**Frontend mapping.** `AnalyticsPage` KPI cards, charts, integrity banner, and feedback history.

**Notes.** No pagination; all user records are loaded. `published_verified` count is normally zero because no route sets that status. Totals include sample demo records when present; there is no real-only total.

### 9.11.2 API-39 — POST `/api/v1/analytics/records`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `CreateAnalyticsRecordRequest` (`application/json`).

**Purpose.** Log one real, non-demo performance record manually.

**Request.** JSON body `CreateAnalyticsRecordRequest`: required `platform` (1–40 chars); optional `content_item_id`, `content_format` (default `Reel`), non-negative `views`, `likes`, `comments`, `shares`, `saves`, `watch_time_seconds`, `ctr_percent` (0–100), `notes` (max 500).

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `content_item_id` | `integer | null` | No | — |
| `platform` | `string` | Yes | min len 1; max len 40 |
| `content_format` | `string` | No | max len 64; default `Reel` |
| `views` | `integer` | No | min 0.0; default `0` |
| `likes` | `integer` | No | min 0.0; default `0` |
| `comments` | `integer` | No | min 0.0; default `0` |
| `shares` | `integer` | No | min 0.0; default `0` |
| `saves` | `integer` | No | min 0.0; default `0` |
| `watch_time_seconds` | `number` | No | min 0.0; default `0.0` |
| `ctr_percent` | `number` | No | min 0.0; max 100.0; default `0.0` |
| `notes` | `string` | No | max len 500; default empty |

**Behavior and side effects.** If `content_item_id` is provided, verifies it belongs to the caller. Inserts an `AnalyticsRecord` with `is_sample_demo=false` and commits.

**Response.** OpenAPI responses: `201` AnalyticsRecordResponse; `422` HTTPValidationError. `201 AnalyticsRecordResponse` with all record fields.

**Errors.** `404` linked content item missing/not owned; `422` validation; `401`.

**Frontend mapping.** `AnalyticsPage` **Log Real Post Performance** form → **Save Real Metric**; the form sends platform, content_format, views, likes, saves, and note `Logged manually by creator`.

**Notes.** No rate limit and no external platform call. The API's `is_sample_demo` default in the model is true, but the route explicitly sets false. No update or delete endpoint exists for records.

### 9.11.3 API-40 — POST `/api/v1/analytics/learn`

**Auth:** JWT required. **Rate limit:** Rate-limited (bucket `ai_analytics`, 30/min default).

**Request schema:** `LearningTriggerRequest` (`application/json`).

**Purpose.** Run the Performance Learning workflow over recent feedback and analytics and retain a durable lesson.

**Request.** JSON body `LearningTriggerRequest`: `question` (5–500 chars, has a default), `allow_preview_fallback` (default false).

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `question` | `string` | No | min len 5; max len 500; default `What content patterns work best and what should my strategy emphasize next week?` |
| `allow_preview_fallback` | `boolean` | No | default `false` |

**Behavior and side effects.** Rate-limited (`ai_analytics`). Runs `performance_learning`: recall → reflect → PerformanceLearningAgent → ContentStrategyAgent, with the latest 10 feedback rows and 15 analytics rows (including sample flags) attached. On success, the orchestrator retains the durable lesson as `feedback_lesson` and records usage.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200 {learning_insights: object, updated_strategy: object, agent_run: AgentRunResponse}` where `learning_insights` includes what_works, needs_improvement, possible_explanations, suggested_experiments, future_strategy_changes, durable_memory_lesson, data_caveat.

**Errors.** `503` missing Gemini key (fallback off); mapped Gemini `401/404/429/502/504`; `429` own limiter; `422` validation; `401`.

**Frontend mapping.** `AnalyticsPage` **Run Performance Learning Agent**; sends fixed question `What content patterns appear to work best and what should we adjust next week?` and displays only `learning_insights`.

**Notes.** `updated_strategy` and `agent_run` are returned but not shown on the page. Hindsight offline does not fail the run; the lesson is logged as unsynced.

## 9.12 Smart Calendar

### 9.12.1 API-41 — GET `/api/v1/calendar`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** List internal calendar entries and calendar metadata.

**Request.** Optional query `start` and `end` as date-time strings; `scheduled_for` is filtered with `>= start` and `<= end` when supplied.

| Parameter | In | Required | Type |
|---|---|---|---|
| `start` | query | No | `string | null` |
| `end` | query | No | `string | null` |

**Behavior and side effects.** Returns owned entries ordered by `scheduled_for` ascending, plus the preferred posting frequency and an external-publishing-disconnected note.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200 {items: ScheduleResponse[], recommended_posting_frequency, external_publishing_connected: false, external_publishing_note}`.

**Errors.** `422` invalid date-time; `401`.

**Frontend mapping.** `CalendarPage` loads without date parameters and filters client-side to `scheduled_for <= now + 7 days` (weekly) or `<= now + 30 days` (monthly), with no lower bound.

**Notes.** Past entries are returned and displayed; only entries beyond the selected upper horizon are hidden. Scheduling is internal only.

### 9.12.2 API-42 — POST `/api/v1/calendar`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `CreateScheduleRequest` (`application/json`).

**Purpose.** Create an internal planning entry on the calendar.

**Request.** JSON body `CreateScheduleRequest`: required `title` (2–255), `platform`, `scheduled_for` (ISO date-time); optional `content_item_id`, `lifecycle_status` (default `scheduled_internal`; allowed enum includes external values but they are rejected), `notes` (max 1,000).

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `content_item_id` | `integer | null` | No | — |
| `title` | `string` | Yes | min len 2; max len 255 |
| `platform` | `string` | Yes | min len 1; max len 40 |
| `scheduled_for` | `string` | Yes | format date-time |
| `lifecycle_status` | `string` | No | enum: `planned`, `scheduled_internal`, `submitted_external`, `published_verified`; default `scheduled_internal` |
| `notes` | `string` | No | max len 1000; default empty |

**Behavior and side effects.** Rejects `submitted_external`/`published_verified` with `400`. Verifies an optional content item belongs to the caller. Inserts a `ContentSchedule` with `is_demo=false`.

**Response.** OpenAPI responses: `201` ScheduleResponse; `422` HTTPValidationError. `201 ScheduleResponse`: id, content_item_id, title, platform, scheduled_for, lifecycle_status, notes, external_post_id, is_demo, timestamps.

**Errors.** `400` external publication status; `404` content item not owned/missing; `422` validation; `401`.

**Frontend mapping.** `CalendarPage` Add form; `LibraryPage` **Schedule** sends the item ID, title, platform, `now + 24h`, status `scheduled_internal`, and note `Scheduled from Content Library`.

**Notes.** No external social network is contacted. `external_post_id` is not set by this route.

### 9.12.3 API-43 — PATCH `/api/v1/calendar/{schedule_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `UpdateScheduleRequest` (`application/json`).

**Purpose.** Update fields on an owned calendar entry.

**Request.** Path `schedule_id`; JSON body `UpdateScheduleRequest`: optional `title`, `platform`, `scheduled_for`, `lifecycle_status`, `notes`.

| Parameter | In | Required | Type |
|---|---|---|---|
| `schedule_id` | path | Yes | `integer` |

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `title` | `string | null` | No | — |
| `platform` | `string | null` | No | — |
| `scheduled_for` | `string | null` | No | — |
| `lifecycle_status` | `string | null` | No | — |
| `notes` | `string | null` | No | — |

**Behavior and side effects.** Checks ownership, rejects external statuses with `400`, applies provided non-null fields, and commits.

**Response.** OpenAPI responses: `200` ScheduleResponse; `422` HTTPValidationError. `200 ScheduleResponse`.

**Errors.** `404` entry missing/not owned; `400` external status; `422` invalid values; `401`.

**Frontend mapping.** `CalendarPage` **-1d** / **+1d** buttons send only the new `scheduled_for`.

**Notes.** `content_item_id` cannot be changed through this schema. It does not accept external publication statuses.

### 9.12.4 API-44 — DELETE `/api/v1/calendar/{schedule_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Delete an owned calendar entry.

**Request.** Path `schedule_id` (integer).

| Parameter | In | Required | Type |
|---|---|---|---|
| `schedule_id` | path | Yes | `integer` |

**Behavior and side effects.** Checks ownership and deletes the `ContentSchedule` row.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200 {deleted: true, id: schedule_id}`.

**Errors.** `404`; `401`.

**Frontend mapping.** `CalendarPage` trash button; no confirmation dialog.

**Notes.** Deleting a calendar entry does not affect the linked content item.

## 9.13 Video Intelligence

### 9.13.1 API-45 — GET `/api/v1/video/capabilities`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Report which media and transcription paths are available on this backend instance.

**Request.** None.

**Behavior and side effects.** Checks FFmpeg availability, Groq key presence, and settings for upload and Whisper.

**Response.** OpenAPI responses: `200` Successful Response. `200 {ffmpeg_available, groq_whisper_configured, whisper_model, max_upload_mb, transcript_workflow_available: true}`.

**Errors.** `401`.

**Frontend mapping.** `VideoPage` capability banner and mode hint.

**Notes.** `transcript_workflow_available` is always true because transcript import has no FFmpeg/Groq dependency. Does not probe whether the Groq key or model is actually valid.

### 9.13.2 API-46 — POST `/api/v1/video/upload`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `Body_upload_video_api_v1_video_upload_post` (`multipart/form-data`).

**Purpose.** Store an uploaded video/audio file, extract audio when possible, and optionally transcribe it with Groq Whisper.

**Request.** `multipart/form-data` fields: required `title` (form string; the UI falls back to the filename), optional `language` (default `en`), required `file`.

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `title` | `string` | Yes | — |
| `language` | `string` | No | default `en` |
| `file` | `binary` | Yes | — |

**Behavior and side effects.** Reads 1 MB chunks into memory until the size limit (100 MB default; over → `413`), then validates extension allowlist, MIME prefix (`video/`, `audio/`, or `application/octet-stream`), non-empty file, UUID filename, and destination containment. Probes duration; extracts/reuses audio; if FFmpeg unavailable sets `unavailable_ffmpeg`; if audio present but no Groq key sets `uploaded`; otherwise transcribes with Whisper and stores a transcript (`transcript_ready`) or records `failed`. Always inserts a `video_process` usage record and commits.

**Response.** OpenAPI responses: `201` UploadedVideoResponse; `422` HTTPValidationError. `201 UploadedVideoResponse` with metadata, processing_status, pipeline_notes, optional transcript, and clips.

**Errors.** `400` invalid extension/MIME or empty file; `413` size over limit; `422` missing title/file; `401`. Groq transcription failure returns `201` with `processing_status="failed"` and the error in notes.

**Frontend mapping.** `VideoPage` upload form with progress bar; sends title or filename and `language=en`.

**Notes.** Not rate-limited. Accepted file bytes are buffered in memory before writing. Files are not deleted by any API.

### 9.13.3 API-47 — POST `/api/v1/video/transcript-import`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `TranscriptImportRequest` (`application/json`).

**Purpose.** Create a transcript-only video session from user-provided timestamped segments.

**Request.** JSON body `TranscriptImportRequest`: required `title` (2–255), `segments[]` (min 1; each `start >= 0`, `end > 0`, non-empty `text`), optional `language` (default `en`).

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `title` | `string` | Yes | min len 2; max len 255 |
| `language` | `string` | No | max len 40; default `en` |
| `segments` | `array<TranscriptSegmentSchema>` | Yes | min items 1 |

**Behavior and side effects.** Rejects any segment with `end <= start` (`400`); computes duration as max end and joins text; inserts an `UploadedVideo` with empty `file_path`, filename `transcript_import.json`, status `transcript_ready`, and a `VideoTranscript` with source `user_provided_transcript`.

**Response.** OpenAPI responses: `201` UploadedVideoResponse; `422` HTTPValidationError. `201 UploadedVideoResponse` with transcript and empty clips.

**Errors.** `400` any invalid segment order; `422` validation; `401`.

**Frontend mapping.** `VideoPage` **Import Timestamped Transcript** form; parses `start|end|text` lines and silently drops invalid lines before sending.

**Notes.** No file is written. Clip export later fails with `422` because there is no source media file; analysis works.

### 9.13.4 API-48 — GET `/api/v1/video`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** List the creator's video/transcript sessions with transcripts and clips.

**Request.** None.

**Behavior and side effects.** Returns the latest 30 owned videos ordered by creation time descending, with transcript and clips eager-loaded.

**Response.** OpenAPI responses: `200` array[UploadedVideoResponse]. `200 UploadedVideoResponse[]`.

**Errors.** `401`.

**Frontend mapping.** `VideoPage` loadAll() list of sessions.

**Notes.** No pagination beyond 30. Serialized `download_ready` checks file existence on disk for each clip.

### 9.13.5 API-49 — GET `/api/v1/video/{video_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Fetch one owned video session with transcript and clips.

**Request.** Path `video_id` (integer).

| Parameter | In | Required | Type |
|---|---|---|---|
| `video_id` | path | Yes | `integer` |

**Behavior and side effects.** Loads the video with transcript/clips by ID and `user_id`.

**Response.** OpenAPI responses: `200` UploadedVideoResponse; `422` HTTPValidationError. `200 UploadedVideoResponse`.

**Errors.** `404` not found/not owned; `401`.

**Frontend mapping.** Not called directly by `VideoPage`; list/analyze responses supply the selected video. Available to API clients.

**Notes.** Path is declared after `/capabilities`, `/clips/...`, `/transcript-import`, and `/upload`, so those static routes are not captured as IDs.

### 9.13.6 API-50 — POST `/api/v1/video/{video_id}/analyze`

**Auth:** JWT required. **Rate limit:** Rate-limited (bucket `ai_video`, 30/min default).

**Request schema:** `AnalyzeVideoRequest` (`application/json`).

**Purpose.** Suggest grounded short-form clips from a transcript using the Video Intelligence workflow.

**Request.** Path `video_id`; JSON body `AnalyzeVideoRequest`: `allow_preview_fallback` (default false).

| Parameter | In | Required | Type |
|---|---|---|---|
| `video_id` | path | Yes | `integer` |

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `allow_preview_fallback` | `boolean` | No | default `false` |

**Behavior and side effects.** Rate-limited (`ai_video`). Requires an existing transcript with non-empty segments. Runs `video_repurposing`: CreatorIntelligence → VideoIntelligence → BrandVoice with the transcript segments as `extra_inputs.segments`. The agent clamps times to transcript min/max and returns clips. After a successful run, deletes old clips, inserts new `VideoClip` rows with server-built overlapping excerpts and `export_status="suggested"`, sets video status `analyzed`, and commits.

**Response.** OpenAPI responses: `200` UploadedVideoResponse; `422` HTTPValidationError. `200 UploadedVideoResponse` with the transcript and new clips.

**Errors.** `400` no transcript/segments; `404` video not owned/missing; `503` missing Gemini key; mapped Gemini `401/404/429/502/504`; `429` own limiter; `422`; `401`.

**Frontend mapping.** `VideoPage` **Identify Clip Opportunities**; sends the page-level fallback checkbox value and replaces the selected video with the response.

**Notes.** The route does not re-clamp clip times; clamping is in `VideoIntelligenceAgent`. Existing clips are deleted only after a successful run. A new analysis replaces clip rows; old exported files remain on disk without references. Each run records a work summary in Hindsight when available.

### 9.13.7 API-51 — PATCH `/api/v1/video/clips/{clip_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `UpdateClipRequest` (`application/json`).

**Purpose.** Edit clip bounds and optional metadata, recompute the excerpt, and invalidate any previous export.

**Request.** Path `clip_id`; JSON body `UpdateClipRequest`: optional `title` (2–255), `start_seconds` (>= 0), `end_seconds` (> 0), `hook`, `caption`, `platform`.

| Parameter | In | Required | Type |
|---|---|---|---|
| `clip_id` | path | Yes | `integer` |

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `title` | `string | null` | No | — |
| `start_seconds` | `number | null` | No | — |
| `end_seconds` | `number | null` | No | — |
| `hook` | `string | null` | No | — |
| `caption` | `string | null` | No | — |
| `platform` | `string | null` | No | — |

**Behavior and side effects.** Checks ownership; computes new bounds using stored values for omitted fields; rejects `end <= start` (`400`) and `end > duration + 0.5` when duration is known (`400`); rounds bounds to two decimals; updates metadata; recomputes excerpt from overlapping segments; if start/end were supplied, resets `export_status="suggested"` and clears `clip_file_path`; commits.

**Response.** OpenAPI responses: `200` VideoClipResponse; `422` HTTPValidationError. `200 VideoClipResponse` with `download_ready` derived from status, stored path, and file existence.

**Errors.** `404` clip not owned/missing; `400` invalid bounds; `422` invalid numbers/title; `401`.

**Frontend mapping.** `VideoPage` **Save Bounds** sends only `start_seconds` and `end_seconds`; parent state replaces the clip.

**Notes.** Metadata-only updates (title/hook/caption/platform) do not reset export status because no bounds were provided. UI number inputs step by 0.5 but are not the security boundary.

### 9.13.8 API-52 — POST `/api/v1/video/clips/{clip_id}/export`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Trim the clip into a real MP4 file with FFmpeg when a source file is available.

**Request.** Path `clip_id`; no body.

| Parameter | In | Required | Type |
|---|---|---|---|
| `clip_id` | path | Yes | `integer` |

**Behavior and side effects.** Checks ownership. Calls `export_video_clip()` with the video `file_path` (or `__missing__` when empty). It requires FFmpeg, an existing source file, an output directory, runs FFmpeg with a 120-second timeout and argument list (`-ss`, `-to`, libx264/aac, faststart), and requires a non-empty output. On failure sets status `ffmpeg_unavailable` or `failed`, commits, and raises `422`. On success stores path, sets `ready_for_download`, commits.

**Response.** OpenAPI responses: `200` VideoClipResponse; `422` HTTPValidationError. `200 VideoClipResponse` with `export_status="ready_for_download"`, `download_ready=true` when file exists.

**Errors.** `404` clip not owned/missing; `422` FFmpeg missing, source file missing (including transcript-only sessions), or FFmpeg error; `401`.

**Frontend mapping.** `VideoPage` **Trim Clip**; toast reports success or the `422` error message; the Download button appears when `download_ready` is true.

**Notes.** Not rate-limited. A configured FFmpeg failure is stored as `failed`; missing FFmpeg is stored as `ffmpeg_unavailable`. Browser Axios timeout is 45 seconds while FFmpeg timeout is 120 seconds.

### 9.13.9 API-53 — GET `/api/v1/video/clips/{clip_id}/download`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Stream an exported clip MP4 to its owner.

**Request.** Path `clip_id`; Bearer token required.

| Parameter | In | Required | Type |
|---|---|---|---|
| `clip_id` | path | Yes | `integer` |

**Behavior and side effects.** Checks ownership and that `export_status == "ready_for_download"` with a stored path (`409` otherwise); checks the file exists (`404` otherwise); returns `FileResponse` as `video/mp4` with filename `creatoros_clip_{clip_id}.mp4`.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200` binary MP4 stream with Content-Disposition filename.

**Errors.** `404` clip not owned/missing or exported file missing on disk; `409` not exported/ready; `401`.

**Frontend mapping.** `VideoPage` **Download** uses `fetch()` with Bearer header, converts to Blob, and triggers a download; a non-OK response shows a generic toast.

**Notes.** The server-side file path is never returned in JSON. Not rate-limited.

## 9.14 Audio Narration (Edge TTS)

### 9.14.1 API-54 — GET `/api/v1/audio/voices`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** List Microsoft Edge TTS neural voices available for narration.

**Request.** Optional query `locale` and `q` (case-insensitive search across voice name, friendly name, locale, language, gender).

| Parameter | In | Required | Type |
|---|---|---|---|
| `locale` | query | No | `string | null` |
| `q` | query | No | `string | null` |

**Behavior and side effects.** Calls `tts_service.list_voices()`, which uses an in-memory voice cache with a one-hour TTL; filters by locale prefix or text query; sorts by locale and short name.

**Response.** OpenAPI responses: `200` array[TTSVoiceInfo]; `422` HTTPValidationError. `200 TTSVoiceInfo[]`: short_name, friendly_name, locale, language, gender, personalities[].

**Errors.** `504` timeout fetching voices without cache; `503` upstream voice service unavailable without cache; `401`; TTS errors are mapped from `TTSServiceError`.

**Frontend mapping.** `AudioNarrationPanel` loads this on mount (both the Studio compact panel and the Video Producer narration panel).

**Notes.** No rate limit. Edge TTS has no API key; it uses Microsoft's online voice service. If a refresh fails but a cached list exists, the cached list is returned.

### 9.14.2 API-55 — POST `/api/v1/audio/generate`

**Auth:** JWT required. **Rate limit:** Rate-limited (bucket `media_tts`, 60/min default (RATE_LIMIT_MEDIA_PER_MINUTE)).

**Request schema:** `GenerateAudioRequest` (`application/json`).

**Purpose.** Synthesize narration text into an MP3 with Edge TTS and save it as a reusable audio record.

**Request.** JSON body `GenerateAudioRequest`: optional `title` (max 255), `content_item_id`, `text` (max 15,000); `voice` (default `en-US-AriaNeural`, 3–120 chars), `rate` matching `^[+-]\d{1,3}%$` (default `+0%`), `pitch` matching `^[+-]\d{1,3}Hz$` (default `+0Hz`).

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `title` | `string | null` | No | — |
| `content_item_id` | `integer | null` | No | — |
| `text` | `string | null` | No | — |
| `voice` | `string` | No | min len 3; max len 120; default `en-US-AriaNeural` |
| `rate` | `string` | No | default `+0%` |
| `pitch` | `string` | No | default `+0Hz` |

**Behavior and side effects.** Rate-limited (bucket `media_tts`, 60/min default). Verifies an optional content item belongs to the caller. If `text` is empty and a content item is supplied, composes text from hook + body + CTA. Rejects empty text (`400`). Title falls back to the content item title or the first 80 characters of text. Validates text length (config `EDGE_TTS_MAX_CHARS` 15,000), voice name pattern/catalog, rate (-50% to +100%), and pitch (-50Hz to +50Hz); streams MP3 through a temporary file; probes duration with ffprobe, falling back to Edge TTS boundary timing. Inserts `GeneratedAudio` status `ready` and a `tts_audio` usage record; commits.

**Response.** OpenAPI responses: `201` GeneratedAudioResponse; `422` HTTPValidationError. `201 GeneratedAudioResponse`: id, content_item_id, title, source_text, voice, language, rate, pitch, mime_type (`audio/mpeg`), size_bytes, duration_seconds, status, error_message, audio_ready, timestamps.

**Errors.** `404` content item not owned/missing; `400` empty text or TTS parameter validation; `422` schema validation; `502` upstream synthesis error; `504` Edge TTS timeout; `429` own limiter; `401`.

**Frontend mapping.** `AudioNarrationPanel` **Generate Audio (MP3)** / **Generate New Audio**; sends title, content_item_id, text, selected voice, rate, and `pitch: '+0Hz'`.

**Notes.** MP3 is stored under `AUDIO_EXPORT_DIR`. Edge TTS has no project API key, but it requires outbound network access to Microsoft's service. Voice catalog fetch failure during synthesis is tolerated so the synthesize call can still be attempted; the result is reported honestly.

### 9.14.3 API-56 — POST `/api/v1/audio/{audio_id}/regenerate`

**Auth:** JWT required. **Rate limit:** Rate-limited (bucket `media_tts`, 60/min default (RATE_LIMIT_MEDIA_PER_MINUTE)).

**Request schema:** `RegenerateAudioRequest` (`application/json`).

**Purpose.** Re-synthesize an existing narration record with updated text, voice, rate, pitch, or title.

**Request.** Path `audio_id`; JSON body `RegenerateAudioRequest`: optional `title`, `text`, `voice`, `rate`, `pitch`.

| Parameter | In | Required | Type |
|---|---|---|---|
| `audio_id` | path | Yes | `integer` |

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `title` | `string | null` | No | — |
| `text` | `string | null` | No | — |
| `voice` | `string | null` | No | — |
| `rate` | `string | null` | No | — |
| `pitch` | `string | null` | No | — |

**Behavior and side effects.** Rate-limited (`media_tts`). Loads the owned audio record, uses existing values for omitted fields, synthesizes a new MP3, probes duration, updates the record fields in place, records a `tts_audio_regen` usage row, commits, and deletes the previous MP3 file if its path changed.

**Response.** OpenAPI responses: `200` GeneratedAudioResponse; `422` HTTPValidationError. `200 GeneratedAudioResponse` for the updated record.

**Errors.** `404` audio not owned/missing; `400` TTS validation; `502` upstream synthesis error; `504` timeout; `429` limiter; `422`; `401`.

**Frontend mapping.** `AudioNarrationPanel` **Regenerate Current** when an audio record is selected/current; also called when no current audio exists (it then creates new audio).

**Notes.** No new audio record is created; the same row ID and file link stay. Any video project linked to this audio sees the updated file and duration.

### 9.14.4 API-57 — GET `/api/v1/audio`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** List the creator's saved narration records.

**Request.** Optional query `content_item_id` to filter by linked content item.

| Parameter | In | Required | Type |
|---|---|---|---|
| `content_item_id` | query | No | `integer | null` |

**Behavior and side effects.** Returns up to 50 owned `GeneratedAudio` rows ordered by `updated_at` descending; each is serialized with `audio_ready` derived from status, stored path, and file existence.

**Response.** OpenAPI responses: `200` array[GeneratedAudioResponse]; `422` HTTPValidationError. `200 GeneratedAudioResponse[]`.

**Errors.** `401`.

**Frontend mapping.** `VideoProducerStudio` workspace load and `AudioNarrationPanel` saved-audio selector.

**Notes.** Fixed limit of 50; no pagination.

### 9.14.5 API-58 — GET `/api/v1/audio/{audio_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Fetch one generated audio record.

**Request.** Path `audio_id` (integer).

| Parameter | In | Required | Type |
|---|---|---|---|
| `audio_id` | path | Yes | `integer` |

**Behavior and side effects.** Loads the audio row by ID and `user_id` and serializes it.

**Response.** OpenAPI responses: `200` GeneratedAudioResponse; `422` HTTPValidationError. `200 GeneratedAudioResponse`.

**Errors.** `404` not found/not owned; `401`.

**Frontend mapping.** Not called directly by the frontend; list and generate responses supply the panel state.

**Notes.** Does not return the server file path.

### 9.14.6 API-59 — GET `/api/v1/audio/{audio_id}/file`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Stream an MP3 for preview or download it as an attachment.

**Request.** Path `audio_id`; optional query `download` (default false).

| Parameter | In | Required | Type |
|---|---|---|---|
| `audio_id` | path | Yes | `integer` |
| `download` | query | No | `boolean` |

**Behavior and side effects.** Checks ownership and readiness (`status == "ready"` with a path), then returns `FileResponse` with `audio/mpeg`, a sanitized filename from the title, and disposition `inline` or `attachment`.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200` MP3 binary stream.

**Errors.** `404` audio not owned/missing or file missing on disk; `409` audio status not ready or no path; `401`.

**Frontend mapping.** `AudioNarrationPanel` uses `fetchAuthorizedBlobUrl('/audio/{id}/file')` for the inline audio preview and `downloadAuthorizedFile('/audio/{id}/file?download=true', ...)` for **Download MP3**.

**Notes.** Not rate-limited; requires Bearer auth, so the browser must fetch with the header rather than use a bare `<audio src>`.

### 9.14.7 API-60 — DELETE `/api/v1/audio/{audio_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Delete a saved narration record and its MP3 file.

**Request.** Path `audio_id` (integer).

| Parameter | In | Required | Type |
|---|---|---|---|
| `audio_id` | path | Yes | `integer` |

**Behavior and side effects.** Checks ownership, deletes the row (linked `video_projects.audio_id` becomes null), commits, then removes the MP3 from disk if it is inside the audio export directory.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200 {deleted: true, id: audio_id}`.

**Errors.** `404` not owned/missing; `401`.

**Frontend mapping.** No delete button in the current narration panel or Video Producer UI; available through API clients.

**Notes.** Deleting audio does not delete video projects. A project that relied on it can no longer render until another audio is attached.

## 9.15 Stock Video Search (Coverr)

### 9.15.1 API-61 — GET `/api/v1/stock-videos/capabilities`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Report whether Coverr stock video search is configured and related limits.

**Request.** None.

**Behavior and side effects.** Reads the active provider (`stock_video_service.default_provider_name` = `coverr`), the Coverr key presence, and settings.

**Response.** OpenAPI responses: `200` Successful Response. `200 {provider: "coverr", configured, max_clip_mb, attribution_required: true, attribution_credit: "Videos by Coverr", attribution_url: "https://coverr.co/?utm_source=creatoros_ai&utm_medium=referral&utm_campaign=api"}`.

**Errors.** `401`.

**Frontend mapping.** Not called directly by the frontend; `VideoProducerStudio` uses `/video-studio/capabilities` and `GET /stock-videos/search`.

**Notes.** Does not call Coverr; `configured: true` only means the key string is non-empty, not that Coverr accepts it.

### 9.15.2 API-62 — GET `/api/v1/stock-videos/search`

**Auth:** JWT required. **Rate limit:** Rate-limited (bucket `media_stock`, 60/min default (RATE_LIMIT_MEDIA_PER_MINUTE)).

**Purpose.** Search Coverr for stock video clips and return normalized metadata and attribution fields.

**Request.** Query: required `query` (1–200 chars); optional `orientation` (portrait|landscape|square; anything else means all), `sort` (popular|trending|date; anything else defaults to `popular`), `page` (1–50, default 1), `per_page` (1–30, default 12), `min_duration` (>=1 sec), `max_duration` (>=1 sec), `provider` (optional; only `coverr` is enabled).

| Parameter | In | Required | Type |
|---|---|---|---|
| `query` | query | Yes | `string` |
| `orientation` | query | No | `string | null` |
| `sort` | query | No | `string | null` |
| `page` | query | No | `integer` |
| `per_page` | query | No | `integer` |
| `min_duration` | query | No | `integer | null` |
| `max_duration` | query | No | `integer | null` |
| `provider` | query | No | `string | null` |

**Behavior and side effects.** Rate-limited (bucket `media_stock`, 60/min default). Resolves the provider (unknown provider returns `400`) and requires `COVERR_API_KEY` (`503` if missing). Calls `COVERR_API_BASE_URL` (default `https://api.coverr.co`) + `/videos` with `httpx`, authenticating with the `x-api-key` header. Parameters: `query` (truncated to 120 chars), `urls=true`, zero-based `page` (`page - 1`), `page_size` (route/service `per_page`, raised up to 3× capped at 100 when local square/duration filtering is active), `sort`, and `filter=is_premium:false` plus `is_vertical:true` for portrait or `is_vertical:false` for landscape (square and duration filters are applied client-side; portrait/landscape are server-filtered and also re-checked locally). Responses are cached in memory per key digest/query/filters for `COVERR_CACHE_TTL_SECONDS` (1 h default, minimum 60 s, max 200 entries). For each hit it reads `urls.mp4_preview` or fallback URLs, picks preview as `mp4_preview || mp4 || mp4_download` and download as `mp4 || mp4_download || mp4_preview` (HTTPS only), reads thumbnail/poster, duration (default 5.0 s), `max_width`/`max_height` (default 1920×1080), `is_vertical`, resolution labels (`360p preview`, `720p HD`, `source`), effective output width/height scaled when the HD label is lower than source, title (fallback tags or `Coverr Clip #{id}`), and builds the Coverr source URL (`https://coverr.co/videos/{slug}?utm_source=creatoros_ai&utm_medium=referral&utm_campaign=api`) or attribution URL. It reads `X-RateLimit-*` headers if present.

**Response.** OpenAPI responses: `200` StockVideoSearchResponse; `422` HTTPValidationError. `200 StockVideoSearchResponse`: provider (`coverr`), query, page, per_page, total_results, rate_limit_remaining, rate_limit_reset, attribution_credit (`Videos by Coverr`), attribution_url, results[] (provider `coverr`, external_id, title, thumbnail_url, preview_url, download_url, duration, width, height, aspect_ratio, available_resolutions[], author_name `Coverr`, author_url, source_url, attribution_text `Videos by Coverr`, scene_label).

**Errors.** `503` Coverr key missing or connection error; `504` Coverr timeout; `502` Coverr authentication (401/403), upstream HTTP error, invalid payload, or connection-level failure; `429` Coverr rate limit or own limiter; `400` disallowed provider or Coverr rejecting parameters (400/422); `422` invalid query params; `401`.

**Frontend mapping.** `VideoProducerStudio` **Search Footage**; sends query, orientation (omitted when `all`, which is the default), page, per_page=9; it does not send a sort value (backend defaults to popular). Scene suggestion buttons run the query immediately; Previous/Next page buttons page through results.

**Notes.** Coverr search results are normalized metadata; the backend does not proxy preview bytes. The browser plays Coverr/CDN-hosted previews; nginx CSP allows `coverr.co`, `*.coverr.co`, `storage.googleapis.com`, and `storage.cloud.google.com` for images/media. The API key is sent in the `x-api-key` header, and connection errors do not expose request details.

### 9.15.3 API-63 — POST `/api/v1/stock-videos/extract-scenes`

**Auth:** JWT required. **Rate limit:** Rate-limited (bucket `media_stock`, 60/min default (RATE_LIMIT_MEDIA_PER_MINUTE)).

**Request schema:** `ExtractScenesRequest` (`application/json`).

**Purpose.** Split a script into up to eight visual scene suggestions with short stock-video search queries.

**Request.** JSON body `ExtractScenesRequest`: optional `content_item_id`, `script_text` (max 15,000); `max_scenes` (1–8, default 5); `use_ai` (default true).

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `content_item_id` | `integer | null` | No | — |
| `script_text` | `string | null` | No | — |
| `max_scenes` | `integer` | No | min 1.0; max 8.0; default `5` |
| `use_ai` | `boolean` | No | default `true` |

**Behavior and side effects.** Rate-limited (`media_stock`). If `script_text` is empty, loads the owned content item and composes hook/body/CTA; `404` if missing and `400` if neither has text. Splits lines/sentences into up to `max_scenes` scene texts. If `use_ai` is true and Gemini is configured, calls Gemini structured output for 2–4 word Coverr search queries using the first 4,000 script characters; any `GeminiServiceError` is swallowed and it falls back to local keyword extraction. Keyword fallback strips bracketed cues, removes stopwords, and uses up to four terms (or `technology workspace laptop`). Returns `extraction_source` as `gemini_llm` or `keyword_extractor`.

**Response.** OpenAPI responses: `200` ExtractScenesResponse; `422` HTTPValidationError. `200 ExtractScenesResponse`: scenes[] (scene_number, scene_text, search_query, mood_or_visual) and extraction_source.

**Errors.** `404` content item not owned/missing; `400` empty script; `422` validation; `429` own limiter; `401`.

**Frontend mapping.** `VideoProducerStudio` **Suggest Scenes from Script**; sends script_text when present, otherwise content_item_id, max_scenes=5, use_ai=true; fills the search query with the first scene if the search box is empty.

**Notes.** Gemini failure does not produce an error here; the response honestly reports the keyword fallback source. No LLM token usage is recorded for this direct Gemini call.

## 9.16 AI Video Production

### 9.16.1 API-64 — GET `/api/v1/video-studio/capabilities`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Report readiness of the AI Video Producer components.

**Request.** None.

**Behavior and side effects.** Checks FFmpeg, always reports Edge TTS available, checks Coverr key presence, and lists supported dimensions and transitions.

**Response.** OpenAPI responses: `200` Successful Response. `200 {ffmpeg_available, edge_tts_available: true, stock_video_provider: "coverr", coverr_configured, max_stock_clip_mb, attribution_credit: "Videos by Coverr", attribution_url, aspect_ratios: ["9:16","16:9","1:1"], transitions: ["crossfade","none"]}`.

**Errors.** `401`.

**Frontend mapping.** `VideoProducerStudio` workspace load and capability banner.

**Notes.** `edge_tts_available` is a static true flag; actual TTS availability is discovered on first voice/synthesis call.

### 9.16.2 API-65 — GET `/api/v1/video-studio/projects`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** List recent AI Video Producer projects for the creator.

**Request.** None.

**Behavior and side effects.** Returns up to 40 owned `VideoProject` rows ordered by `updated_at` descending, with attached audio serialized and `output_ready` derived from status and file existence.

**Response.** OpenAPI responses: `200` array[VideoProjectResponse]. `200 VideoProjectResponse[]`.

**Errors.** `401`.

**Frontend mapping.** `VideoProducerStudio` workspace load; populates the saved projects selector and restores the first project when none is active.

**Notes.** Fixed limit of 40; no pagination.

### 9.16.3 API-66 — POST `/api/v1/video-studio/projects`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `CreateVideoProjectRequest` (`application/json`).

**Purpose.** Create a draft video project with script, optional audio and content links, aspect ratio, transition, and selected stock clips.

**Request.** JSON body `CreateVideoProjectRequest`: `title` (2–255); optional `content_item_id`, `audio_id`, `script_text` (max 15,000); `aspect_ratio` in `9:16|16:9|1:1` (default 9:16); `transition_style` in `crossfade|none`; `selected_clips` up to 15 `StockVideoClipItem` objects.

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `title` | `string` | Yes | min len 2; max len 255 |
| `content_item_id` | `integer | null` | No | — |
| `audio_id` | `integer | null` | No | — |
| `script_text` | `string` | No | max len 15000; default empty |
| `aspect_ratio` | `string` | No | enum: `9:16`, `16:9`, `1:1`; default `9:16` |
| `transition_style` | `string` | No | enum: `crossfade`, `none`; default `crossfade` |
| `selected_clips` | `array<StockVideoClipItem>` | No | — |

**Behavior and side effects.** Verifies owned content item and audio. For every selected clip, requires an enabled provider (`coverr`) and validates `download_url` as HTTPS on the provider's initial host allowlist (`coverr.co`, `cdn.coverr.co`, `storage.coverr.co`; no non-443 port, no embedded credentials, no CDN-only redirect hosts at save time), adds default attribution `Video by {author} on Coverr` if empty (Coverr search clips already carry `Videos by Coverr`), stores cleaned clips as JSON, builds a deduplicated attribution summary (`attribution (source URL)` joined by ` | `), and inserts a `draft` project at 0% progress.

**Response.** OpenAPI responses: `201` VideoProjectResponse; `422` HTTPValidationError. `201 VideoProjectResponse` (id, links, title, script, aspect/transition, selected clips, draft status, progress, attribution, error, audio, timestamps).

**Errors.** `404` referenced content/audio not owned or missing; `400` invalid clip URL host/scheme/port/credentials; `422` schema validation; `401`.

**Frontend mapping.** `VideoProducerStudio` `persistProject()` creates a project on the first **Create Project Draft** click, audio generation/selection, or **Generate Final Video** action. Selecting clips alone only auto-saves when a project is already active; opening a prefill from a Studio `contentId` does not create a row.

**Notes.** No stock clip is downloaded at creation time. Clip download hosts are restricted initially to `coverr.com`.

### 9.16.4 API-67 — GET `/api/v1/video-studio/projects/{project_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Fetch one owned video project with status, progress, audio, and output metadata.

**Request.** Path `project_id` (integer).

| Parameter | In | Required | Type |
|---|---|---|---|
| `project_id` | path | Yes | `integer` |

**Behavior and side effects.** Loads the project with its audio relation and serializes it, including derived `output_ready`.

**Response.** OpenAPI responses: `200` VideoProjectResponse; `422` HTTPValidationError. `200 VideoProjectResponse`.

**Errors.** `404` not owned/missing; `401`.

**Frontend mapping.** `VideoProducerStudio` polls this endpoint every 1.2 seconds while status is queued, downloading_clips, or rendering.

**Notes.** No rate limit. Polling is cleared when the status leaves the active render states.

### 9.16.5 API-68 — PATCH `/api/v1/video-studio/projects/{project_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `UpdateVideoProjectRequest` (`application/json`).

**Purpose.** Update project fields, references, audio attachment, or selected clips.

**Request.** Path `project_id`; JSON body `UpdateVideoProjectRequest`: optional `title`, `content_item_id`, `audio_id`, `clear_audio` (default false), `script_text`, `aspect_ratio`, `transition_style`, `selected_clips` (up to 15).

| Parameter | In | Required | Type |
|---|---|---|---|
| `project_id` | path | Yes | `integer` |

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `title` | `string | null` | No | — |
| `content_item_id` | `integer | null` | No | — |
| `audio_id` | `integer | null` | No | — |
| `clear_audio` | `boolean` | No | default `false` |
| `script_text` | `string | null` | No | — |
| `aspect_ratio` | `string | null` | No | — |
| `transition_style` | `string | null` | No | — |
| `selected_clips` | `array<StockVideoClipItem> | null` | No | — |

**Behavior and side effects.** Rejects edits with `409` while the project is queued/downloading/rendering. Verifies referenced content/audio ownership. If `clear_audio` is true, sets `audio_id=None`; otherwise a provided `audio_id` is applied. Selected clips are validated and attribution summary rebuilt; commits.

**Response.** OpenAPI responses: `200` VideoProjectResponse; `422` HTTPValidationError. `200 VideoProjectResponse`.

**Errors.** `404` project not owned/missing or referenced resource missing; `409` render in progress; `400` invalid clip URL; `422` validation; `401`.

**Frontend mapping.** `VideoProducerStudio` `persistProject()` on project switch/save, audio ready, clip add/remove/reorder/replace when a project is active, and before render; sends `clear_audio` based on whether audio is null.

**Notes.** Note the schema cannot set `content_item_id` or `audio_id` to null without `clear_audio` (for audio). `selected_clips` replaces the full ordered list.

### 9.16.6 API-69 — POST `/api/v1/video-studio/projects/{project_id}/render`

**Auth:** JWT required. **Rate limit:** Rate-limited (bucket `media_render`, 30/min default (RATE_LIMIT_AI_PER_MINUTE)).

**Purpose.** Start background assembly of narration + stock clips into a final MP4.

**Request.** Path `project_id`; no body.

| Parameter | In | Required | Type |
|---|---|---|---|
| `project_id` | path | Yes | `integer` |

**Behavior and side effects.** Rate-limited (bucket `media_render`, uses `RATE_LIMIT_AI_PER_MINUTE`, 30/min default). Preconditions: owned project (`404`); not already active (`409`); FFmpeg available (`422`); attached audio exists, is ready, and its file exists (`400`); at least one selected clip (`400`). Sets status `queued`, progress 5, clears prior error, rebuilds attribution, commits, creates an asyncio background task with a new DB session factory, and returns `202` with the queued project.

**Response.** OpenAPI responses: `202` VideoProjectResponse; `422` HTTPValidationError. `202 VideoProjectResponse` in `queued` state; progress is then read via GET polling.

**Errors.** `404` project not owned/missing; `409` already rendering; `422` FFmpeg missing; `400` missing/unready audio or no clips; `429` own limiter; `401`.

**Frontend mapping.** `VideoProducerStudio` **Generate Final Video**; first persists the project, then starts render and polls until completed or failed.

**Notes.** The background task downloads each Coverr clip safely: initial hosts `coverr.co`, `cdn.coverr.co`, `storage.coverr.co`; redirect hops (up to four) allow those suffixes plus `storage.googleapis.com` and `storage.cloud.google.com`; every hop checks HTTPS/port/credentials and resolves DNS, rejecting private/loopback/link-local/multicast/reserved/unspecified IPs (a DNS failure returns a 502-coded stock error); content-type must be `video/*` or `application/octet-stream`; body/Content-Length is capped at `MAX_STOCK_CLIP_MB` (80 MB). After a successful download the provider sends a non-fatal Coverr download telemetry PATCH to `/videos/{external_id}/stats/downloads` (5 s timeout; errors ignored). Duplicate URLs are downloaded once per render. Each clip is probed with ffprobe and must contain a valid video stream; missing duration falls back to saved clip duration (or 5 s). The timeline plan trims clips proportionally (water-filling) when total footage covers narration, reduces or disables 0.5-second crossfades when segments are too short, or loops clips in order when footage is shorter. FFmpeg scales/crops every segment to the target aspect, sets 30 fps, uses xfade (fade) only when fade duration > 0 else concat, encodes libx264 veryfast CRF 22 + AAC 192k 44.1 kHz, and writes `project_{uuid}.mp4` via a temporary dot-file with a 240-second timeout. Progress callbacks mark downloading 15–<50%, rendering 60%, completed 100%; success records `usage_records` (`video_assembly`, units 1) and removes any older output file. Failures mark the project `failed` at 0% with selections preserved; a background download/validation failure message is stored in `error_message`. Tasks run in the backend process with per-project asyncio locks; a restart interrupts active renders, and there is no external job queue or cancel endpoint.

### 9.16.7 API-70 — GET `/api/v1/video-studio/projects/{project_id}/file`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Stream the final assembled MP4 or download it as an attachment.

**Request.** Path `project_id`; optional query `download` (default false).

| Parameter | In | Required | Type |
|---|---|---|---|
| `project_id` | path | Yes | `integer` |
| `download` | query | No | `boolean` |

**Behavior and side effects.** Checks ownership and that status is `completed` with an output path; checks file exists; returns `FileResponse` as `video/mp4` with a sanitized title-based filename and disposition `inline`/`attachment`.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200` MP4 binary stream.

**Errors.** `404` project not owned/missing or output file missing; `409` project not completed; `401`.

**Frontend mapping.** `VideoProducerStudio` loads the final preview with `fetchAuthorizedBlobUrl(".../file")` and downloads with `downloadAuthorizedFile(".../file?download=true", safeName)`.

**Notes.** Not rate-limited. Output file path is never returned in JSON.

### 9.16.8 API-71 — DELETE `/api/v1/video-studio/projects/{project_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Delete a video project and its output MP4.

**Request.** Path `project_id` (integer).

| Parameter | In | Required | Type |
|---|---|---|---|
| `project_id` | path | Yes | `integer` |

**Behavior and side effects.** Rejects with `409` while a render is active; otherwise deletes the project row, commits, and removes the assembled output file if it exists inside the export directory.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200 {deleted: true, id: project_id}`.

**Errors.** `404` not owned/missing; `409` active render; `401`.

**Frontend mapping.** No delete button in the current Video Producer UI; available to API clients.

**Notes.** Deleting a project does not delete generated narration audio or source stock clips (stock clips were temporary and already removed).

## 9.17 API reference verification notes

- **Count.** 71 operations match the live FastAPI route table and `facts.json` extracted from the current working tree (post-commit `1255401`, with Coverr backend/frontend changes; the earlier 53-route snapshot predated the audio, stock-video, and video-production work). The 16 rate-limited routes match the `dependencies=[Depends(...)]` declarations in source; logout is not limited.
- **Second-pass corrections.** Source re-check found that `POST /content/{id}/regenerate-section` falls back only when the Gemini key is missing (configured failures raise), that clip time clamping occurs in `VideoIntelligenceAgent` rather than the analyze route, that `GET /calendar` entries are filtered only by an upper bound in the UI, and that Axios uses the relative base `/api/v1` with Vite/nginx proxies. This chapter and the affected chapters/diagrams reflect the corrected behavior.
- **Legacy naming.** `generation_source` still documents `groq_llm` as a default/comment, but active general text generation uses Gemini and writes `gemini_llm`, `offline_structural_preview`, or `manual`; demo seeds use `manual`.
- **Unverified live behavior.** Real Gemini, Groq, Hindsight, and FFmpeg calls were not exercised during documentation because credentials, services, or binaries were absent. Request/response shapes are verified from code and the existing mocked tests, not from live external responses.

- **Media-production additions (second pass).** 18 routes added by the media commits are documented: 7 audio narration routes, 3 Coverr stock-video routes, and 8 video-production routes. Background render uses an in-process asyncio task, not a worker queue. Edge TTS and Coverr live calls were not executed during documentation; tests mock them. Earlier docs referring to Pexels/Pixabay stock media are superseded by the current Coverr working tree.

