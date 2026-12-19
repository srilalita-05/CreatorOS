# 5. Complete User Flows

This chapter describes the main journeys a creator can take in CreatorOS AI. Each flow states the starting point, the exact screens and API calls in order, what is saved, what the creator sees at the end, and the important failure branches. The flows use the same feature IDs as Chapter 4 and the same actor names as the diagrams. Flow diagrams are in `documentation/diagrams/` and are collected again in Appendix A.

**Actors used in the flows**

| Actor | Role |
|---|---|
| Visitor | Not signed in; can reach `/auth`, `/health`, and `/demo/info` |
| Creator | Signed-in user of CreatorOS |
| Browser app | React single-page app and its contexts/components |
| API | FastAPI backend, including route handlers, services, and the orchestrator |
| Database | PostgreSQL in Compose, or SQLite by default for local development |
| Gemini | Text-generation service used by agents and section regeneration |
| Hindsight | Persistent memory server; offline status degrades to local fallback |
| Groq Whisper | Audio transcription service used only by the video upload flow |
| FFmpeg | Local media tool used to probe, extract audio, and trim clips |
| Demo user | A special creator row with `is_demo=true` and seeded sample data |

## 5.1 Flow A — Visitor registers, onboards, and sees the dashboard

**Trigger.** A visitor has no account and wants to start using CreatorOS.

```mermaid
sequenceDiagram
    actor V as Visitor
    participant B as Browser app
    participant A as API
    participant D as Database
    participant H as Hindsight
    V->>B: Open /auth and submit Register form
    B->>A: POST /api/v1/auth/register
    A->>D: Check duplicate email, ensure Free plan, insert user
    D-->>A: New user row
    A-->>B: 201 token and user with onboarding_completed false
    B->>B: Save JWT in localStorage
    B->>B: Navigate to /onboarding
    B->>A: GET /api/v1/onboarding with Bearer token
    A-->>B: 404 because profile does not exist yet
    B->>B: Fill wizard defaults and show Step 1
    V->>B: Complete four steps and submit
    B->>A: PUT /api/v1/onboarding
    A->>H: Retain profile fact (best effort)
    H-->>A: Synced or unavailable
    A->>D: Upsert profile, preference, social accounts, set onboarding_completed
    A-->>B: 200 saved profile with memory_sync_status
    B->>A: GET /api/v1/auth/me
    B->>B: Refresh user and navigate to /dashboard
    B->>A: GET /api/v1/dashboard
    A->>H: Health check
    A->>D: Read summary data
    A-->>B: Dashboard payload
```

**Step-by-step.**
1. The visitor opens `/auth`, switches to **Register**, and submits Full Name, Email, and Password.
2. The browser sends `POST /auth/register`; the API validates the fields, checks the email, hashes the password with bcrypt, creates the user on the Free plan, and returns a JWT. The browser saves the token and opens `/onboarding`.
3. The wizard calls `GET /onboarding`. The `404` is expected for a new account. The creator completes Identity & Niche, Voice & Formats, Platforms & Goals, and Guardrails & Handles, then clicks **Save & Activate Creator Memory**.
4. The API validates the 18-field payload, attempts to retain a sanitized profile fact in Hindsight, then upserts `creator_profiles`, `creator_preferences`, and `social_accounts`, and sets `users.onboarding_completed=true`.
5. Even if Hindsight is offline, the database save succeeds. The response carries a truthful `memory_sync_status` note.
6. The browser refreshes `/auth/me`, navigates to `/dashboard`, and loads `GET /dashboard`. The dashboard shows the new profile, no ideas/content yet, zero AI runs, the relevant integration flags, and the plan usage.

**What is saved.** One `users` row, one `creator_profiles` row, one `creator_preferences` row, one `social_accounts` row per selected platform (first is primary), and a `memory_events` row for the retain attempt.

**What the creator sees.** A dashboard with an empty idea/content state, the Creator Voice Profile card, and setup status. Hindsight status says Connected, Server Offline (Local DB Active), or Unconfigured.

**Failure branches.**
- Duplicate email on registration → `409`, alert shown, stay on Register.
- Invalid registration field → `422`; the browser shows the API message.
- Missing required onboarding fields (for example no platforms, empty niche/target audience/creator name) → client check blocks submit; direct API call returns `422`.
- Hindsight offline → profile still saved; note says saved in DB and Hindsight unavailable.
- Token expires during onboarding → API returns `401`; the user must sign in and reopen the profile page.
- User navigates away mid-wizard → the wizard state is in component memory only and is lost.

## 5.2 Flow B — Returning creator signs in, session restores or expires

**Trigger.** A creator with a completed account opens the app again.

