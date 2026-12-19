# 4. Complete Functionality Documentation

This chapter documents **29 functionalities** in the current application: 15 primary creator features and 14 supporting or account-level features. Features F27–F29 cover the audio narration, stock-footage search, and AI video production features added in commit `5ecfd74`. Each entry uses the same structure so that a reader can compare features and locate the implementation quickly.

**How to read each feature entry**

| Field | Meaning |
|---|---|
| Purpose | What the feature does and why it exists |
| Users and location | Who can use it and where it appears |
| User steps | What the person does in the interface or through the API |
| Behind the scenes | The actual internal sequence in the code |
| Implementation map | Frontend files, API endpoints, tables, services, and external calls |
| Data in / data out | Inputs accepted and results returned |
| Success / failure | Normal result and error behavior |
| Example | A realistic dummy-data walkthrough |

## 4.1 F01 — Creator registration

**Purpose.** Creates a new creator account, stores a bcrypt password hash, assigns the Free subscription plan, and returns a signed JWT so the creator can start onboarding immediately.

**Users and location.** Anonymous visitors on `/auth` who switch the form to **Register** and click **Create Account**.

**User steps.**
1. Open `/auth` and select the **Register** tab.
2. Enter Full Name, Email Address, and Password (at least 8 characters).
3. Click **Create Account**. On success the app navigates to `/onboarding`; on failure it shows an error alert and toast.

**Behind the scenes.**
1. `AuthPage` calls `AuthContext.register()` → `POST /api/v1/auth/register`.
2. Pydantic validates: email 5–255 characters with `@` and a dot in the domain, full name 2–150, password 8–128. Email is trimmed and lowercased.
3. The route is rate-limited (30 requests per minute per client key in the current process).
4. `register_user()` checks for an existing email → `409` if found.
5. `ensure_default_plans()` creates/returns the `free` plan; a `User` row is inserted with `hashed_password = bcrypt(rounds=12)`, `is_demo=False`, `onboarding_completed=False`, `plan_id=free.id`.
6. `create_access_token()` signs an HS256 JWT with `sub`, `email`, `jti`, `iat`, and `exp` (default 1,440 minutes).
7. The frontend stores the token in `localStorage["creatoros_access_token"]`, sets the user in context, and routes to onboarding.

**Implementation map.**
- Frontend: `src/pages/AuthPage.tsx`, `src/contexts/AuthContext.tsx`, `src/services/api.ts`.
- API: `POST /api/v1/auth/register` (`api/routes/auth.py`).
- Tables: `users`, `subscription_plans`. Service: `services/auth_service.py`.
- External: none.

**Data in / data out.** Input: `{email, full_name, password}`. Output (`201`): `{access_token, token_type: "bearer", user: {id, email, full_name, is_active, is_demo, onboarding_completed, plan_slug, created_at}}`. The password hash is never returned.

**Success / failure.** Success: account created, JWT returned, onboarding page opens. Failure: `409` duplicate email; `422` invalid fields; `429` rate limit; `500` unexpected server error.

**Example.** Priya enters `priya@example.com`, `Priya Sharma`, `MyPass1234!`. CreatorOS stores user 12 with the Free plan and returns a token. Because `onboarding_completed` is false, her browser opens the onboarding wizard, not the dashboard.

## 4.2 F02 — Sign-in and session restore

**Purpose.** Lets an existing creator access their workspace and keeps the session across page reloads until the JWT expires, is revoked by logout, or is removed.

**Users and location.** Registered creators on `/auth` (Sign In tab), and any protected page during page load through `AuthContext`.

**User steps.**
1. Enter email and password and click **Sign In**.
2. If onboarding is complete, the app opens `/dashboard`; otherwise it opens `/onboarding`.
3. On a later visit or reload, the app checks the saved token by calling `GET /auth/me`; a valid session restores the page, an invalid session returns to `/auth`.

**Behind the scenes.**
1. `POST /auth/login` normalizes the email and looks up the user.
2. `verify_password()` uses `bcrypt.checkpw`; unknown email and wrong password return the same generic `401 "Invalid email or password."`.
3. An inactive account returns `403`. A valid account receives a new JWT with a new `jti`.
4. `AuthContext` stores the token and user. `ProtectedRoute` shows a restore spinner while `loading` is true, then redirects unauthenticated users to `/auth`.
5. On reload, `refreshUser()` sends the stored JWT to `GET /auth/me`. On any error it removes the token and clears the user.
6. The Axios interceptor adds `Authorization: Bearer <token>` to every later request.

**Implementation map.**
- Frontend: `AuthContext.tsx`, `ProtectedRoute.tsx`, `App.tsx`, `services/api.ts`.
- API: `POST /auth/login`, `GET /auth/me`; dependency `core/security.py:get_current_user`.
- Tables: `users`, `revoked_tokens`. External: none.

**Data in / data out.** Input: `{email, password}`. Output: `TokenResponse` (same shape as F01) or `401`. `/auth/me` returns the same `user` object.

**Success / failure.** Success: token issued and workspace opened. Failure: `401` invalid credentials or invalid/expired/revoked token; `403` inactive account (login only; `get_current_user` treats inactive as `401`); `422` validation; `429` rate limit.

**Example.** Kiran signs in with a saved demo-style account. The API returns a token; two days later, if the token has expired, `/auth/me` returns `401`, the browser deletes it, and the sign-in page appears. CreatorOS has no refresh-token flow, so the user signs in again.

## 4.3 F03 — Demo account login and seeded workspace

**Purpose.** Provides a ready-made creator workspace so an evaluator can see populated ideas, content, feedback, schedules, labelled sample analytics, a timestamped video transcript, clips, and an agent run without manual setup.

**Users and location.** Anonymous visitors on `/auth` who click **Launch Live Hackathon Demo Account**. The login button and demo email are public by design.

**User steps.**
1. Click **Launch Live Hackathon Demo Account**.
2. Wait while the workspace loads.
3. The app opens `/dashboard` as the demo creator. The README also lists manual credentials: `demo@creatoros.ai` / `DemoCreator123!`.

**Behind the scenes.**
1. `AuthPage` calls `POST /demo/login` (rate-limited).
2. `demo_login_token()` calls `seed_or_reset_demo_user(reset_existing=False)`.
3. If the demo user already exists, it is returned **without resetting** its data.
4. If it does not exist, CreatorOS creates the user (bcrypt-hashed password, `is_demo=True`, onboarding complete, Free plan) and inserts:
   - `CreatorProfile` (`TechWithKiran`, AI Tools & Student Productivity, ages 18–24);
   - `CreatorPreference` (Telugu-English, energetic/practical tone, 4x/week, avoids crypto speculation and heavy jargon);
   - three `SocialAccount` rows (Instagram, YouTube, LinkedIn; `planned_only`);
   - two `ContentIdea` rows and two `ContentItem` rows with initial `ContentVersion` rows;
   - one `ContentFeedback` row and two `ContentSchedule` rows (future, internal status);
   - four `AnalyticsRecord` rows with `is_sample_demo=True`;
   - one `UploadedVideo` with a four-segment `VideoTranscript` (no media file) and one grounded `VideoClip`;
   - one completed `AgentRun` and one `AgentMessage`.
5. It calls Hindsight `retain_memory` with the initial demo profile fact. If Hindsight is offline, this is logged as unsynced and login still succeeds.
6. A JWT is returned with `is_demo: true`; the frontend stores it and opens the dashboard.

**Implementation map.**
- Frontend: `AuthPage.tsx`.
- API: `POST /demo/login`, `GET /demo/info` (public metadata, returns `demo_email` and description only).
- Service: `services/demo_service.py`. Tables: all demo-seeded tables listed above.
- External: Hindsight retain (best effort).

**Data in / data out.** Input for login: none. Output: `TokenResponse`. `GET /demo/info` returns `{demo_email, description}` and no password.

**Success / failure.** Success: demo token and populated dashboard; repeated logins reuse existing state. Failure: `429` if rate limit is reached; database failure returns `500`; Hindsight failure does not block login.

**Example.** A judge clicks the demo button. The dashboard shows the seeded Telugu-English creator, two ideas, two content items, upcoming internal schedule, one transcript session with a clip, and analytics marked as sample demo data.

## 4.4 F04 — Logout and token revocation

**Purpose.** Ends the browser session and makes the presented JWT unusable before its natural expiry by recording its unique ID in a revocation table.

**Users and location.** Any signed-in creator using the **Sign Out** button at the bottom of the sidebar.

**User steps.**
1. Click **Sign Out**.
2. The app returns to `/auth`.
3. Any later request that reuses the old token is rejected with `401`.

**Behind the scenes.**
1. `AuthContext.logout()` calls `POST /auth/logout` if a token exists.
2. `get_current_user` validates the token first. The route decodes it again to read `jti` and `exp`.
3. If the `jti` is not already in `revoked_tokens`, the route inserts `{jti, expires_at}` and deletes expired rows from the table.
4. The route always returns `{message: "Logged out successfully."}`. A database exception is rolled back and swallowed, so the response can still be `200` even if revocation failed.
5. In `finally`, the frontend removes the token from `localStorage` and clears the user, even if the network call failed.

**Implementation map.**
- Frontend: `AuthContext.tsx`, `AppShell.tsx`.
- API: `POST /auth/logout`; `get_current_user` revocation check in `core/security.py`.
- Table: `revoked_tokens` (migration `9c1f2a7b3d4e`). No external service.

**Data in / data out.** Input: Bearer token only. Output: `{message}`. No token body is needed.

**Success / failure.** Normal success: local session cleared and `jti` recorded. If the same token is reused: `401 "Authentication token has been revoked"`. Tokens created before the `jti` feature (no `jti` claim) cannot be revoked by this mechanism. Logout is not rate-limited.

**Example.** A creator signs out. An attacker who copied the old token tries `GET /auth/me`; the backend finds the `jti` in `revoked_tokens` and returns `401`. When the creator signs in again, the new token has a different `jti` and works normally.

## 4.5 F05 — Creator onboarding and profile editing

**Purpose.** Collects the creator identity and preferences that calibrate every agent and the persistent memory bank. The same page is later used as **Creator Profile** to edit those settings.

**Users and location.** Every signed-in creator at `/onboarding`, reached automatically after registration or from the sidebar (**Creator Profile**) and dashboard (**Onboarding** / **Edit Profile**).

**User steps.**
1. Step 1 — **Identity & Niche:** creator/channel name, experience level, primary niche, sub-niches, target audience, age range, bio.
2. Step 2 — **Voice & Formats:** preferred language, secondary languages, tone, preferred video length, content formats.
3. Step 3 — **Platforms & Goals:** main platforms, posting frequency, growth goals.
4. Step 4 — **Guardrails & Handles:** topics to avoid, inspiration accounts, a handle for each selected platform.
5. Click **Save & Activate Creator Memory**. On success the app refreshes the user and returns to the dashboard.

**Behind the scenes.**
1. On load, the page calls `GET /onboarding`. A `200` prefills the form; the `404` for a first-time creator is ignored and defaults are shown.
2. Client validation requires creator name, niche, target audience, and at least one platform.
3. `PUT /onboarding` sends the full payload (`OnboardingUpsertRequest`, 18 fields including `social_handles`).
4. The route builds a readable profile fact and calls `hindsight_service.retain_memory()` (sanitized) under the user's bank. This happens **before** the relational upsert.
5. `upsert_onboarding()` creates or updates one `CreatorProfile` and one `CreatorPreference` for the user, sets `users.onboarding_completed=True`, and syncs `social_accounts` by platform: existing matching platforms are updated; new selected platforms are inserted with `connection_status="planned_only"`; the first selected platform is marked primary.
6. The response includes all saved fields, social accounts, and `memory_sync_status` (synced note or "Saved in DB (Hindsight ...)").

**Implementation map.**
- Frontend: `src/pages/OnboardingPage.tsx`.
- API: `GET /onboarding`, `PUT /onboarding`.
- Tables: `creator_profiles`, `creator_preferences`, `social_accounts`, `users`; audit: `memory_events`.
- Services: `services/onboarding_service.py`, `memory/hindsight_service.py`. External: Hindsight retain.

**Data in / data out.** Input fields: `creator_name`, `niche`, `sub_niches`, `target_audience`, `audience_age_range`, `preferred_language`, `secondary_languages`, `content_tone`, `preferred_formats`, `main_platforms`, `posting_frequency`, `growth_goals`, `experience_level`, `topics_to_avoid`, `inspiration_accounts`, `preferred_video_length`, `bio_summary`, `social_handles[{platform, handle}]`. Output: `OnboardingResponse` with `onboarding_completed`, all fields, `social_accounts[{id, platform, handle, connection_status, is_primary}]`, `memory_sync_status`, `updated_at`.

**Success / failure.** Success: rows saved, flag set, memory retained or honestly marked unsynced. Failure: `401` not signed in; `404` on GET before onboarding; `422` missing required fields (for example no `main_platforms`); `500` on database error. Removing a platform from `main_platforms` does not delete its old `social_accounts` row in current code; it remains stored and can still appear in the returned list.

**Example.** Priya selects Instagram, YouTube, and LinkedIn, enters `@priya.codes` for Instagram, sets preferred language `Telugu-English`, tone `Friendly and practical`, and avoids `Crypto speculation`. The backend saves three preferences/profile rows and three social accounts, marks onboarding complete, and writes the profile fact to `creatoros_user_12` in Hindsight (or logs it as unsynced if Hindsight is offline).

## 4.6 F06 — Dashboard overview

**Purpose.** Gives the creator one landing page that summarizes profile status, ideas, upcoming plan, recent agent activity, recent content, memory health, usage, and integration readiness.

**Users and location.** Every signed-in creator at `/dashboard` (the default landing page).

**User steps.** Open the app and review the status cards and four lists. Use the quick links to open AI Studio, Memory Proof, Video Studio, Onboarding, the Agent Control Center, Calendar, Library, or Analytics. A demo user also sees **Reset Demo**.

**Behind the scenes.**
1. `DashboardPage` calls `GET /dashboard`.
2. The route first checks Hindsight health, then calls `get_dashboard_overview()`.
3. The service queries only `user.id`: profile and preferences; latest 6 ideas; up to 6 future schedules (or latest 5 schedules if none are in the future); latest 6 agent runs; latest 6 content items; count of `MemoryEvent` rows and synced rows; latest memory event; count of `AgentRun` rows; sum of `UsageRecord.units` for `llm_tokens` and `groq_tokens`; count of uploaded videos.
4. It builds labels such as `Hindsight Connected`, `Hindsight Server Offline (Local DB Active)`, or `Hindsight Unconfigured`, and integration flags for Gemini, Groq Whisper, Hindsight, and FFmpeg.

**Implementation map.**
- Frontend: `src/pages/DashboardPage.tsx`.
- API: `GET /dashboard`; service `services/dashboard_service.py`.
- Tables read: `creator_profiles`, `creator_preferences`, `users`, `content_ideas`, `content_schedules`, `agent_runs`, `content_items`, `memory_events`, `usage_records`, `uploaded_videos`, `subscription_plans`. External: Hindsight health check.

**Data in / data out.** Input: none. Output `DashboardOverviewResponse`: `user_full_name`, `is_demo`, `profile_summary` (or null), `recommended_ideas`, `upcoming_schedule`, `recent_agent_activity`, `recent_content`, `memory_status`, `usage_summary`, `integrations`.

**Success / failure.** Success: cards and lists render. Missing profile shows an onboarding prompt, and empty lists show guidance instead of errors. Failure: `401` redirects through session handling; request/network error shows an inline error panel. Loading shows six skeleton panels.

**Example.** Priya logs in and sees `Active in AI Tools & Student Productivity (Telugu-English) across Instagram, YouTube, LinkedIn`, `0 / 150` AI runs, `1` uploaded video, and `Gemini Inference Engine: Connected` when a key is configured.

> **Label caution:** The dashboard field names say `monthly_ai_runs_used` and `monthly_ai_runs_limit`, but the query counts **all** `AgentRun` rows for the user, not rows from the current month. Limits are displayed, not enforced.

## 4.7 F07 — Memory inspection and audit trail

**Purpose.** Makes persistent memory visible: the creator can see the memory bank ID, connection state, valid memories stored in Hindsight, and a local audit trail of memory operations.

**Users and location.** Signed-in creators at `/memory` (Hindsight Memory page). The page loads automatically and has **Refresh Status** and **Clear Bank** controls.

**User steps.** Open **Hindsight Memory**; read the connection banner; review **Live Hindsight Bank Records** (each tagged as Stored Fact or AI Inference/Observation) and **Memory Operations Audit Trail**; use Refresh Status to reload.

**Behind the scenes.**
1. `GET /memory/inspect?limit=50` (limit allowed 1–200) resolves the bank ID `{prefix}_user_{id}`.
2. If Hindsight is configured, the service calls `ensure_bank()` and then `list_memories(bank_id, limit, state="valid")`. Returned items become `hindsight_memories`; `type == "observation"` is classified as `ai_inference`, other types as `stored_fact`.
3. If listing fails, `hindsight_connected` stays false and `error_message` explains the failure; the request itself still returns `200` with local audit data.
4. The service always loads the latest `MemoryEvent` rows for the user as `audit_events` (operation, status, sync flag, kind, summary, context, timestamp).

**Implementation map.**
- Frontend: `src/pages/MemoryPage.tsx`; calls `GET /memory/inspect`.
- API/service: `api/routes/memory.py`, `memory/hindsight_service.py:list_bank_memories`.
- Tables: `memory_events`; external: Hindsight list and bank setup.

**Data in / data out.** Input: optional `limit`. Output: `{bank_id, hindsight_configured, hindsight_connected, error_message, hindsight_memories[], audit_events[]}`.

**Success / failure.** Connected: memories and audit rows appear. Hindsight offline: amber banner, local audit rows still appear, live list is empty. Failure: `401`; `422` for invalid limit; Hindsight errors are reported inside a `200` response.

**Example.** A creator opens the page and sees bank `creatoros_user_12`, one stored fact about Telugu-English student content, and audit rows for `retain` (synced), `recall` (synced), and `curate` (synced).

## 4.8 F08 — Before/After cross-session memory proof

**Purpose.** Demonstrates the core product claim in one action: a stateless Session 1 produces a generic answer, feedback is stored, and Session 2 recalls the feedback to produce an adapted answer.

**Users and location.** Signed-in creators in the first panel of `/memory` (**Before vs. After: Cross-Session Memory Adaptation**).

**User steps.**
1. Keep or edit the Session 1/Session 2 request (default: an Instagram Reel idea about using AI tools effectively).
2. Keep or edit the feedback (default: prefers Telugu-English, no heavy technical introductions, practical college-student examples).
3. Optionally tick **Offline preview fallback** (checked by default on this page).
4. Click **Run Live Before & After Proof** and compare Session 1 and Session 2.

**Behind the scenes.**
1. `POST /memory/before-after-demo` is rate-limited. If Gemini is not configured and fallback is off, it returns `503`.
2. **Session 1:** Gemini generates a generic Reel concept with a system prompt that explicitly says it has **no creator memory**. If generation fails and fallback is on, the fixed offline baseline is used.
3. **Store feedback:** a `ContentFeedback` row is inserted (`rating=2`, `verdict=rejected`, lesson `Creator directive: ...`). If the feedback text contains `telugu`, the creator's `preferred_language` is set to `Telugu-English`. The feedback is sent to Hindsight `retain_memory`; `retained_in_memory` becomes true only if Hindsight actually synced.
4. **Recall:** the service recalls memories for the prompt. The feedback text is forced into the memory list if recall did not return it.
5. **Session 2:** Gemini receives the recalled memories and must apply them. If Gemini is unavailable and fallback is on, a fixed Telugu-English student example is returned.
6. The response includes both outputs, the stored feedback, sync flags, recalled memories, the memory-used summary, an explanation, and a Hindsight status note.

**Implementation map.**
- Frontend: `MemoryPage.tsx`; API: `POST /memory/before-after-demo`.
- Tables: `content_feedback`, `creator_preferences`, `memory_events`; services: `gemini_service`, `hindsight_service`.
- External: Gemini and Hindsight (both optional only when fallback is allowed).

**Data in / data out.** Input: `{topic_prompt, feedback_text, allow_preview_fallback}`. Output: `{session_1_baseline, feedback_stored, hindsight_retain_synced, hindsight_recall_synced, recalled_memories[], memory_used_summary, session_2_adapted, what_changed_and_why, hindsight_status_note}`.

**Success / failure.** Success: two cards and the explanation render, and audit rows refresh. Failure with fallback off: `503` missing Gemini key, or `401/404/429/502/504` mapped Gemini errors; `429` own rate limit; `422` validation. This endpoint writes real feedback and may overwrite the stored preferred language, even though it is presented as a demonstration.

**Example.** Session 1 returns `Top 5 AI Productivity Frameworks` in formal English. The demo stores the Telugu-English feedback, Session 2 returns a Telugu-English hook about a 50-page PDF and a campus example, and Hindsight notes show whether retain and recall actually synced.

## 4.9 F09 — Manual memory tools: retain, recall, reflect, curate, clear

**Purpose.** Gives the creator direct control over the memory lifecycle beyond automatic agent calls: add a preference, query memories, ask for a synthesis, invalidate an incorrect memory, or clear the bank.

**Users and location.** Signed-in creators in the three tool cards and **Clear Bank** / **Invalidate** controls on `/memory`. All five operations are also direct API endpoints.

**User steps.**
- **Retain:** type a preference in **Retain New Preference** and click **Retain to Hindsight**.
- **Recall:** type a question in **Recall Memories** and click **Query Recall**; results are tagged `[Hindsight]` or `[Local DB Fallback]`.
- **Reflect:** edit the synthesis question and click **Run Hindsight Reflect**.
- **Invalidate:** click **Invalidate** on a live memory record.
- **Clear:** click **Clear Bank** in the connection banner. There is no confirmation dialog in the current UI.

**Behind the scenes.**
1. **Retain** (`POST /memory/retain`): sanitizes content and tags it with `user:{id}`, then calls Hindsight retain after creating the bank; logs a `MemoryEvent` with `hindsight_synced` true or false. If Hindsight is unavailable, the audit event is still saved and the response is `200` with `status="unavailable"`.
2. **Recall** (`POST /memory/recall`): builds local fallback facts from the profile, avoided topics, and last four feedback entries; calls Hindsight `recall(bank_id, query, budget, tags)` when configured; returns up to the service limit (8 by default) and logs `recall`. On failure it returns fallback facts and `hindsight_connected=false`.
3. **Reflect** (`POST /memory/reflect`): calls Hindsight `reflect(..., include_facts=True)`, returning `synthesis_text` and extracted `based_on_facts`; logs `reflect` only when configured (the unconfigured early return writes no audit event).
4. **Curate** (`PATCH /memory/{memory_id}`): sends `state="invalidated"` or `"valid"` and optional sanitized `new_text` through `client.memory.update_memory()`. Failure returns `{success:false, message}` with HTTP `200`.
5. **Clear** (`DELETE /memory/bank`): calls `clear_bank_memories(bank_id)` when configured and logs a `delete` event. It does **not** delete local `CreatorPreference`, `CreatorProfile`, or `ContentFeedback` rows, so local-fallback memories can still be recalled after a clear.

**Implementation map.**
- Frontend: `MemoryPage.tsx`; API: `/memory/retain`, `/memory/recall`, `/memory/reflect`, `PATCH /memory/{memory_id}`, `DELETE /memory/bank`.
- Service: `memory/hindsight_service.py`. Tables: `memory_events`; fallback reads `creator_profiles`, `creator_preferences`, `content_feedback`.
- External: Hindsight. No AI model is called for reflect from CreatorOS itself; Hindsight performs the synthesis.