**Step-by-step.**
1. On any protected URL, `ProtectedRoute` shows the restore spinner while `AuthContext` reads the token from `localStorage`.
2. If a token exists, the app calls `GET /auth/me`. A `200` restores the user object and the requested page loads.
3. If no token exists, the browser redirects to `/auth`.
4. On `/auth` the creator submits email and password; `POST /auth/login` returns a new JWT with a new `jti`.
5. If `onboarding_completed` is true, the browser navigates to `/dashboard`; otherwise to `/onboarding`.
6. When the creator clicks **Sign Out**, the browser calls `POST /auth/logout`, the API inserts the token `jti` into `revoked_tokens` if not already present, and the browser clears the token and returns to `/auth`.

**Saved data.** `revoked_tokens` gains one row on logout when the write succeeds. Expired rows are pruned during logout.

**Failure branches.**
- Wrong email or password → the same `401 "Invalid email or password."` for both cases; no account-existence leak.
- Inactive account at login → `403`; at `/auth/me` the dependency returns `401`.
- Expired, invalid, or revoked token → `/auth/me` returns `401`, the browser clears localStorage. A later protected API call in an already-open page shows an error toast or error panel but does not always redirect automatically; a reload or route guard redirects to `/auth`.
- Logout network failure → the browser still clears local state; the server token may remain valid until expiry if revocation was not recorded.
- Old token issued before `jti` existed → logout cannot revoke it because no `jti` is present; it remains valid until expiry.
- Rate-limit store resets on server restart, so limits are not durable.

## 5.3 Flow C — Evaluator uses the demo workspace and resets it

**Trigger.** A visitor wants to see populated screens quickly.

**Step-by-step.**
1. On `/auth`, the visitor clicks **Launch Live Hackathon Demo Account**. The page calls `POST /demo/login` with no body.
2. On first use, the backend seeds the demo user, profile, preferences, social accounts, ideas, content and versions, feedback, schedules, four sample analytics records, a transcript-only video with a clip, and one completed agent run/message. On later logins, it reuses the existing demo user as-is.
3. CreatorOS tries to retain an initial demo fact in Hindsight. Failure is non-blocking; the event is logged as unsynced.
4. The browser stores the returned demo token and opens `/dashboard`. `is_demo=true` makes the **Reset Demo** button visible.
5. When the presenter wants a clean state, they click **Reset Demo**. The dashboard calls `POST /demo/reset`.
6. The backend verifies the caller is the demo user, attempts to clear that user's Hindsight bank, deletes the demo user row with cascades, recreates the account and seeded rows, and returns a fresh JWT.
7. The browser replaces its saved token/user and reloads the dashboard.

**What the evaluator sees.** A complete dashboard, two seeded ideas, two content items, upcoming internal schedules, feedback history, labelled sample analytics, a video session with transcript and one clip, and a prior agent trace.

**Failure branches.**
- Demo seeding fails at startup or login (database error) → `500`; the visitor can retry or register.
- Hindsight offline → demo still works; status cards show local fallback; memory page shows audit rows only.
- Non-demo user calls `/demo/reset` → `403`.
- Demo reset when old Hindsight clear fails → local reset continues; old remote bank may remain under the old user ID. The new user gets a new ID and a new bank ID.
- Demo credentials are intentionally public in source and README. Never treat a demo session as private data.

## 5.4 Flow D — Creator proves cross-session memory adaptation and uses manual memory tools

**Trigger.** The creator opens `/memory` to see memory behavior directly.

**Before/After proof.**
1. The page loads `GET /memory/inspect?limit=50`. The banner shows Hindsight connected or offline; the live record list and audit trail load independently.
2. The creator keeps or edits the prompt and feedback in the Before/After panel, chooses the fallback checkbox (default checked on this page), and clicks **Run Live Before & After Proof**.
3. `POST /memory/before-after-demo` runs Session 1 without memory, stores a rating-2 rejected `ContentFeedback` with the directive, changes `preferred_language` to `Telugu-English` when the text mentions Telugu, retains feedback in Hindsight, recalls memories (forcing the feedback text into the list if needed), and runs Session 2 with the recalled memories applied.
4. The page shows the baseline, the adapted output, the explanation, and the Hindsight status note, then refreshes the memory page.

**Manual tools.**
1. **Retain:** submit content/tags in the form → `POST /memory/retain`; remote memory is attempted and an audit row is always stored.
2. **Recall:** submit a query → `POST /memory/recall`; results are tagged `[Hindsight]` or `[Local DB Fallback]`.
3. **Reflect:** submit a synthesis question → `POST /memory/reflect`; Hindsight returns a synthesis and the facts it used.
4. **Invalidate:** click **Invalidate** on a live record → `PATCH /memory/{memory_id}` with `invalidate=true`; the record is marked invalidated in Hindsight and disappears from the valid list on the next refresh; the local audit trail is not changed by this call.
5. **Clear Bank:** click **Clear Bank** → `DELETE /memory/bank`; remote valid memories are cleared and a delete event is logged. Local profile, preferences, and feedback are not deleted, so fallback recall still has material.