**Data in / data out.** Retain input: `{content, context, tags, memory_kind}`; output includes `bank_id`, `hindsight_synced`, `status`, `items_count`, `operation_id`, `error_message`, `event_id`. Recall input: `{query, budget, tags}`; output includes `hindsight_connected`, `memory_used_summary`, `hindsight_memories[]`, `relational_fallback_facts[]`. Reflect input: `{query, budget, context}`; output includes `hindsight_synced`, `synthesis_text`, `based_on_facts[]`, `error_message`. Curate input: `{new_text?, invalidate, reason}`. Clear has no body.

**Success / failure.** Connected operations succeed and create audit rows; Hindsight errors return honest unavailable flags rather than throwing for most memory calls. Validation: `401` auth; `422` for empty/too-long text; `404` is not produced for an unknown memory ID because Hindsight errors are returned in the body. Rate limiting is **not** applied to these memory endpoints.

**Example.** A creator retains "Keep hooks under 4 seconds with one concrete student example." Hindsight recall for "hook style" can return it; reflect can synthesize recurring preferences; invalidating a bad memory removes it from the valid list; clearing the bank removes remote memories but leaves the local feedback fallback available.

## 4.10 F10 — Memory-aware idea discovery and decisions

**Purpose.** Suggests topic opportunities tailored to the creator's niche, audience, language, and past choices, and records accept/reject decisions in memory so future runs avoid repetition.

**Users and location.** Signed-in creators in the **Idea Pipeline** section of `/studio`. The Studio **Discover Memory-Aware Ideas** button triggers generation; the dashboard shows the latest ideas.

**User steps.**
1. Enter a topic focus (or leave it blank to use a default), choose platforms, optionally enable offline preview fallback.
2. Click **Discover Memory-Aware Ideas**; new idea cards appear with title, platform, status, and relevance explanation.
3. Click **Accept & Use** (loads the idea title into the Studio topic field) or **Reject** (sends a fixed rejection reason and stores it in memory).

**Behind the scenes.**
1. `POST /content/ideas/generate` (rate-limited) runs orchestrator workflow `idea_discovery`: recall → reflect → CreatorIntelligenceAgent → ResearchTrendAgent → ContentStrategyAgent.
2. After success, the route reads `ResearchTrendAgent.topic_opportunities` from `run.final_output_json`.
3. Each opportunity becomes a `ContentIdea` with status `suggested`, the run's memory summary, and `source_label` from the opportunity's `source_type` (normally `ai_generated_suggestions`). The response contains the created ideas and the full `agent_run`.
4. `PATCH /content/ideas/{idea_id}` changes status to `suggested`, `accepted`, `rejected`, or `converted`. Ownership is checked. For `accepted` and `rejected`, it calls Hindsight retain with the decision and optional `rejection_reason`; a rejected idea uses `memory_kind="feedback_lesson"`, an accepted idea uses `stored_fact`.
5. `GET /content/ideas` lists the latest 40 ideas for the user.

**Implementation map.**
- Frontend: `StudioPage.tsx`, `DashboardPage.tsx`.
- API: `POST /content/ideas/generate`, `GET /content/ideas`, `PATCH /content/ideas/{idea_id}`.
- Tables: `content_ideas`, `agent_runs`, `agent_messages`, `memory_events`; orchestrator, Gemini, Hindsight.

**Data in / data out.** Generate input: `{topic_focus, platforms, allow_preview_fallback}`. Output: `{ideas[], agent_run}`. Decision input: `{status, rejection_reason?}`. Idea output fields: `id`, `title`, `angle`, `platform`, `suggested_format`, `relevance_explanation`, `source_label`, `memory_used_summary`, `status`, `is_demo`, `created_at`.

**Success / failure.** Success: ideas saved and returned; accept/reject updates status and attempts memory retention. Failure: `503` if Gemini is missing and fallback is off; upstream `401/404/429/502/504`; `404` for another user's idea; `429` rate limit. The Studio UI never sends `idea_id` during content generation, so **Accept & Use** leaves the idea in `accepted` rather than `converted`; `converted` is reachable only by an API caller that passes `idea_id` to `/content/generate`.

**Example.** Priya asks for exam-prep ideas for Instagram. The Research agent returns "3 AI Prompts for Lab Viva Prep". She rejects another idea about crypto; CreatorOS stores that rejection, and the next idea run receives the rejected title in its anti-repetition context.

## 4.11 F11 — AI content generation and cross-platform adaptation

**Purpose.** Turns a topic into a ready-to-edit draft script and, when multiple platforms are selected, a separate platform-native package for each platform. Every saved item carries its memory explanation and agent trace.

**Users and location.** Signed-in creators in `/studio` using the topic form and **Generate Tailored Content Package**.

**User steps.**
1. Enter a topic or core idea.
2. Choose a primary format (Reel Script, YouTube Outline, LinkedIn Post, X Thread, Caption Pack).
3. Select one or more platforms (Instagram, YouTube, LinkedIn, X, Facebook). At least one remains selected.
4. Optionally enter a language override and/or tone override; leave blank to use memory/profile values.
5. Optionally tick **Offline preview fallback**.
6. Click **Generate Tailored Content Package**, then switch between result tabs and review the memory badge, agent trace, and editor.

**Behind the scenes.**
1. `POST /content/generate` (rate-limited) chooses `cross_platform_campaign` when `include_platform_adaptation` is true **and** more than one platform is selected; otherwise it chooses `script_generation`.
2. The orchestrator recalls memory, runs the selected agents, and records the run. If the run fails, the route raises an HTTP error with the run's upstream status code.
3. The route marks `generation_source` as `offline_structural_preview` if any agent message used the preview model; otherwise `gemini_llm`.
4. From `ScriptWriterAgent` output it creates one script `ContentItem` for the first selected platform (or Instagram if none) plus version 1 (`created_by_agent="ScriptWriterAgent"`). It maps title, `opening_hook` → hook, `main_script` → body, `call_to_action` → CTA, language, tone, format, and the run's selected agents.
5. From each `PlatformAdaptationAgent.packages` entry it creates another `ContentItem` (for example YouTube, LinkedIn, X) plus version 1 (`PlatformAdaptationAgent`), using the package's hook, `caption_or_post`, CTA, hashtags, format, and platform.
6. If `idea_id` was supplied and belongs to the user, that idea's status becomes `converted`.
7. The response returns `{items, brand_voice, agent_run}`.

**Implementation map.**
- Frontend: `src/pages/StudioPage.tsx`; components `MemoryUsedBadge.tsx`, `AgentPipelineGraph.tsx`.
- API: `POST /content/generate` (`api/routes/content.py`).
- Orchestrator: `workflows/orchestrator.py`; agents `CreatorIntelligenceAgent`, `ScriptWriterAgent`, optional `PlatformAdaptationAgent`, `BrandVoiceAgent`.
- Tables: `content_items`, `content_versions`, `agent_runs`, `agent_messages`, `usage_records`, `memory_events`, optional `content_ideas`; external: Gemini, Hindsight.

**Data in / data out.** Input: `{topic, platforms[], content_format, language?, tone?, include_platform_adaptation, idea_id?, allow_preview_fallback}`. Output items contain the full content fields plus `duplicate_warning` and `reuse_suggestion` (both `null` in this generate response), along with `brand_voice` and `agent_run`.

**Success / failure.** Success: draft items and versions saved, Studio shows tabs and the execution graph. Failure: `503` missing Gemini key (fallback off), `404` bad model, `401` bad Gemini key, `429` quota/own rate limit, `504` timeout, `502` malformed output, `422` invalid request. A run with BrandVoice `approved=false` finishes as `needs_review`, but this content endpoint still returns `200` with the generated items and a `needs_review` run.

> **Behavior to know:** With multi-platform adaptation, CreatorOS saves the core script for the first platform **and** a platform package for each adapted platform, so the first platform can appear twice. With one platform or adaptation disabled, only the script item is saved. Section regeneration and manual edits are separate features below.

**Example.** Priya enters "AI tools for lab viva prep", selects Instagram, LinkedIn, and X, and leaves language/tone blank. Gemini recalls Telugu-English and practical examples. The response contains a script item for Instagram plus Instagram, LinkedIn, and X package items (with the script counted separately); the Studio tabs show each platform and the trace lists CreatorIntelligence → ScriptWriter → PlatformAdaptation → BrandVoice.

## 4.12 F12 — Content editing, approval, section regeneration, and version history

**Purpose.** Lets the creator refine generated drafts without losing prior versions, regenerate a single weak section, and move content through draft/approved/archived states.

**Users and location.** `/studio` editor (title, hook, body, CTA, hashtags; Save Draft Version; Approve Content; four **Regenerate** links) and `/library` detail panel and action buttons.

**User steps.**
1. In Studio, edit any field and click **Save Draft Version** or **Approve Content**.
2. Click **Regenerate Hook / Body / CTA / Hashtags** on the editor to replace only that section using recalled memory.
3. In Library, click an item title or **Versions & Detail** to inspect the body, memory badge, and editing history; use **Approve**, **Archive**, or **Delete**.

**Behind the scenes — manual save.** `PATCH /content/{item_id}` checks ownership, applies any provided fields (`title`, `hook`, `body`, `cta`, `hashtags`, `status` in `draft|approved|archived`), then always computes the highest existing version number and inserts a new `ContentVersion` (number + 1, `created_by_agent="user"`, the provided `change_summary`). A status-only change therefore also creates a version snapshot.

**Behind the scenes — regenerate section.**
1. `POST /content/{item_id}/regenerate-section` (rate-limited) accepts `section` in `hook|body|cta|hashtags`, an `instruction`, and `allow_preview_fallback`.
2. It recalls memory with a low budget, builds a prompt for only that section, and calls Gemini directly with the `_SectionRegenOut` schema (`revised_text`, `rationale`).
3. If Gemini is not configured and fallback is off → `503`. If Gemini is not configured and fallback is on, it writes a clearly synthetic placeholder such as `[Telugu-English Revised HOOK] ... tailored per: ...`. If Gemini is configured but the call fails, the route raises the mapped Gemini error even when the fallback flag is on; it does not fall back for this direct call.
4. It replaces the chosen field (hashtags are split on commas/whitespace), then inserts a new `ContentVersion` with `created_by_agent="ScriptWriterAgent"` and the change summary.
5. This direct call does **not** create an `AgentRun`/`AgentMessage` or record Gemini token usage; it does create a version and a memory recall audit event.

**Behind the scenes — detail.** `GET /content/{item_id}` loads the item, versions sorted newest first, and feedback entries. `LibraryPage` displays the body and version list (not the hook/CTA fields separately).

**Manual creation API.** `POST /content` exists for API callers who want to create a draft by hand without AI (required `title` and `body`; creates version 1 with `generation_source="manual"`). The current frontend does not call it; Studio creation goes through `/content/generate`.

**Implementation map.**
- Frontend: `StudioPage.tsx`, `LibraryPage.tsx`.
- API: `PATCH /content/{item_id}`, `POST /content/{item_id}/regenerate-section`, `GET /content/{item_id}`.
- Tables: `content_items`, `content_versions`, `content_feedback`; external: Gemini, Hindsight (recall).

**Data in / data out.** Update input: `{title?, hook?, body?, cta?, hashtags?, status?, change_summary}`. Regenerate input: `{section, instruction, allow_preview_fallback}`. Output: `ContentItemResponse`; detail adds `versions[]` and `feedback_entries[]`.

**Success / failure.** Success: item updated, version saved, toast shown. Failure: `404` not found or owned by another user; `422` invalid section/status/too-short title; `503/4xx/5xx` Gemini errors during regeneration. `published_verified` cannot be set through `PATCH /content/{id}` because it is not in the update schema.

**Example.** Priya regenerates the hook three times, then saves the best one; versions v2, v3, and v4 appear in Library with `ScriptWriterAgent` and the change note. She clicks **Approve**, producing v5 with `created_by_agent="user"` and status `approved`.

## 4.13 F13 — Feedback learning loop

**Purpose.** Captures the creator's judgement on a content item and stores a durable lesson so future generations adapt. This is the main learning mechanism inside the Studio.

**Users and location.** Signed-in creators in the **Teach Your Creator Agent** panel on the right side of `/studio`, below the generated item tabs.