**Failure branches.**
- Gemini missing and fallback unchecked in Before/After → `503`; no feedback is stored because the route stops before Session 1 generation.
- Gemini fails mid-flow with fallback off → error status; affects feedback only if failure occurs before feedback storage. Feedback storage occurs after Session 1 generation.
- Hindsight unavailable → Retain returns `200` with `hindsight_synced=false` and `status="unavailable"`; Recall lists local fallback facts and `hindsight_connected=false`; Reflect reports failure; invalidate returns `success=false` in a `200` body; clear reports `hindsight_cleared=false`.
- Validation errors (for example empty content, content over 2,000 characters, query over 500) → `422`.
- The **Clear Bank** button has no confirmation dialog and the memory tools are not rate-limited.

## 5.5 Flow E — Creator discovers ideas and records accept/reject decisions

**Trigger.** The creator opens `/studio` and wants suggestions before writing.

**Step-by-step.**
1. In **Idea Pipeline**, the creator optionally enters a topic focus, chooses platforms, sets fallback, and clicks **Discover Memory-Aware Ideas**.
2. The browser calls `POST /content/ideas/generate`.
3. The orchestrator runs `idea_discovery`: recall, reflect, CreatorIntelligenceAgent, ResearchTrendAgent, ContentStrategyAgent. Existing titles and rejected idea titles are supplied to avoid repetition.
4. The route reads ResearchTrendAgent's `topic_opportunities` and inserts one `ContentIdea` per item with status `suggested`. Empty opportunities produce zero ideas with `200`.
5. The page reloads the latest 40 ideas and renders the cards. The dashboard later shows the latest six.
6. **Accept & Use:** the page sends `PATCH /content/ideas/{id}` with `status="accepted"` and fills the Studio topic input with the idea title. It does not send `idea_id` when content is later generated, so the idea remains `accepted`; `converted` requires an API caller to supply `idea_id` to `/content/generate`.
7. **Reject:** the page sends `PATCH /content/ideas/{id}` with `status="rejected"` and the fixed reason `"Creator prefers fresher or more practical angle"`. The API retains this decision in Hindsight as a `feedback_lesson`. The IDEA_REJECTED path is shown; there is no custom reason input in the current page.

**Saved data.** `content_ideas` rows, one `AgentRun` with four `AgentMessage` rows, memory recall/reflect audit rows, one `UsageRecord` for the run and one for `llm_tokens` if tokens were used, a Hindsight retain for success summaries, and another retain for accept/reject decisions.

**Failure branches.**
- Gemini missing and fallback off → `503`, no ideas saved.
- Upstream Gemini error → mapped status (`401`, `404`, `429`, `502`, or `504`); the failed run remains in history; Studio shows an error toast and no new ideas.
- Preview fallback on → structurally valid ideas are created with `generation_source`-equivalent preview evidence in the run; the card content is generic and must be labelled as preview.
- Another user's idea ID → `404`.
- Idea generation with no opportunities stored → empty list, no error.

## 5.6 Flow F — Creator generates a multi-platform package and adapts it

**Trigger.** The creator has a topic (typed or accepted from an idea) and wants platform-specific drafts.

**Step-by-step.**
1. The creator enters the topic, chooses a primary format, selects one or more platforms, optionally sets language/tone overrides, and clicks **Generate Tailored Content Package**.
2. The browser builds the request and calls `POST /content/generate`. When adaptation is enabled and more than one platform is selected, the workflow is `cross_platform_campaign`; otherwise `script_generation`.
3. The orchestrator recalls memory, runs CreatorIntelligenceAgent, ScriptWriterAgent, PlatformAdaptationAgent (only in `cross_platform_campaign`), and BrandVoiceAgent, saves every handoff, sets the run status, retains a summary, and records usage.
4. The route raises an error if the run status is `failed`. Otherwise it creates the script `ContentItem` for the first platform and one item per adaptation package, each with version 1.
5. The page reloads the item list, selects the newest items, shows a tab per item, the **Memory Used** badge, and the pipeline graph. It opens the editor for the selected tab.
6. The creator reviews the hook, body, CTA, and hashtags; edits and saves or regenerates sections (Flow G); captures feedback (Flow H); or moves the result to the Library.

**Expected tabs.** With three selected platforms and adaptation on, the response normally yields four items: one script item for the first platform plus one package per platform, so the first platform appears twice (once as the core script, once as its platform package). With one platform or adaptation off, one script item is saved. The AI Studio's tabs therefore show the core script separately from the adapted package when more than one platform is selected.

**Saved data.** `content_items` rows, one `content_versions` v1 row per item, one `agent_runs` row with ordered messages, `usage_records` rows, memory audit rows, and a Hindsight summary retain when available.

**Failure branches.**
- No topic or no platform selected → the page blocks submit; API returns `422` for invalid payload.
- Gemini missing and fallback off → `503`, no content saved; the failed run persists with `error_status_code=503`.
- Gemini key rejected → `401`; model unavailable → `404`; quota → `429`; timeout → `504`; malformed JSON/schema → `502`.
- BrandVoiceAgent returns `approved=false` → run status `needs_review`, but `/content/generate` returns `200` and items are saved. Studio shows the trace; the user must review before approving.
- Fallback on and Gemini fails → items saved with preview labels; `brand_voice` and outputs are structural placeholders; no tokens consumed.

## 5.7 Flow G — Creator edits, regenerates a section, and approves content

**Trigger.** The creator has a generated draft open in the Studio editor and wants to improve it.

**Step-by-step — manual edit and approval.**
1. The creator changes the title, hook, body, CTA, or hashtags in the editor.
2. **Save Draft Version** calls `PATCH /content/{item_id}` with the fields and `status: "draft"`; **Approve Content** sends `status: "approved"`.
3. The API checks ownership, applies supplied fields, reads the highest existing version number, and inserts the next `ContentVersion` (`created_by_agent="user"`). A status-only approval still creates a version snapshot.
4. The page refreshes the selected item and shows a toast; the new version is visible from Library detail.

**Step-by-step — section regeneration.**
1. The creator clicks **Regenerate Hook**, **Regenerate Body**, **Regenerate CTA**, or **Regenerate Hashtags**.
2. The browser calls `POST /content/{item_id}/regenerate-section` with the section name, the fixed instruction `"Make this sharper, more conversational, and aligned with my recalled creator preferences"`, and the current fallback setting.
3. The route recalls memories (low budget), calls Gemini directly for the selected section unless the key is missing and fallback is allowed, and replaces only that field. If Gemini is absent and fallback is off, it returns `503` before any change. If Gemini is configured but fails, it returns the mapped Gemini error even when fallback is on.
4. It inserts a new version with `created_by_agent="ScriptWriterAgent"` and the summary `Regenerated {section}: {instruction}`.
5. The page reloads items/history and updates the editor. No new `AgentRun` is created and token usage for this direct Gemini call is not recorded in `usage_records`.

**Saved data.** One `content_versions` row per save or regenerate; the `content_items` row holds the latest field values and `updated_at`. Library detail shows v1, v2, v3… newest first with agent names and change summaries.

**Failure branches.**
- Save with empty title (when title is sent shorter than 2 characters) → `422`; no version created.
- Save another user's item → `404`.
- Regenerate with Gemini missing and fallback off → `503`; the item and version list stay unchanged.
- Regenerate upstream errors → mapped `401/404/429/502/504`; no field change.
- Regenerate with a missing Gemini key and fallback on → a bracketed placeholder section is saved as a new version; the UI does not label it as preview inside the field, so inspect the text before approval. If a Gemini key is configured but the call fails, the route raises the error and does not fall back.
- `status: "published_verified"` is rejected by the update schema (`422`); only draft, approved, and archived are accepted via this route.

## 5.8 Flow H — Creator gives feedback and sees it influence a later generation

**Trigger.** The creator has reviewed a generated item and wants the system to learn.

**Step-by-step.**
1. On the Studio item editor, the creator opens **Teach Your Creator Agent**, chooses 1–5 stars, a verdict (`accepted`, `edited`, or `rejected`), optional "what worked well", optional "what should improve", and a memory directive.
2. Clicking **Save Feedback & Retain in Hindsight** calls `POST /content/{item_id}/feedback`.
3. The API builds the lesson text (directive, improvement, keep-doing parts or a rating fallback), inserts `content_feedback`, commits, then tries to retain the lesson in Hindsight with `memory_kind="feedback_lesson"` and tags `feedback`, verdict, platform.
4. The API updates `retained_in_memory` to actual Hindsight sync result and sets `memory_status_note`; it returns the feedback row. The browser shows a toast: synced to Hindsight, or saved locally with the reason.
5. On the next generation for that user, the orchestrator calls recall. If Hindsight returns the feedback lesson, it is included under `feedback_lessons` in the prompt. If Hindsight is offline, the local fallback loads the last four `ContentFeedback` rows ordered by `created_at` descending, with the platform, verdict, rating, lesson, and improvement notes.
6. The ScriptWriter prompt includes the memory summary; the new draft reflects the guidance when the model follows it. The result is probabilistic, not a deterministic guarantee.

**Saved data.** One `content_feedback` row, one `memory_events` row for the retain attempt, and a new generation run when the creator generates again.

**Failure branches.**
- Rating outside 1–5 or invalid verdict → `422`; nothing saved.
- Item not owned or missing → `404`.
- Hindsight offline → feedback saved with `retained_in_memory=false`; fallback still uses the latest four feedback rows. When more than four feedback rows exist and Hindsight stays offline, older lessons fall out of fallback recall.
- All text fields empty → feedback still saves using the rating fallback lesson.
- Feedback endpoint has no rate limit and no AI call; repeated clicks create duplicate feedback rows and duplicate Hindsight memories.