**User steps.**
1. Choose a rating from 1 to 5, a verdict (`accepted`, `edited`, `rejected`), optional "what worked well", optional "what should change", and a memory directive.
2. Click **Save Feedback & Retain in Hindsight**.
3. A toast confirms either retention in Hindsight or saving to local learning history with the Hindsight status.

**Behind the scenes.**
1. `POST /content/{item_id}/feedback` checks ownership and validates the rating (1–5), verdict enum, and text lengths (up to 1,000 each).
2. It builds `learned_lesson` from directive, improvement, and "keep doing" notes, prefixed with the platform and content type. If all notes are empty, it uses `Creator rated 'title' X/5 (verdict).`
3. A `ContentFeedback` row is inserted and committed.
4. `hindsight_service.retain_memory()` stores the lesson with context `content_feedback_{verdict}`, tags `feedback`, verdict, and platform, and `memory_kind="feedback_lesson"`. Credentials are scrubbed.
5. `retained_in_memory` is set to `retain_res.hindsight_synced`; `memory_status_note` records the bank ID on sync or the error message on failure.
6. Later generations recall this lesson from Hindsight, or from the local fallback (last four feedback rows) when Hindsight is offline.

**Implementation map.**
- Frontend: `StudioPage.tsx`; `AnalyticsPage.tsx` displays feedback in learning history.
- API: `POST /content/{item_id}/feedback`; `GET /content/learning/history` returns the latest 50 entries for API callers (not currently called by a page).
- Tables: `content_feedback`, `memory_events`; external: Hindsight retain. No LLM call occurs here.

**Data in / data out.** Input: `{rating, verdict, what_worked, what_to_improve, directive_text}`. Output (`ContentFeedbackResponse`): `id`, `content_item_id`, `rating`, `verdict`, all text fields, `learned_lesson`, `retained_in_memory`, `memory_status_note`, `created_at`.

**Success / failure.** Success: feedback saved; when Hindsight is connected it is synced, otherwise it is still saved locally and the response says so. Failure: `404` item not found/not owned; `422` rating outside 1–5 or invalid verdict; `401`; `500` DB failure. This endpoint is not rate-limited.

**Example.** Priya rates a LinkedIn post 4/5 (`edited`) and writes: "Lead with a student example; skip the long intro." The lesson is stored in Hindsight as `For LinkedIn (linkedin_post): Lead with a student example; skip the long intro.` In the next Studio generation, the ScriptWriter prompt includes that recalled lesson.

## 4.14 F14 — Content Library: search, detail, duplicate warnings, reuse tips, lifecycle

**Purpose.** Central place to find, inspect, version-check, and manage every saved content item across platforms.

**Users and location.** Signed-in creators at `/library` (sidebar **Content Library**).

**User steps.**
1. Type in the search box and/or choose platform and status filters; the list reloads automatically.
2. Click a title or **Versions & Detail** to view the body, memory badge, and version history in the right panel.
3. Use **Approve**, **Schedule**, **Archive**, or **Delete** on a card.

**Behind the scenes.**
1. `GET /content?q=&platform=&status=` (owned by user) filters `platform` with case-insensitive partial match, `status` exactly, and `q` against title/body/topic; orders by `updated_at` descending; returns up to 100 items.
2. For each returned item, `_serialize_item` compares its lowercase title with the other **returned** titles using `difflib.SequenceMatcher`; a ratio ≥ 0.78 produces `duplicate_warning`. Because comparison uses only the filtered page, a duplicate outside the current result set is not flagged.
3. `reuse_suggestion` is generated for `youtube` or `instagram` items in `draft` or `approved` status. It is a simple text tip, not an AI conversion.
4. `GET /content/{id}` returns detail with versions and feedback. Detailed duplicate warnings are not computed by this endpoint.
5. `PATCH /content/{id}` updates status and creates a version (see F12). `DELETE /content/{id}` deletes the row; its `ContentVersion` and `ContentFeedback` rows cascade-delete; schedules and analytics that pointed to it have `content_item_id` set to `NULL`.

**Implementation map.**
- Frontend: `LibraryPage.tsx`, `MemoryUsedBadge.tsx`.
- API: `GET /content`, `GET /content/{id}`, `POST /content` (manual create, not called by the UI), `PATCH /content/{id}`, `DELETE /content/{id}`.
- Tables: `content_items`, `content_versions`, `content_feedback`, `content_schedules`, `analytics_records`.

**Data in / data out.** Query params: `q?`, `platform?`, `status?`. Output list: `ContentItemResponse[]`; detail adds `versions[]` and `feedback_entries[]`; delete returns `{deleted: true, id}`.

**Success / failure.** Success: filtered list, detail, and state changes render with toasts. Failure: `404` for items not owned by the caller; `422` invalid status; `401`; network errors show a toast. There is no confirmation dialog before **Delete** in current code, and the frontend has no debounce on search.

**Example.** Priya has "How Students Can Use AI Notes" and "How Students Can Use AI Notes Quickly". The list marks the second with a similarity warning. She opens the first, sees v1 manual draft and v2 approved snapshot, then clicks **Schedule** to add it to tomorrow's internal calendar.

## 4.15 F15 — Scheduling content from the Library

**Purpose.** Connects a finished library item to the internal calendar with one click.

**Users and location.** Signed-in creators on any Library card with the **Schedule** button.

**User steps.** Click **Schedule**; the app creates an internal schedule for the next day and navigates to `/calendar`.

**Behind the scenes.**
1. `LibraryPage.handleSendToCalendar()` builds `scheduled_for = now + 24 hours` in ISO format.
2. It calls `POST /calendar` with `content_item_id`, title, platform, `scheduled_for`, `lifecycle_status="scheduled_internal"`, and note `Scheduled from Content Library`.
3. The calendar route rejects `submitted_external`/`published_verified` (not used here), verifies that the referenced content item belongs to the current user, inserts a `ContentSchedule` with `is_demo=False`, and returns `201`.
4. The browser navigates to the calendar, which loads and shows the entry if it is within the selected horizon.

**Implementation map.**
- Frontend: `LibraryPage.tsx`, `CalendarPage.tsx`.
- API: `POST /calendar`; table `content_schedules`.
- No external service is called; this does **not** publish to any social platform.

**Data in / data out.** Input: `{content_item_id, title, platform, scheduled_for, lifecycle_status, notes}`. Output: `ScheduleResponse` with ID, status, `is_demo`, timestamps.

**Success / failure.** Success: `201`, toast, navigation to calendar. Failure: `404` if the content item is missing/not owned; `400` if an external status is sent; `422` validation; `401`. Scheduling the same item twice creates two entries.

**Example.** Priya clicks **Schedule** on an Instagram Reel at 10:00. The calendar gets an entry for tomorrow at about 10:00 with status `scheduled_internal`; no Instagram account is contacted.

## 4.16 F16 — Smart Calendar management

**Purpose.** Provides an internal editorial calendar for planning when content will be posted. It deliberately does not claim that anything was published to a social network.

**Users and location.** Signed-in creators at `/calendar` (sidebar **Smart Calendar**). The page shows the recommended cadence from the creator's preferences.

**User steps.**
1. Toggle **Weekly View** (next 7 days) or **Monthly View** (next 30 days).
2. Fill Content Title, Platform, Date & Time, and status (`Planned` or `Scheduled Internal`), then click **Add**.
3. Use **-1d** or **+1d** on a card to move an entry by one day.
4. Click the trash icon to delete an entry. There is no confirmation dialog.

**Behind the scenes.**
1. `GET /calendar?start=&end=` returns the user's entries ordered by `scheduled_for` ascending, plus `recommended_posting_frequency` from `CreatorPreference`, `external_publishing_connected: false`, and an explanatory note. The frontend requests all entries without date parameters and keeps entries with `scheduled_for <= now + 7 days` (weekly view) or `<= now + 30 days` (monthly view). It applies **no lower bound**, so past entries are displayed too; entries scheduled beyond the selected horizon are hidden.
2. `POST /calendar` rejects `submitted_external` and `published_verified` with `400`. If `content_item_id` is supplied, it must belong to the user (`404` otherwise). It inserts a `ContentSchedule` with `is_demo=False`.
3. `PATCH /calendar/{schedule_id}` checks ownership (404 for other users), rejects external-publication statuses with `400`, and updates only provided fields (`title`, `platform`, `scheduled_for`, `lifecycle_status`, `notes`). The page uses this only for day shifts.
4. `DELETE /calendar/{schedule_id}` deletes the owned entry.

**Implementation map.**
- Frontend: `src/pages/CalendarPage.tsx`.
- API: `GET /calendar`, `POST /calendar`, `PATCH /calendar/{schedule_id}`, `DELETE /calendar/{schedule_id}`.
- Tables: `content_schedules`, `content_items` (ownership check), `creator_preferences` (cadence). No external service.

**Data in / data out.** Create input: `{content_item_id?, title, platform, scheduled_for, lifecycle_status, notes?}`. Response: `id`, `content_item_id`, title, platform, `scheduled_for`, `lifecycle_status`, notes, `external_post_id` (always empty in practice), `is_demo`, timestamps. Update accepts the same fields optionally except `content_item_id`.

**Success / failure.** Success: `201` create, `200` update/delete, toast, list reload. Failure: `400` for external-publication status; `404` for missing or another user's entry; `422` invalid date/status/title; `401`. Even a direct API caller cannot move an entry to `published_verified` through these routes.

**Example.** Priya adds "Telugu-English AI Viva Reel" on Instagram for tomorrow at 18:00 with status `scheduled_internal`. The card shows in Weekly View. She shifts it by `+1d`; the backend stores the new date. The platform banner still states that external publishing is not connected.

## 4.17 F17 — Agent Control Center and manual orchestration

**Purpose.** Lets a user run any allowed multi-agent workflow manually and inspect how it executed: selected agents, step order, status, timing, tokens, memory references, warnings, recommendations, and final JSON outputs.

**Users and location.** Signed-in creators at `/agents` (sidebar **Agent Control Center**); traces also appear in Studio after generation. The page lists 8 specialized agents and the workflow pipelines returned by the backend.

**User steps.**
1. Review the **Specialized Agent Roster** and **Recent Runs**.
2. Select a workflow (the UI hides `video_repurposing`), type a prompt, optionally tick **Offline preview fallback**, and click **Execute Autonomous Workflow**.
3. Inspect the **Agent Pipeline Graph** and expand handoff cards to see input summary, output summary, warnings, and next recommended action.
4. Click any run in Recent Runs to view its trace; use **Refresh Traces** to reload.