## 5.9 Flow I — Library search, approval, scheduling, and calendar management

**Trigger.** The creator wants to organise drafts and plan an internal posting order.

**Step-by-step.**
1. Open `/library`. The page calls `GET /content` and shows cards with platform, format, status, title, body excerpt, memory badge, and optional duplicate/reuse notes.
2. Typing in search or changing Platform/Status calls `GET /content?q=...&platform=...&status=...` automatically. Matching uses case-insensitive partial platform, exact status, and title/body/topic search; results are ordered by last update, up to 100.
3. **Versions & Detail** or clicking the title calls `GET /content/{id}` and shows the body, versions (newest first), and feedback list.
4. **Approve** or **Archive** calls `PATCH /content/{id}` with the new status; a new version snapshot is created. **Delete** calls `DELETE /content/{id}`; versions and feedback cascade-delete, and schedules/analytics references become null.
5. **Schedule** calls `POST /calendar` with the item ID, title, platform, `scheduled_for = now + 24h`, status `scheduled_internal`, and a note. On success the browser navigates to `/calendar`.
6. On the calendar, the entry appears if its time is at or before `now + 7 days` (Weekly) or `now + 30 days` (Monthly). The filter has no lower bound, so entries in the past are also shown. The creator can add manual entries, shift an entry by one day using `PATCH /calendar/{id}`, or delete it.
7. All calendar statuses are internal planning states. The page banner states that no external social platform publishing is connected.

**Saved data.** Updated `content_items`, `content_versions`, `content_schedules`; deletions cascade as described. Duplicate warnings are computed only among the items returned by the current filtered Library request.

**Failure branches.**
- Search request failure → toast; the previous list stays or becomes empty depending on state.
- Duplicate title warning → non-blocking; approval and schedule still work.
- Delete has no confirmation dialog and no undo.
- Scheduling twice creates two entries; moving an entry outside the visible horizon makes it disappear from the page while it remains in the API data.
- Setting `scheduled_for` to the past is allowed by the API; the page keeps showing it because there is no lower-bound filter. Entries scheduled beyond the current 7-day or 30-day horizon are hidden until the view or date changes.
- External statuses (`submitted_external`, `published_verified`) sent directly to calendar create/update → `400`.

## 5.10 Flow J — Creator uploads media, extracts audio, and transcribes with Groq Whisper

**Trigger.** The creator has a local video or audio recording and wants a timestamped transcript.

**Step-by-step.**
1. Open `/video` and select the **Repurpose Video** tab (the page defaults to **AI Video Producer**). The Repurpose tab calls `GET /video/capabilities`, which reports `ffmpeg_available`, `groq_whisper_configured`, `whisper_model`, `max_upload_mb`, and `transcript_workflow_available`.
2. The creator enters an optional title, selects a supported file, and clicks **Upload & Process**. The browser sends multipart to `POST /video/upload` with upload progress.
3. The API reads the file in chunks, enforcing the size limit, validates extension, MIME, and non-empty content, stores a UUID-named file in the upload directory, probes duration with ffprobe if available, and creates the `UploadedVideo` row.
4. The service extracts an MP3 when needed, or reuses uploaded MP3/WAV/M4A. If FFmpeg is missing, status is `unavailable_ffmpeg`. If an audio file exists and `GROQ_API_KEY` is empty, status stays `uploaded` with a note.
5. With a key and audio, the API requests Groq Whisper transcription with timestamps and saves `VideoTranscript` segments. Status becomes `transcript_ready` and notes describe the pipeline. If Whisper fails, status becomes `failed` and the failure is stored in notes; the HTTP response is still `201` with that failed status.
6. The page reloads videos and shows the selected session with transcript segments and an upload note. The creator then continues with clip analysis (Flow K).

**Saved data.** File on disk under the upload directory; `uploaded_videos` row; optional `video_transcripts` row; one `usage_records` row with `action_type="video_process"`, `units=1`.

**Failure branches.**
- Wrong extension, wrong MIME, or empty file → `400`; file not stored.
- File larger than the configured limit (100 MB default) → `413`; the server has still buffered data up to the limit before rejecting, so memory use grows with file size.
- Upload route is not rate-limited.
- FFmpeg installed but extraction fails → the service can report `unavailable_ffmpeg` with a generic message; the page suggests transcript import.
- Groq key present but invalid or unavailable → `failed` status is stored and displayed in the notes; the UI does not automatically fall back to manual import.
- The upload directory must be writable; storage errors surface as `500`.

## 5.11 Flow K — Transcript import, clip analysis, timeline edit, export, and download

**Trigger.** The creator has a timestamped transcript (typed or supplied after Flow J).

**Step-by-step — import and analysis.**
1. In **Import Timestamped Transcript**, the creator enters a title and lines formatted `start|end|text`, then clicks **Create Timestamped Session**.
2. The page parses valid lines (numeric start/end with `end > start`) and calls `POST /video/transcript-import`. The API validates every segment, stores an `UploadedVideo` with no media file, stores the `VideoTranscript`, and returns the session.
3. With the session selected, the creator clicks **Identify Clip Opportunities** (fallback checkbox at the top as needed). The browser calls `POST /video/{video_id}/analyze`.
4. The orchestrator runs `video_repurposing`: CreatorIntelligenceAgent → VideoIntelligenceAgent → BrandVoiceAgent. The transcript is wrapped as untrusted data. The agent output is clamped to the real transcript time range and grounded. The route replaces old clips with new `VideoClip` rows and sets `transcript_excerpt` from overlapping segments.
5. The page shows the clips with title, reason, hook, excerpt, timeline bar, and edit inputs.

**Step-by-step — edit, export, download.**
6. The creator changes Start/End (or title/hook/caption/platform) and clicks **Save Bounds**. `PATCH /video/clips/{id}` validates `end > start` and `end <= duration + 0.5` when duration is known, rounds to two decimals, recalculates the excerpt, and clears any prior export path. The clip status returns to `suggested`.
7. Clicking **Trim Clip** calls `POST /video/clips/{id}/export`. On success the server runs FFmpeg with argument lists and a 120-second timeout, checks the output file exists and is non-empty, stores the path, sets `export_status="ready_for_download"`, and returns the clip. On failure it marks `failed` or `ffmpeg_unavailable`, commits, and returns `422` with the reason. The page toast shows the result.
8. When `download_ready` is true, the **Download** button appears. Clicking it fetches `GET /video/clips/{id}/download` with the Bearer header into a Blob and triggers a browser download of `creatoros_clip_{id}.mp4`.

**Failure branches.**
- Transcript import with any invalid segment at the API → `400`; invalid lines typed in the UI are silently skipped before sending, so the UI may submit only some of the lines the user typed.
- Analyze without a transcript → `400`. Another user's video → `404`.
- Analyze with Gemini missing and fallback off → `503`; existing clips are not deleted. Preview fallback produces up to three transcript-grounded clips.
- Bounds `end <= start` or beyond duration → `400`; the edit is not saved.
- Export on a transcript-only session (no source file) → `422` even when FFmpeg is installed, because `file_path` is empty. Export without FFmpeg → `422` and status `ffmpeg_unavailable`.
- Download before export ready → `409`; exported file removed from disk → `404`.
- Re-analyzing deletes old clip rows; exported files remain on disk but lose their database references.
- FFmpeg export was **not** executed successfully on the documentation host because FFmpeg is not available there; the API tests cover the error and gate paths.

## 5.12 Flow L — Creator logs real performance and runs the Performance Learning Agent

**Trigger.** The creator has real post numbers or wants learning recommendations.

**Step-by-step.**
1. Open `/analytics`; the page calls `GET /analytics/overview`.
2. The page shows the integrity banner, KPI cards (creators, approved, scheduled, verified published), total engagement, the trend area chart, platform distribution, and feedback history.
3. The creator fills **Log Real Post Performance**: Platform, Format, Views, Likes, Saves, then clicks **Save Real Metric**. The browser calls `POST /analytics/records`; the API inserts a record with `is_sample_demo=false` and returns `201`. The page reloads.
4. The integrity label changes depending on whether real and/or sample records exist. Totals include both real and sample records, and the label says so.
5. To get learning, the creator clicks **Run Performance Learning Agent** (with fallback setting). The browser calls `POST /analytics/learn` with a fixed question.
6. The orchestrator recalls memory, reflects for `performance_learning`, runs PerformanceLearningAgent and ContentStrategyAgent with the latest 10 feedback and 15 analytics rows, and retains the durable lesson. The route returns `learning_insights`, `updated_strategy`, and `agent_run`; the page shows only the learning insights panel.
7. Future memory-aware generations can recall the durable lesson.

**Failure branches.**
- Negative counts or CTR outside 0–100 → `422`; record not saved.
- `content_item_id` not owned or missing → `404`.
- Logging mock data with `is_sample_demo=true` is not exposed through the UI or `CreateAnalyticsRecordRequest`; sample flags are set only by the demo seeder.
- "Verified published" stays 0 unless data is edited outside the normal routes, because no route sets `published_verified` and content update rejects it.
- Performance Learning with Gemini missing and fallback off → `503`; with fallback on, preview insights are produced from available feedback/sample status and are caveated.
- `updated_strategy` and the agent trace are returned by the API but are not rendered on the analytics page.
- If no analytics or feedback exist, the agent still runs but its caveat says the conclusion is limited; it should not be treated as causal proof.

## 5.13 Flow M — Creator makes narration, finds stock clips, and assembles a final video

**Trigger.** The creator wants a finished narrated stock-footage video from an existing script, without recording or editing manually.