**Behind the scenes.**
1. `GET /agents/catalog` returns agent names/roles and the six-pipeline `WORKFLOW_PIPELINES` map. `GET /agents/runs?limit=20` (limit 1–100) and `GET /agents/runs/{id}` return runs with messages; ownership is enforced (`404` for another user's run).
2. `POST /agents/orchestrate` (rate-limited) accepts `workflow_type` in `idea_discovery|script_generation|cross_platform_campaign|full_autonomous_pipeline|performance_learning`, `request_text` (3–2,000 characters), `target_platforms`, `content_format`, optional `language_override`, `tone_override`, and `allow_preview_fallback`.
3. The orchestrator creates a `pending` `AgentRun`, checks the missing-information gate, sets `running`, performs Hindsight recall, performs reflect for `idea_discovery`, `performance_learning`, and `full_autonomous_pipeline`, runs the selected agents in order, and persists one `AgentMessage` per agent.
4. A failed agent stops the loop; the route raises an HTTP error using `error_status_code` (or `503` when the message mentions `GEMINI_API_KEY`, otherwise `502`) with `{message, agent_run_id, status}`. The failed run remains in history.
5. A `needs_review` agent result or BrandVoice `approved=false` marks the run `needs_review`; otherwise it is `completed`.
6. On success, a lesson/summary is retained in Hindsight: a PerformanceLearning durable lesson, else a ScriptWriter work summary, else top ResearchTrend titles. Usage rows are inserted: `agent_run` (1 unit) and `llm_tokens` (total tokens when above zero).

**Implementation map.**
- Frontend: `AgentsPage.tsx`, `AgentPipelineGraph.tsx`.
- API: `/agents/catalog`, `/agents/runs`, `/agents/runs/{run_id}`, `/agents/orchestrate`.
- Orchestrator: `workflows/orchestrator.py`; tables `agent_runs`, `agent_messages`, `usage_records`, `memory_events`; external: Gemini, Hindsight.

**Data in / data out.** Orchestrate input as listed above. Output `AgentRunResponse`: run ID, workflow, request, status, selected agents, summaries, memory operations, memory-used summary, duration, error message and `error_status_code`, final output JSON keyed by agent name, timestamps, and ordered messages.

**Success / failure.** Success: `200` with completed or needs-review trace. Failure: `503` missing Gemini key, `401` bad key, `404` bad model, `429` rate limit, `504` timeout, `502` malformed output, plus `422` validation and `429` own limiter. With preview fallback enabled, an agent error becomes a completed message using `offline_structural_preview` and the run can still succeed.

**Example.** Priya selects `script_generation`, enters "Write a Reel script on Git workflows", and runs it. The trace shows Step 1 CreatorIntelligenceAgent, Step 2 ScriptWriterAgent, Step 3 BrandVoiceAgent with timings and token counts; recall uses local DB fallback if Hindsight is down; the run is saved with final JSON for all three agents.

## 4.18 F18 — Video upload, audio extraction, and Whisper transcription

**Purpose.** Accepts a video or audio file, stores it safely, extracts audio when needed, and optionally transcribes it into timestamped segments so the video can be analyzed for clips.

**Users and location.** Signed-in creators on `/video` in the **Repurpose Video** tab (the page defaults to the newer **AI Video Producer** tab, so the user switches tabs) and its **Upload Video / Audio File** panel. The capability banner shows whether FFmpeg and Groq Whisper are ready, the maximum upload size, and the page-level offline fallback checkbox.

**User steps.**
1. Optionally enter a video title.
2. Choose an `.mp4`, `.mov`, `.mkv`, `.webm`, `.mp3`, `.wav`, or `.m4a` file.
3. Click **Upload & Process**; a progress bar shows upload progress.
4. Read the status and pipeline note on the new video card. If FFmpeg or Groq is missing, use transcript import instead.

**Behind the scenes.**
1. `POST /video/upload` is **not** rate-limited. It reads the upload in 1 MB chunks into memory and raises `413` as soon as `MAX_UPLOAD_MB` is exceeded. Accepted bytes are still held in memory until written. The form `title` field is required by the API; the UI sends the chosen filename when the title box is blank.
2. `validate_and_store_upload()` reduces the original name with `Path(...).name`, checks the extension allowlist (`400`), checks MIME is `application/octet-stream` or starts with `video/`/`audio/` (`400`), rejects empty files (`400`), generates a UUID filename with the original extension, verifies the resolved destination stays inside `UPLOAD_DIR`, and writes the bytes.
3. `probe_duration_seconds()` runs `ffprobe` if FFmpeg is available; otherwise duration is `0.0`.
4. An `UploadedVideo` row is created with status `uploaded`. `extract_audio_mp3()` returns `None` if FFmpeg is missing (`processing_status="unavailable_ffmpeg"`); for `.mp3`, `.wav`, `.m4a` it reuses the uploaded file; otherwise it runs FFmpeg to create an MP3.
5. If audio exists but `GROQ_API_KEY` is empty, status stays `uploaded` with a note to configure the key or import a transcript.
6. Otherwise `groq_service.transcribe_audio()` calls Whisper (`verbose_json`, segment timestamps). Segments are saved in `video_transcripts` with `transcription_source="groq_whisper"` and status `transcript_ready`. If Whisper returns text but no segments, one segment from `0` to `max(1, duration or 10)` is created. A `GroqServiceError` sets status `failed` and stores the message in `pipeline_notes` (the upload response is still `201`).
7. A `UsageRecord(action_type="video_process", units=1)` is always inserted.

**Implementation map.**
- Frontend: `VideoPage.tsx`; API: `GET /video/capabilities`, `POST /video/upload`.
- Service: `services/video_service.py`; external: FFmpeg/ffprobe and Groq Whisper.
- Tables: `uploaded_videos`, `video_transcripts`, `usage_records`.

**Data in / data out.** Multipart input: `title`, `language` (default `en`), `file`. Output: `UploadedVideoResponse` (ID, title, original filename, MIME, size, duration, status, notes, optional transcript with segments, clips).

**Success / failure.** Success: `201`; status reflects real capability (`transcript_ready`, `uploaded`, `unavailable_ffmpeg`, or `failed`). Failure: `400` unsupported extension/MIME/empty file; `413` size over limit; `422` missing title/file; `401`. A valid upload is never reported as transcribed when Groq is missing or failed.

**Example.** Priya uploads a 12 MB `lecture.mp4` on a machine with FFmpeg and a Groq key. CreatorOS stores it under a UUID name, extracts `audio.mp3`, receives segments such as `0–12s` and `12–35s`, saves the transcript, and returns `processing_status="transcript_ready"`. On a host without FFmpeg, the same upload returns `unavailable_ffmpeg` and advises transcript import.

## 4.19 F19 — Timestamped transcript import

**Purpose.** Provides a working Video Intelligence path when FFmpeg or Groq is unavailable, or when the creator already has an accurate transcript with timestamps. It does not fabricate timestamps.

**Users and location.** Signed-in creators in the **Import Timestamped Transcript (start|end|text)** panel on `/video`.

**User steps.**
1. Enter a session title.
2. Enter one segment per line as `start|end|text`, for example `0|15|Most students reread slides instead of practicing recall.`
3. Click **Create Timestamped Session**.
4. The new session appears in the list with a transcript and the **Identify Clip Opportunities** button.

**Behind the scenes.**
1. The page parses each non-empty line, splits on `|`, converts start/end to numbers, keeps only lines where both are numbers and `end > start` and text is non-empty. If none remain, it shows a toast and makes no request.
2. `POST /video/transcript-import` validates `title` (2–255), `language` (default `en`), and `segments` (at least 1; `start >= 0`, `end > 0`, `text` non-empty).
3. The route checks every segment has `end > start` (`400` otherwise), computes `max_end` as duration and joins segment texts as `full_text`.
4. It inserts an `UploadedVideo` with filename `transcript_import.json`, MIME `application/json`, empty `file_path`, `processing_status="transcript_ready"`, and the computed size and duration.
5. It inserts one `VideoTranscript` with `transcription_source="user_provided_transcript"` and the provided segments, then returns the serialized video.

**Implementation map.**
- Frontend: `VideoPage.tsx`; API: `POST /video/transcript-import`.
- Tables: `uploaded_videos`, `video_transcripts`. No external service.

**Data in / data out.** Input: `{title, language, segments: [{start, end, text}]}`. Output: `201 UploadedVideoResponse` with transcript and empty clips. No file is written to disk.

**Success / failure.** Success: `201`, session selected, transcript shown with timestamps. Failure: `400` if any segment has `end <= start`; `422` validation; `401`. Invalid lines typed in the UI are silently dropped before sending, so the UI may send fewer segments than typed; if all lines are invalid it stops locally.

**Example.** A creator pastes three segments: `0|18.5|...`, `18.5|44|...`, `44|72|...`. CreatorOS creates a transcript-ready video of 72 seconds with no media file. Clip analysis works; FFmpeg export later fails with a clear "source video file is not available" message because there is no source file.

## 4.20 F20 — Transcript-grounded clip analysis

**Purpose.** Uses the Video Intelligence Agent to select short, high-value clip moments whose start and end times are anchored to real transcript segments, never invented by the model.

**Users and location.** Signed-in creators on `/video` → **Repurpose Video** tab, with a transcript-bearing session selected, using **Identify Clip Opportunities**. The offline fallback checkbox is in that tab's header.

**User steps.** Select a video/transcript session, optionally toggle **Offline preview fallback**, click **Identify Clip Opportunities**, and review the generated clip cards (title, hook, excerpt, timeline).

**Behind the scenes.**
1. `POST /video/{video_id}/analyze` (rate-limited) checks ownership and requires a transcript with non-empty segments (`400` if absent).
2. It runs orchestrator workflow `video_repurposing` with `extra_inputs={"segments": transcript.segments_json}`. Agents: CreatorIntelligenceAgent → VideoIntelligenceAgent → BrandVoiceAgent. Hindsight recall runs; no reflect (workflow not in the reflect list).
3. The VideoIntelligence prompt wraps transcript lines in `<untrusted_transcript_data>` tags, instructs the model to treat contents as spoken text only, and requires times between the minimum start and maximum end of real segments. The fallback builder groups transcript segments into up to three grounded clips.
4. The **VideoIntelligenceAgent** clamps every clip before returning its structured output: `start` between min and max transcript time; `end` between `start + 0.5` and max time; if `start >= max`, it is moved back so the clip still fits; values are rounded to two decimals. The route itself does not re-clamp; it uses the agent's start/end values as returned.
5. The route deletes all previous clips for that video, then inserts a new `VideoClip` for each suggested clip with `export_status="suggested"`. `transcript_excerpt` is built from segments whose `[start, end]` overlaps the clip interval. The video status becomes `analyzed` and notes record the number of clips. (Clamping lives in `agents/video_intelligence.py`, not in `api/routes/video.py`.)
6. If the orchestrator fails, the route raises its upstream status; old clips are not deleted in that case.

**Implementation map.**
- Frontend: `VideoPage.tsx`; API: `POST /video/{video_id}/analyze`.
- Agents: `agents/video_intelligence.py`, `creator_intelligence.py`, `brand_voice.py`; orchestrator; tables `video_clips`, `uploaded_videos`, `agent_runs`, `agent_messages`, `usage_records`; external: Gemini, Hindsight.

**Data in / data out.** Input: `{allow_preview_fallback}`. Output: `UploadedVideoResponse` with the transcript and the new clips, each with `id`, `video_id`, `title`, `start_seconds`, `end_seconds`, `transcript_excerpt`, `reason_selected`, `hook`, `caption`, `platform`, `export_status`, `download_ready`, `created_at`.

**Success / failure.** Success: `200` with grounded clip suggestions. Failure: `400` no transcript; `404` video not owned/missing; `503/4xx/5xx` Gemini errors when fallback is off; `429`. A re-analysis replaces earlier clips, including any previously exported clip references (the exported file on disk is not deleted by this route).

**Example.** Transcript segments end at 58.0s. The model proposes `start=12.0, end=999.0`; the agent clamps the end to `58.0`. The clip opens at 12.0s and ends at 58.0s, with an excerpt formed from the overlapping segments. The test suite checks this exact 999 → 58 clamp.

## 4.21 F21 — Clip boundary editing, FFmpeg export, and download

**Purpose.** Lets the creator adjust clip start/end times, export a real trimmed MP4 when a source file and FFmpeg exist, and download only a clip file that is actually ready.

**Users and location.** Signed-in creators on `/video` → **Repurpose Video** tab, in each **Repurposing Clips & Editable Timeline** card: Start (sec), End (sec), **Save Bounds**, **Trim Clip**, and (when ready) **Download**.

**User steps.**
1. Enter a new start/end (0.5-second steps in the UI) and click **Save Bounds**.
2. Click **Trim Clip** to request export. A toast reports success or that export is unavailable.
3. When `download_ready` becomes true, click **Download**.

**Behind the scenes — edit bounds.** `PATCH /video/clips/{clip_id}` checks ownership, computes new start/end, rejects `end <= start` (`400`), and rejects `end > video.duration_seconds + 0.5` when duration is known (`400`). It rounds both values to two decimals, applies optional `title`, `hook`, `caption`, and `platform`, recomputes the transcript excerpt from overlapping segments, and — if start or end was supplied — resets `export_status="suggested"` and clears `clip_file_path`. The response's `download_ready` is true only when status is `ready_for_download`, a file path exists, and that file exists on disk.

**Behind the scenes — export.** `POST /video/clips/{clip_id}/export` checks ownership and calls `export_video_clip()`:
1. If FFmpeg is unavailable → fail message; if the source file path is empty or missing (transcript-only sessions) → fail message.
2. It ensures `CLIP_EXPORT_DIR` exists and targets `clip_{clip_id}_{8hex}.mp4` inside it.
3. FFmpeg runs with an argument list and timeout of 120s: `-y -ss {start} -to {end} -i {source} -c:v libx264 -c:a aac -movflags +faststart {output}`.
4. Success requires return code 0 and a non-empty output. On failure the route sets `export_status` to `ffmpeg_unavailable` or `failed`, commits, and returns `422 {detail: message}`. On success it stores the path, sets `ready_for_download`, commits, and returns the clip.

**Behind the scenes — download.** `GET /video/clips/{clip_id}/download` checks ownership; if the clip is not exported or has no path it returns `409`; if the file is missing on disk it returns `404`; otherwise it streams `FileResponse` as `video/mp4` with filename `creatoros_clip_{clip_id}.mp4`. The page uses `fetch()` with the Bearer header, converts the response to a Blob, and clicks a temporary download link. It shows a generic toast if the response is not OK.

**Implementation map.**
- Frontend: `VideoPage.tsx` (`ClipEditorCard`, `handleUpdateClip`, `handleExportClip`, `handleDownloadClip`).
- API: `PATCH /video/clips/{clip_id}`, `POST /video/clips/{clip_id}/export`, `GET /video/clips/{clip_id}/download`.
- Service: `services/video_service.py`; table: `video_clips`; external: FFmpeg.

**Data in / data out.** Edit input: `{title?, start_seconds?, end_seconds?, hook?, caption?, platform?}`. Export input: none. Download output: binary MP4 file or JSON error.

**Success / failure.** Success: updated bounds save and force re-export; export returns `ready_for_download`; download returns the MP4. Failure: `400` invalid bounds; `404` clip not owned/missing or exported file missing; `409` download before export; `422` export failed (no FFmpeg, no source file, or FFmpeg error); `401`. Clip analysis tests cover the `409` gate and the `422` path when export is unavailable; a successful real FFmpeg export was **not** run in this documentation session because FFmpeg is absent from this host.

**Example.** A creator uploads `lecture.mp4` (duration 95s), analyzes clips, sets one clip to 18.5–72.0s, saves bounds, and clicks **Trim Clip**. FFmpeg writes `processed_clips/clip_7_ab12cd34.mp4`; the Download button appears. For a transcript-only session with the same bounds, export returns `422` because no source video exists.

## 4.22 F22 — Growth analytics overview and real metric logging

**Purpose.** Shows output volume, engagement totals, platform/format distribution, trend charts, and feedback history while clearly separating real creator records from seeded sample demo records.

**Users and location.** Signed-in creators at `/analytics` (sidebar **Growth & Learning**).

**User steps.**
1. Read the data-integrity banner and four KPI cards.
2. Review the **Views & Saves Trend** area chart (titled with a sample-data warning when applicable) and **Platform Content Distribution** bar chart.
3. Use **Log Real Post Performance (Non-Demo)** to enter Platform, Format, Views, Likes, and Saves, then click **Save Real Metric**.
4. Review **Creator Learning History** at the bottom right.

**Behind the scenes.**
1. `GET /analytics/overview` loads all content items, schedules, analytics records (ascending by date), and feedback rows for the user.
2. It splits records into `real_records` (`is_sample_demo=false`) and `sample_records`. Counts derive from content items and schedules: created, approved, scheduled, and `published_verified` (no normal API route sets the last status, so it is normally 0).
3. Engagement totals (views, likes, saves, shares) are the sum of **all** records, including sample demo records. Platform and format distributions come from content items.
4. The data label is one of: `Real Creator Metrics (DB)`, `Mixed: Real Creator Metrics + Labeled Sample Demo Data`, `Sample Demo Analytics (For Presentation Only — Not Live Social API Data)`, or `No Performance Metrics Logged Yet`.
5. `POST /analytics/records` validates non-negative counts and `0–100` CTR, checks ownership if `content_item_id` is supplied, and inserts an `AnalyticsRecord` with `is_sample_demo=False`.

**Implementation map.**
- Frontend: `AnalyticsPage.tsx` (Recharts AreaChart and BarChart).
- API: `GET /analytics/overview`, `POST /analytics/records`.
- Tables: `analytics_records`, `content_items`, `content_schedules`, `content_feedback`. No external analytics API is connected.

**Data in / data out.** Log input: `{content_item_id?, platform, content_format, views, likes, comments, shares, saves, watch_time_seconds, ctr_percent, notes}`. Overview output: `counts`, `engagement_totals`, `data_integrity`, `platform_distribution`, `format_distribution`, `performance_trends`, `feedback_patterns`, `records`. The UI form sends only platform, format, views, likes, saves, and a fixed note; other fields default to zero.

**Success / failure.** Overview succeeds for any signed-in user even with no data. Logging returns `201`; `404` if `content_item_id` is missing/not owned; `422` invalid numbers; `401`. There is no edit/delete endpoint for analytics records in current code.

**Example.** Demo user Priya's account shows `Sample Demo Analytics` with 4 records (total views 22,000) and banner text saying it is for presentation only. She logs a real Instagram Reel with 1,500 views, 120 likes, and 85 saves. The label becomes Mixed; real records count is 1, sample count is 4; totals now include both. The page labels the source honestly.

## 4.23 F23 — Performance Learning Agent

**Purpose.** Synthesizes recent feedback and analytics into practical lessons, suggested experiments, and revised strategy guidance, then retains the durable lesson in memory.

**Users and location.** Signed-in creators on `/analytics` using **Run Performance Learning Agent** (with the **Offline preview fallback** checkbox beside it).

**User steps.** Click **Run Performance Learning Agent**; wait for the call; review the **Performance Learning Agent Recommendations** panel (What Appears to Work, Needs Improvement, Suggested Experiments, Durable Lesson Retained with data caveat).

**Behind the scenes.**
1. `POST /analytics/learn` (rate-limited) accepts `question` (5–500 characters) and `allow_preview_fallback`; the page sends a fixed question.
2. It runs orchestrator workflow `performance_learning`: recall → reflect → PerformanceLearningAgent → ContentStrategyAgent.
3. The orchestrator attaches the latest 10 feedback rows and latest 15 analytics rows as `extra_inputs`; the analytics items include their `is_sample_demo` flag, and the agent prompt requires a `data_caveat` and forbids overclaiming causation.
4. On success, the orchestrator retains `durable_memory_lesson` in Hindsight as `feedback_lesson`. Usage rows are created as for other workflows.
5. If the run fails, the route raises its upstream status; otherwise it returns `{learning_insights, updated_strategy, agent_run}`.

**Implementation map.**
- Frontend: `AnalyticsPage.tsx` (displays `learning_insights` only; `updated_strategy` and `agent_run` are returned but not shown).
- API: `POST /analytics/learn`; agents `performance_learning.py`, `content_strategy.py`; orchestrator.
- Tables: `agent_runs`, `agent_messages`, `content_feedback`, `analytics_records`, `content_ideas`, `content_items`, `usage_records`, `memory_events`; external: Gemini, Hindsight.

**Data in / data out.** Input: `{question, allow_preview_fallback}`. `learning_insights` fields: `what_works[]`, `needs_improvement[]`, `possible_explanations[]`, `suggested_experiments[]`, `future_strategy_changes[]`, `durable_memory_lesson`, `data_caveat`. `updated_strategy` is a ContentStrategyOutput object.

**Success / failure.** Success: recommendations panel renders and memory receives the lesson when Hindsight is available. Failure: `503` missing Gemini key (fallback off), `401/404/429/502/504` Gemini errors, `429` own limiter, `422` validation. With fallback on, the offline builder produces a caveated lesson from feedback directives and demo analytics status.

**Example.** After several 4–5 ratings praising short exam hooks plus one low rating for a long intro, Priya clicks the button. The agent returns "what works: practical exam hooks", "needs improvement: shorten the intro", an A/B experiment, and the durable lesson "Lead with a student example in the first three seconds"; the lesson is retained for later content generation.

## 4.24 F24 — Demo workspace reset

**Purpose.** Restores the demo creator to a clean seeded state before a presentation or evaluation by clearing the demo memory bank, deleting and recreating the demo account, and issuing a fresh token.

**Users and location.** Only the signed-in demo account (`is_demo=true`). The **Reset Demo** button appears on `/dashboard` only when `data.is_demo` is true.

**User steps.** Sign in through the demo button, open the dashboard, and click **Reset Demo**. The dashboard reloads with the original seeded content.

**Behind the scenes.**
1. `POST /demo/reset` is rate-limited and requires `get_current_user`. A non-demo user gets `403`; no token gets `401`.
2. `seed_or_reset_demo_user(reset_existing=True)`: if the demo user exists, calls `hindsight_service.clear_user_memories()` for that existing user (attempting to clear the remote bank and logging a `delete` event), then deletes the user row. Dependent rows cascade-delete; `revoked_tokens` are not linked to users and remain.
3. It recreates the demo user and all seeded rows described in F03, then attempts to retain the initial demo fact in the new bank.
4. It returns a new `TokenResponse` with a new JWT. The frontend calls `setSessionFromToken` and reloads the dashboard.

**Implementation map.**
- Frontend: `DashboardPage.tsx`; API: `POST /demo/reset`; service: `demo_service.py`.
- Tables: all demo-owned tables; external: Hindsight clear and retain.

**Data in / data out.** Input: none (Bearer token of demo user). Output: new `TokenResponse` with `user.is_demo=true`.

**Success / failure.** Success: `200`, old demo data gone, seeded data back. Failure: `401` unauthenticated; `403` normal creator; `429` own limiter; `500` database error. If the remote Hindsight clear fails, the local reset still continues, and the old remote bank may remain under the old user ID. The new user receives a new ID, so the new bank ID is different.

**Example.** During a demo, the judge rejects several ideas and changes the profile. Before the next session, the presenter clicks **Reset Demo**. CreatorOS clears `creatoros_user_1` (best effort), deletes user 1, creates user 13 with the original TechWithKiran sample data, and returns a new token for `creatoros_user_13`.

## 4.25 F25 — Offline structural preview mode

**Purpose.** Lets evaluators see the complete interface and workflow structure when Gemini is missing or temporarily unavailable, without falsely presenting fallback text as real AI output.

**Users and location.** Checkboxes on `/studio`, `/agents`, `/memory` (Before/After panel), `/video`, and `/analytics`. The checkbox defaults: Studio off, Agents off, Before/After on, Video on, Analytics on.

**User steps.** Tick **Offline preview fallback** before running an action. Results show an **Offline preview** label in the memory badge, and warnings in agent messages. Untick it to require real Gemini generation.

**Behind the scenes.**
1. Each affected request sends `allow_preview_fallback=true`.
2. `BaseAgent.run_structured()` raises `GeminiUnavailableError` when no key exists, or catches any `GeminiServiceError` from a real call. If fallback is allowed and the agent defines a `fallback_builder`, it returns a completed handoff built locally with `model_used="offline_structural_preview"`, zero tokens, and a validation warning explaining why.
3. Content generation marks such items `generation_source="offline_structural_preview"`. The badge shows `Offline preview`. When no agent used preview, the source is `gemini_llm`.
4. Direct calls follow their own rules: section regeneration writes a bracketed placeholder only when `GEMINI_API_KEY` is missing (a configured-but-failing Gemini call raises an error and does not fall back); Before/After uses fixed Session 1 and Session 2 examples (and may skip Gemini entirely if no key); Video Intelligence groups real transcript segments into up to three clips; Performance Learning builds a caveated lesson from feedback.
5. With fallback **off**, the same missing key returns `503`, and upstream auth/model/quota/timeout errors keep their mapped status.

**Implementation map.**
- Frontend: checkboxes and request fields in `StudioPage.tsx`, `AgentsPage.tsx`, `MemoryPage.tsx`, `VideoPage.tsx`, `AnalyticsPage.tsx`.
- Backend: `agents/base.py`, route fallback branches, `GenerateContentRequest.allow_preview_fallback`, and related schemas.
- No extra tables; preview runs still create normal run/message/content records with preview labels.

**Data in / data out.** Input: the normal request plus a boolean. Output: normal response shape, with preview labels, zero token usage, and warnings instead of an error.

**Success / failure.** Success: preview workflow completes and is clearly labelled. Failure: with fallback off, `503` for missing key or the real upstream status. For agent workflows and Before/After, a configured-but-failing Gemini call can also switch to preview when fallback is on; check the badge and warnings to notice this. Section regeneration is the exception: it falls back only when the key is missing, not when a configured call fails.

**Example.** On a laptop with no `GEMINI_API_KEY`, a reviewer ticks the box in Studio and generates a package. Three draft items appear with `generation_source=offline_structural_preview`; the agent messages record the preview warning; no tokens are reported. This is structural preview, not real AI reasoning.

## 4.26 F26 — Workspace usage and integration/health diagnostics

**Purpose.** Reports whether the database and external integrations are available, shows plan and usage counts, and helps developers diagnose configuration problems without reading server logs first.

**Users and location.**
- Dashboard cards: Hindsight Memory, Gemini Inference Engine, Workspace Usage, Creator Voice Profile.
- Memory page banner: Hindsight connected or offline.
- API diagnostics: `GET /health` (public), `GET /memory/status`, `GET /memory/gemini-status`, `GET /memory/groq-status` (signed in). `GET /docs` exposes interactive OpenAPI documentation.

**User steps.** Open the dashboard to see integration and usage cards; open `/memory` and click **Refresh Status**; developers can call `/api/v1/health` or open `/docs`. A creator cannot edit plans or upgrade through the UI.

**Behind the scenes.**
1. `GET /health` runs `SELECT 1`, calls Hindsight health (3-second timeout), checks Gemini/Groq key presence, and checks `shutil.which(FFMPEG_PATH)`. It returns `status="ok"` only if the database check passes; otherwise `degraded`.
2. `GET /memory/status` returns bank ID plus Hindsight configured/connected/API URL/message.
3. `GET /memory/gemini-status` calls Gemini `models.list()` (cached five minutes in the client instance) and reports whether the configured model is listed; it returns `configured=false` with a clear message when no key exists. `GET /memory/groq-status` validates `GROQ_MODEL` against Groq's model list similarly.
4. Dashboard usage: plan name from `users.plan` (fallback `Creator Free`), count of all `AgentRun` rows, limit from `plan.monthly_ai_runs_limit` (fallback 150), sum of `llm_tokens`/`groq_tokens` units, and count of `UploadedVideo` rows. Default plans `free`, `creator_pro`, and `studio` are seeded at startup with limits 150/1500/5000 and prices 0/29/79 USD.

**Implementation map.**
- Frontend: `DashboardPage.tsx`, `MemoryPage.tsx`; API: `api/routes/health.py`, memory status endpoints; services: `dashboard_service.py`, `plan_seed.py`, `gemini_client.py`, `groq_client.py`.
- Tables: `subscription_plans`, `agent_runs`, `usage_records`, `uploaded_videos`, `memory_events`. External: Hindsight health, Gemini/Groq model listing.

**Data in / data out.** `/health` output includes `status`, `app_name`, `database_connected`, `database_dialect`, Gemini/Groq flags and model names, Hindsight flags/URL/message, and `ffmpeg_available`. Model-status outputs include `configured`, `configured_model`, `model_available`, up to 25 `available_models`, and `message`.

**Success / failure.** Healthy: database connected and flags reflect reality. Hindsight offline: health still returns `200` with `hindsight_connected=false` and a message (health may wait up to 3 seconds). Failure: database check fails → `status="degraded"`; model listing errors are returned in `message`; status endpoints require auth (`401` without token); health is public and exposes configuration metadata. Plan limits are informational only; no route blocks usage when a limit is exceeded, and the "monthly" counters are all-time.

**Example.** On the current documentation host, `/health` would report `ffmpeg_available: false` and `hindsight_connected: false` unless a server is running; the dashboard would show `Hindsight Server Offline (Local DB Active)` and `Gemini Inference Engine: Not configured` if no key is set. The app still opens, and fallback mode can be used explicitly.

## 4.27 F27 — Edge TTS audio narration and voiceover studio

**Purpose.** Turns a content script or free text into a real MP3 narration with a selectable Microsoft Edge neural voice and adjustable speech rate. The audio can be previewed, downloaded, reused, and attached to an AI Video Producer project.

**Users and location.** Signed-in creators in two places: the compact **Edge TTS Voiceover Studio** panel attached to the active draft in `/studio`, and the narration section of `/video` → **AI Video Producer**. The Studio also has a **Produce Video with Stock Footage** button that navigates to `/video?contentId={item.id}&tab=producer`.

**User steps.**
1. Keep or edit the narration script (Studio prefills hook, body, and CTA from the active content item and always uses the content title for the audio label; the compact Studio panel hides the **Audio Track Label** field and saved-narration selector, which appear only in the non-compact Producer panel).
2. Choose a locale and neural voice, and adjust the **Speech Speed** slider (UI range `-30%` to `+40%`, step 5%; Studio also preselects a locale from the content language hint when Telugu, Hindi, or Spanish is detected).
3. Click **Generate Audio (MP3)** (or **Generate New Audio**).
4. After an MP3 is ready, use the inline audio player, click **Download MP3**, or change the text/voice/rate and click **Regenerate Current**.
5. In the AI Video Producer, generating audio or selecting a saved narration calls `persistProject({audioId})`, which creates or updates the project with that `audio_id`.

**Behind the scenes.**
1. The panel loads `GET /audio/voices` (Edge TTS voice list cached for one hour; stale cached voices are used if a refresh fails). The Producer workspace also loads `GET /audio` for up to 50 saved narrations and shows a **Previously Generated Narrations** selector.
2. **Generate** calls `POST /audio/generate` (rate-limited bucket `media_tts`, 60/min default). If text is blank and a content item is selected, the API composes hook + body + CTA. It rejects empty text and validates text length (15,000 characters), voice name pattern then catalog membership when the voice catalog is available, rate (`-50%` to `+100%`), and pitch (`-50Hz` to `+50Hz`).
3. `EdgeTTSService` streams audio chunks from Microsoft Edge TTS to a temporary file, tracks word/sentence boundaries for a duration estimate, requires non-empty output, and atomically moves the MP3 into `AUDIO_EXPORT_DIR`. FFprobe duration replaces the estimate when FFprobe is available.
4. The API stores a `GeneratedAudio` row with status `ready`, a `tts_audio` usage record (units 1, voice as `model_name`, character count metadata), and returns `audio_ready` derived from row status and file existence.
5. **Regenerate** calls `POST /audio/{audio_id}/regenerate`, updates the same row, writes a `tts_audio_regen` usage record, and deletes the old MP3 if the path changed. **Download/preview** uses `GET /audio/{audio_id}/file` (`download=true` for attachment); the browser fetches a blob with the Bearer token. The stored language label comes from Edge TTS voice metadata (or a locale fragment if metadata is unavailable), and duration uses ffprobe when available, otherwise Edge TTS boundary timing.

**Implementation map.**
- Frontend: `src/components/AudioNarrationPanel.tsx` (used by `StudioPage.tsx` and `VideoProducerStudio.tsx`); `fetchAuthorizedBlobUrl` / `downloadAuthorizedFile` in `services/api.ts`.
- API: `/audio/voices`, `/audio/generate`, `/audio/{id}/regenerate`, `/audio`, `/audio/{id}`, `/audio/{id}/file`, `DELETE /audio/{id}`.
- Services: `services/tts_service.py`, `services/video_service.py` (duration probe). Tables: `generated_audio`, `usage_records`; external: Microsoft Edge TTS online service; optional FFprobe.

**Data in / data out.** Generate input: `{title?, content_item_id?, text?, voice, rate, pitch}`. Output `GeneratedAudioResponse`: id, content_item_id, title, source_text, voice, language label, rate, pitch, mime_type, size_bytes, duration_seconds, status, error_message, audio_ready, timestamps. No `file_path` is returned.

**Success / failure.** Success: `201` with ready record and MP3; Studio/Producer can play and download it. Failure: `404` content item not owned; `400` empty text, invalid voice/rate/pitch, or voice not in the supported list; `422` schema pattern validation or Edge TTS returning no audio; `502` upstream synthesis/empty audio failure; `504` timeout (voice list `503` when unavailable with no cache); `429` own limiter. Edge TTS requires outbound network access; no API key is used. The UI currently exposes rate only (range `-30%` to `+40%`) and always sends `pitch: "+0Hz"`. There is no delete button in the panel, and `GET /audio/{id}` and `DELETE /audio/{id}` are API-only.

**Example.** Priya opens her approved Reel, edits the prefilled script to under 500 characters, selects `en-US-AriaNeural` at `+10%`, and clicks **Generate Audio (MP3)**. CreatorOS writes a unique MP3, records the narration linked to the content item, shows an audio player, and the Producer can later attach that same audio to a video project.

## 4.28 F28 — Coverr stock video search and script scene extraction

**Purpose.** Helps a creator turn a script into visual scene ideas and find real, licensed stock footage for each scene, with attribution built in.

**Users and location.** Signed-in creators on `/video` → **AI Video Producer**, in the **Stock Footage Search (Coverr)** and scene-step sections of `VideoProducerStudio`.

**User steps.**
1. Load or type a script (optional; the project can use a saved content item).
2. Click **Suggest Scenes from Script** to get up to five short visual search queries.
3. Edit or accept the search query, choose an orientation (default **All Orientations**), and click **Search Footage**; clicking a scene suggestion runs that query immediately.
4. Preview clips, use page buttons to see more results, and click **Select Clip** (clicking an already-selected result removes it; **Replace** swaps an existing selected clip).
5. Reorder or remove clips in the selected list.

**Behind the scenes.**
1. **Extract scenes** calls `POST /stock-videos/extract-scenes` (rate-limited bucket `media_stock`, 60/min). If `script_text` is absent it reads the owned content item and composes hook/body/CTA. It splits lines or sentences into at most `max_scenes` (UI sends 5). If `use_ai` is true and Gemini is configured, Gemini returns scene text, 2–4 word search query, and a visual note; any Gemini error is silently caught and the local keyword extractor is used. `extraction_source` states `gemini_llm` or `keyword_extractor`.
2. **Search** calls `GET /stock-videos/search` (rate-limited `media_stock`). Without `COVERR_API_KEY` it returns `503`. It calls the Coverr Stock Videos API (`https://api.coverr.co/videos`) with the key in the `x-api-key` header, `urls=true`, a zero-based page (`page - 1`), `page_size` (raised up to 3× and capped at 100 when local square/duration filtering is active), `sort` (`popular` default; UI sends none), and filter `is_premium:false` (plus `is_vertical:true` for portrait or `is_vertical:false` for landscape). It caches normalized responses in memory for `COVERR_CACHE_TTL_SECONDS` (1 hour default, up to 200 entries), truncates the query to 120 characters for Coverr, filters square/duration results locally, picks the preview URL (`mp4_preview` fallback `mp4`/`mp4_download`) and download URL (`mp4` fallback `mp4_download`/`mp4_preview`), derives effective resolution (default source bound 1920×1080, adjusted to the HD rendition label), computes aspect ratio and available-resolution labels, uses the Coverr title or first tags, and sets `Videos by Coverr` attribution plus a Coverr source URL (`https://coverr.co/videos/{slug}?...utm...`).
3. The browser plays Coverr/CDN-hosted preview media; the backend does not proxy preview bytes. nginx CSP allows `coverr.co`, `*.coverr.co`, `storage.googleapis.com`, and `storage.cloud.google.com` for images/media.
4. Selecting clips stores their metadata (including provider, available resolutions, download URL, attribution, optional scene label) in frontend state; the UI deduplicates by `provider:external_id` and builds its Video Credits list. If a project is already active, changes save immediately via `PATCH /video-studio/projects/{id}`; otherwise the selection is saved when the creator clicks **Save Project**/**Create Project Draft**, generates/selects audio, or starts a render (which creates the project). Up to 15 clips are allowed.

**Implementation map.**
- Frontend: `components/VideoProducerStudio.tsx`; calls `/stock-videos/extract-scenes`, `/stock-videos/search`.
- API: `GET /stock-videos/capabilities`, `GET /stock-videos/search`, `POST /stock-videos/extract-scenes`.
- Services: `services/stock_video_service.py` (Coverr client, URL/host validation, SSRF helpers, safe download used later by assembly), Gemini direct call for scene extraction. No new table for search results.
- External: Coverr API (`COVERR_API_KEY`), optional Gemini.

**Data in / data out.** Search query params: `query` required; `orientation`, `sort` (popular|trending|date), `page`, `per_page`, `min_duration`, `max_duration`, `provider` optional. The UI sends `query`, `orientation` only when not `all`, `page`, and `per_page=9` (it does not send `sort`). Search result item fields: provider (`coverr`), external_id, title, thumbnail_url, preview_url, download_url, duration, width, height, aspect_ratio, available_resolutions[], author_name (`Coverr`), author_url, source_url, attribution_text (`Videos by Coverr`), scene_label. Search response also includes total_results, attribution_credit, attribution_url, and optional rate_limit_remaining/rate_limit_reset parsed from `X-RateLimit-*` headers. Extract input: `{content_item_id?, script_text?, max_scenes, use_ai}`; output includes `scenes[]` and `extraction_source`.

**Success / failure.** Success: normalized results and scene suggestions render. Failure: `503` missing Coverr key or connection error; `504` Coverr timeout; `502` Coverr auth/upstream/invalid payload failure; `429` Coverr rate limit or own limiter; `400` disallowed provider, empty script, or Coverr parameter validation; `404` content item not owned; `422` request validation. Gemini scene extraction failure does not raise; it returns local keyword scenes and says so. The backend does not download clips during search.

**Example.** A script about exam preparation yields scenes such as "student typing laptop". Searching returns several portrait clips with author credits and durations. Priya selects two clips; their metadata and attribution are saved to the project draft.

## 4.29 F29 — AI Video Producer projects, background assembly, and final MP4 download

**Purpose.** Combines narration audio and selected stock clips into a finished vertical, horizontal, or square MP4, synchronized to the narration duration, with progress tracking, preview, download, and preserved attribution.

**Users and location.** Signed-in creators on `/video` → **AI Video Producer** (the default tab on `/video`), or via the Studio button **Produce Video with Stock Footage**.

**User steps.**
1. Select an existing project or start a new one; choose a saved script/content item or type script text.
2. Set the project title, aspect ratio (`9:16`, `16:9`, `1:1`), and transition (`crossfade` or `none`).
3. Generate narration or attach saved narration audio in the panel; selecting audio saves it to the project.
4. Add stock clips and arrange their order.
5. Click **Generate Final Video**. The page shows progress and polls every 1.2 seconds.
6. When status becomes completed, preview the final video and click **Download Final MP4**. A collapsible **Video Credits** panel shows per-source credits and a `Videos by Coverr` attribution link next to the player.

**Behind the scenes — project save.** `POST /video-studio/projects` creates a draft; `PATCH /video-studio/projects/{id}` updates it. Both verify owned content/audio links and validate each clip's provider is enabled (`coverr`) and `download_url` is HTTPS on the provider's initial host allowlist (`coverr.co`, `cdn.coverr.co`, `storage.coverr.co`) with no embedded credentials or non-443 port. Coverr search clips already carry `Videos by Coverr`; if a clip arrives without attribution text, the backend adds `Video by {author} on Coverr`. `attribution_summary` joins deduplicated `attribution (source URL)` entries with ` | `. Edits are rejected with `409` while a render is active. When Studio navigates with `contentId`, the Producer loads an existing project for that content item or prefills the title `{title} (Video)`, script from hook/body/CTA, aspect `16:9` for YouTube or `9:16` otherwise, and selects the newest saved narration linked to that item.

**Behind the scenes — render.**
1. `POST /video-studio/projects/{id}/render` (rate-limited bucket `media_render`, uses the AI limit 30/min) requires an owned project, not already rendering, FFmpeg available, a ready attached audio file, and at least one selected clip. It sets status `queued` at 5% and returns `202`.
2. An **in-process asyncio background task** (with its own DB session factory and a per-project `asyncio.Lock`) downloads clips safely: HTTPS, initial host allowlist `coverr.co`, `cdn.coverr.co`, `storage.coverr.co`; redirect hops (up to four) allow those suffixes plus `storage.googleapis.com` and `storage.cloud.google.com`; every hop checks DNS results against private/loopback/link-local/multicast/reserved/unspecified IPs; content type must be `video/*` or `application/octet-stream`; and the stream is capped at `MAX_STOCK_CLIP_MB` (80 MB). After each successful download the provider sends a non-fatal download telemetry PATCH to `/videos/{external_id}/stats/downloads` (5 s timeout; errors ignored). Duplicate URLs are downloaded once.
3. Each downloaded clip is probed for duration/resolution and must contain a valid video stream; missing probe duration falls back to the saved clip duration (or 5 s). `compute_timeline_plan()` trims clips proportionally with water-filling when total footage covers narration, reduces or disables the 0.5-second crossfade when segments are too short, or loops clips in order when footage is shorter than narration. FFmpeg uses xfade (fade) only when fade duration is above zero; otherwise it concatenates segments.
4. FFmpeg scales/crops every segment to the target dimensions (1080×1920, 1920×1080, or 1080×1080), sets 30 fps, encodes libx264 veryfast CRF 22 with AAC 192k 44.1 kHz, and writes a temporary dot-prefixed MP4 with a 240-second timeout. The output is named `project_{uuid4hex}.mp4`, moved atomically into `VIDEO_EXPORT_DIR`, and probed for final duration; downloaded stock clips live in a temporary directory that is cleaned up.
5. Progress statuses update the row (`queued` 5% → `downloading_clips` 15–<50% → `rendering` 60% → `completed` 100%). On success the task stores output metadata and a `usage_records` row (`video_assembly`, units 1, metadata project_id, clips_count, duration_seconds). Failures mark `failed`, reset progress to 0, keep selections, and store `error_message` (or a generic unexpected-render message). A prior output file is deleted after a successful re-render.
6. **File access** uses `GET /video-studio/projects/{id}/file` (`download=true` for attachment); the page fetches a blob URL with Bearer auth. `DELETE /video-studio/projects/{id}` is API-only and removes the final MP4.

**Implementation map.**
- Frontend: `components/VideoProducerStudio.tsx` (default export not used); embedded by `pages/VideoPage.tsx`; types in `types/api.ts`.
- API: `/video-studio/capabilities`, `/video-studio/projects` (GET/POST), `/video-studio/projects/{id}` (GET/PATCH/DELETE), `/video-studio/projects/{id}/render`, `/video-studio/projects/{id}/file`.
- Services: `services/video_assembly_service.py`, `services/stock_video_service.py` (rules for URL validation and safe download); tables: `video_projects`, `generated_audio`, `usage_records`, optional `content_items`; external: Coverr CDN downloads and FFmpeg/ffprobe.

**Data in / data out.** Project response includes id, links, title, script_text, aspect_ratio, transition_style, selected_clips[], status, progress_percent/message, output_ready, output_duration_seconds, output_size_bytes, attribution_summary, error_message, optional audio object, timestamps. The server output path is not returned.

**Success / failure.** Success: project created/updated; render returns `202`, background task completes, final MP4 preview/download works. Failure: `409` edit/render/delete during active render; `422` FFmpeg unavailable at render start; `400` missing/unready audio, no clips, or invalid clip URL; `404` project/reference missing; render task failures become `status="failed"` with `error_message` (for example Coverr download failure, SSRF/DNS block, size cap, invalid stream, or FFmpeg error). Because tasks are in-process, a backend restart loses an active render (the row can remain in an active status); there is no durable queue, cancel endpoint, or automatic retry.

**Example.** Priya selects a saved Reel, sets 9:16 with crossfade, attaches a 42-second narration, selects three portrait Coverr clips, and clicks **Generate Final Video**. The backend queues the job, downloads clips, trims them proportionally to 42 seconds, renders a 1080×1920 MP4 with the narration track, records `video_assembly` usage, and the UI shows the finished player and **Download Final MP4** with preserved Coverr credits.

## 4.30 Feature summary matrix

| ID | Feature | Primary endpoints | Main tables | Works without external services? |
|---|---|---|---|---|
| F01 | Creator registration | `POST /auth/register` | `users`, `subscription_plans` | Yes (no external call) |
| F02 | Sign-in / session restore | `POST /auth/login`, `GET /auth/me` | `users`, `revoked_tokens` | Yes |
| F03 | Demo login and seed | `POST /demo/login` | Demo-owned tables | Yes; Hindsight best effort |
| F04 | Logout revocation | `POST /auth/logout` | `revoked_tokens` | Yes |
| F05 | Onboarding / profile | `GET/PUT /onboarding` | `creator_*`, `social_accounts`, `users`, `memory_events` | Yes; Hindsight best effort |
| F06 | Dashboard | `GET /dashboard` | Multiple read-only tables | Yes; Hindsight flag false |
| F07 | Memory inspection | `GET /memory/inspect` | `memory_events` | Audit only; live list needs Hindsight |
| F08 | Before/After proof | `POST /memory/before-after-demo` | `content_feedback`, `creator_preferences`, `memory_events` | Preview only; real adaptation needs Gemini/Hindsight |
| F09 | Manual memory tools | `/memory/*` | `memory_events` + fallback reads | Audit/fallback; remote operations need Hindsight |
| F10 | Idea discovery | `/content/ideas*` | `content_ideas`, runs/messages | Preview only |
| F11 | Content generation | `POST /content/generate` | `content_items`, `content_versions`, runs | Preview only |
| F12 | Editing / versions | `/content/{id}*` | `content_items`, `content_versions` | Edit/versions yes; regenerate needs Gemini or preview |
| F13 | Feedback loop | `POST /content/{id}/feedback` | `content_feedback`, `memory_events` | Yes; sync needs Hindsight |
| F14 | Content Library | `/content*` | `content_items`, `content_versions`, `content_feedback` | Yes |
| F15 | Schedule from Library | `POST /calendar` | `content_schedules` | Yes |
| F16 | Smart Calendar | `/calendar*` | `content_schedules` | Yes |
| F17 | Agent Control Center | `/agents*` | runs, messages, usage | Preview only |
| F18 | Video upload/transcribe | `POST /video/upload` | `uploaded_videos`, `video_transcripts`, `usage_records` | Save yes; transcribe needs FFmpeg + Groq |
| F19 | Transcript import | `POST /video/transcript-import` | `uploaded_videos`, `video_transcripts` | Yes |
| F20 | Clip analysis | `POST /video/{id}/analyze` | `video_clips`, runs/messages | Preview only, grounded in real segments |
| F21 | Clip edit/export/download | `/video/clips/*` | `video_clips` | Edit yes; export needs FFmpeg + source file |
| F22 | Growth analytics | `/analytics/overview`, `/analytics/records` | `analytics_records`, content, schedules | Yes |
| F23 | Performance learning | `POST /analytics/learn` | runs/messages, feedback, analytics | Preview only |
| F24 | Demo reset | `POST /demo/reset` | Demo-owned tables | Yes; Hindsight clear best effort |
| F25 | Offline preview mode | Cross-cutting flag | Same as affected feature | Yes, with explicit labels |
| F26 | Usage and health diagnostics | `/health`, `/memory/*status` | Plans, usage, videos, events | Yes; external checks report unavailable |
| F27 | Edge TTS audio narration | `/audio/*` | `generated_audio`, `usage_records` | Partially; synthesis needs Edge TTS network service |
| F28 | Coverr stock search and scene extraction | `/stock-videos/*` | Project clip JSON (no search table) | Search needs Coverr key; scene extraction falls back to keywords |
| F29 | AI Video Producer project and render | `/video-studio/*` | `video_projects`, `generated_audio`, usage | Draft needs no external call; render needs audio, Coverr clip URLs, FFmpeg |