![Audio, stock footage, and video assembly pipeline](diagrams/d13_media_production.png)

*Figure 5-1. Edge TTS narration, Coverr stock search, and AI Video Producer assembly. Diagram source: Appendix A, D13.*

**Step-by-step.**
1. In Studio, the creator has an active draft (hook, body, CTA). The compact **Edge TTS Voiceover Studio** panel loads voices from `GET /audio/voices` (title and saved-audio selector are hidden in compact mode) and uses the draft title as the audio label. The creator picks a locale/voice and a speech speed (`-30%` to `+40%` slider, step 5) and clicks **Generate Audio (MP3)**. `POST /audio/generate` streams MP3 from Microsoft Edge TTS to `AUDIO_EXPORT_DIR`, creates a `generated_audio` row with status `ready`, adds a `tts_audio` usage row (voice as `model_name`, chars and duration metadata), and returns the record. The panel fetches `/audio/{id}/file` with its Bearer token to show an audio preview.
2. The creator clicks **Produce Video with Stock Footage** in Studio. The browser opens `/video?contentId={item.id}&tab=producer`. `VideoProducerStudio` loads `/video-studio/capabilities`, `/content`, `/audio`, and `/video-studio/projects`. If an existing project has that `content_item_id`, it is loaded; otherwise it prefills project title `{title} (Video)`, script text from hook/body/CTA, aspect ratio `16:9` for YouTube or `9:16` otherwise, and selects the newest saved narration linked to that content item in the editor. Opening this prefill does not create a project or attach audio until a save, audio, clip, or render action calls `persistProject`.
3. The creator clicks **Suggest Scenes from Script**. `POST /stock-videos/extract-scenes` splits the script and asks Gemini for 2–4 word Coverr search queries when Gemini is configured; on any Gemini error it returns local keyword queries with `extraction_source="keyword_extractor"`. The first query fills the search box if it is empty, and each scene suggestion button runs that query immediately.
4. The creator clicks **Search Footage**. `GET /stock-videos/search` requires `COVERR_API_KEY` (sent in the `x-api-key` header), calls `https://api.coverr.co/videos` with a zero-based page and `page_size` raised up to 3× (capped at 100) when square/duration filtering is active, filters square/duration results locally while portrait/landscape use server filters plus local re-checks, caches the normalized response for one hour by default, and returns clip metadata with `Videos by Coverr` attribution and resolution labels. The browser displays Coverr/CDN-hosted preview media; the UI shows a **Video Credits** panel and links to Coverr. Selecting a clip toggles it into local state (clicking it again removes it); if a project is already active the change saves immediately via `PATCH /video-studio/projects/{id}`, otherwise it saves on the next persist action. Up to 15 clips can be selected, reordered, replaced, or removed.
5. Generating audio or choosing a saved narration in the Producer calls `persistProject({audioId})`, which creates the project if needed or updates it with `audio_id` and the current selected clips. Clips are validated as HTTPS Coverr hosts from the initial allowlist (`coverr.co`, `cdn.coverr.co`, `storage.coverr.co`), attribution defaults are added only if missing (Coverr search clips already have `Videos by Coverr`), and the deduplicated attribution summary is stored.
6. The creator chooses aspect ratio and transition, then clicks **Generate Final Video**. The page first checks locally that audio and at least one clip are selected, saves the project, and calls `POST /video-studio/projects/{id}/render` (rate-limited bucket `media_render`, 30/min default). The API re-checks FFmpeg, audio readiness/existence, and clips, sets status `queued` at 5%, starts an in-process asyncio background task, and returns `202`.
7. The page polls `GET /video-studio/projects/{id}` every 1.2 seconds while status is `queued`, `downloading_clips`, or `rendering`. The background task downloads each Coverr clip to a temporary directory with HTTPS host allowlist, DNS/SSRF checks, redirect limits (including Google storage CDN redirects), content-type check, and an 80 MB cap; sends the non-fatal Coverr download telemetry ping; probes duration/resolution; computes a timeline that trims proportionally or loops clips to match narration duration; applies optional crossfade when segments are long enough; scales/crops to the target dimensions at 30 fps; renders with FFmpeg libx264/AAC (240-second timeout); moves `project_{uuid}.mp4` into `VIDEO_EXPORT_DIR`; marks `completed` at 100%; and records a `video_assembly` usage row.
8. When `output_ready` is true, the page fetches `/video-studio/projects/{id}/file` as a blob URL for the HTML video player. **Download Final MP4** fetches `/video-studio/projects/{id}/file?download=true`. The collapsible **Video Credits** panel shows per-source credits and a `Videos by Coverr` attribution link.

**Saved data.** One `generated_audio` row per narration and MP3 in `processed_clips/audio`; one `video_projects` row with clip JSON and attribution; one final MP4 in `processed_clips/assembled`; `usage_records` rows `tts_audio`, optional `tts_audio_regen`, and `video_assembly`. Temporary downloaded stock clips are deleted after assembly.

**Failure branches.**
- Edge TTS network failure → `502` or `504`; no audio row created/updated; user can retry or change voice/text. Empty text or invalid rate/voice → `400`.
- No `COVERR_API_KEY` → search returns `503`; the user cannot add clips through the UI. Coverr auth/upstream/invalid payload error → `502`; Coverr rate limit or own limiter → `429`; timeout → `504`; connection failure → `503`; unknown provider → `400`.
- Gemini scene extraction failure → does not fail the request; keyword scene suggestions are returned and the response reports that source.
- Clip URL fails HTTPS/Coverr host validation on project save → `400`; >15 clips → `422`.
- Render attempted without FFmpeg → `422`; without ready existing audio or selected clips → `400`; while already rendering → `409`. Edit/delete during rendering → `409`.
- Background render failure (download block, SSRF/DNS rejection, size cap, invalid video stream, or FFmpeg error) → HTTP was already `202`; the project becomes `failed` with progress reset and `error_message` preserved. The frontend shows the error toast/message and keeps selections for retry.
- Backend restart during render → the in-process task is lost and the row can stay in an active status, which also blocks edit/render/delete with `409`; there is no recovery job or cancel endpoint. Manual database correction or waiting is required.
- Project delete via API is blocked with `409` while rendering; audio delete is **not** blocked during a render and can remove the MP3 during an active task. The current UI has no delete controls for audio or projects, no project cancel button, and no audio pitch control (API accepts pitch; UI always sends `+0Hz`).

## 5.14 Cross-flow failure and recovery matrix

| Failure point | HTTP status | User sees | State after failure | Recovery |
|---|---|---|---|---|
| Validation error (missing/short field) | `422` | API detail message or toast | No change | Correct the field and resubmit |
| Missing or invalid JWT | `401` | Error message or redirect on reload | Request rejected | Sign in again |
| Revoked JWT | `401` | Error message or redirect | Request rejected | Sign in again |
| Demo reset by non-demo user | `403` | Error toast | No change | Use a normal creator account page |
| Owned resource missing or other user's ID | `404` | Not found message | No change | Refresh lists; use own IDs |
| Duplicate email on register | `409` | Alert + toast | No account created | Sign in or use another email |
| Upload too large / wrong type | `413` / `400` | Toast | No video row or file saved | Choose a supported file within limit |
| Clip download before export | `409` | Toast | No download | Export first |
| FFmpeg export unavailable | `422` | Error toast with reason | Clip marked failed or ffmpeg unavailable | Install FFmpeg / use a video with source file |
| Gemini key missing and fallback off | `503` | Error mention of configuration | Failed agent run saved; no partial items in content routes | Configure key or enable preview fallback |
| Gemini rejection | `401` or `502` mapped | Error message | Failed run saved | Fix key/model or retry |
| Gemini quota | `429` | Error message | Failed run saved | Wait/use fallback or quota |
| Gemini timeout | `504` | Error message | Failed run saved | Retry or fallback |
| Own rate limit exceeded | `429` | Error message | Request rejected | Wait for the 60-second window |
| Hindsight offline (memory endpoints) | Mostly `200` with flags, or `502/503` for health/status where applicable | Offline banner, fallback tags, status note | Local changes still saved where designed | Start Hindsight or use local fallback |
| Groq transcription failure | Upload `201` with `processing_status="failed"` | Notes on video card | Video and failure note saved | Check Groq key or import transcript |
| Database unavailable | `500` or degraded health | Error panel or toast | Request rejected | Fix database and retry |
| Network/API offline in browser | No HTTP response | Toast or inline error panel | Local UI state only | Retry when API is reachable |
| Edge TTS unavailable/timeout | `502` / `504` | Toast with error | No ready audio created/updated | Retry later, edit text/voice, or check outbound network |
| Coverr key missing | `503` | Toast on search | No results returned | Set `COVERR_API_KEY` and retry search |
| Coverr rate limit or own media limit | `429` | Toast | Search/extract rejected; no data change | Wait for retry window or lower request rate |
| Video render requested without FFmpeg/audio/clips | `422` / `400` | Toast | Project stays previous state | Install FFmpeg, attach ready audio, select clips |
| Video background render fails | Render was `202`; project status `failed` | Failure toast/message with preserved selections | Project marked failed, no output_ready | Fix cause and start render again |
| Backend restarts during render | None (polling stops/fails) | UI remains active or polling errors ignored | Row may remain `queued`/`rendering`; blocks edit/render/delete | Operator cleanup needed; no durable queue |

**General recovery notes.** There are no background retry queues, no offline sync, and no automatic token refresh. A failed request is not replayed automatically. Rate-limit counters are stored in each backend process's memory and are lost on restart. When the backend is behind nginx in Compose, the rate limiter keys on the client address it sees, so all users can share one bucket; limits are best treated as a development safeguard, not a security control.

