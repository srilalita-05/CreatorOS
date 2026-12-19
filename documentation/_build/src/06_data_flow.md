# 7. Data Flow Diagrams and Data Movement

This chapter explains how data moves through CreatorOS AI from entry to storage and reuse. It covers the end-to-end data lifecycle, memory movement, the content learning loop, the video pipeline, analytics flow, and data retention. It distinguishes clearly between data that is authoritative in the CreatorOS relational database and data that is held by external services.

## 7.1 End-to-end data lifecycle

![End-to-end user journey](diagrams/d02_user_journey.png)

*Figure 7-1. The creator's end-to-end journey and the state that each stage leaves behind. Diagram source: Appendix A, D02.*

| Stage | Data entering | Authoritative storage in CreatorOS | External copies and notes |
|---|---|---|---|
| Account | Email, name, password | `users` with bcrypt hash; plan link | Password never sent externally; JWT returned to browser |
| Session | Email/password or Bearer token | `revoked_tokens` on logout only | JWT stored in browser `localStorage` |
| Onboarding | 18 profile/preference/handle fields | `creator_profiles`, `creator_preferences`, `social_accounts`; onboarding flag on `users` | A profile summary is retained in Hindsight as Memory and may be included in agent prompts |
| Ideas | Topic focus, platforms, memory | `content_ideas`; run and message rows | Ideas and rejected titles may be retained in Hindsight; rejected titles are also read directly from the DB at generation time |
| Generation | Topic, platforms, format, overrides, idea ID | `content_items`, `content_versions`, `agent_runs`, `agent_messages`, `usage_records` | Prompts with profile and recalled memory go to Gemini; a work summary may be retained in Hindsight |
| Review | Edits, regenerated sections, approval status | Updated `content_items` plus new `content_versions` | Regeneration sends current section and memory to Gemini; no token record is created for this direct call |
| Feedback | Rating, verdict, notes, directive | `content_feedback` | Lesson retained in Hindsight when available; local fallback reads last four feedback rows |
| Planning | Schedule entry or Library quick-schedule | `content_schedules` | No external social platform receives data |
| Video | Uploaded media or typed transcript | File on disk plus `uploaded_videos`, `video_transcripts`, `video_clips`, `usage_records` | Audio goes to Groq Whisper when configured; transcript segments go to Gemini; a work summary may be retained in Hindsight; exported MP4 stays on disk |
| Analytics | Manually logged post counts or demo sample rows | `analytics_records` | Latest rows and feedback are included in Performance Learning prompts; durable lesson is retained in Hindsight |
| Memory | Profile facts, feedback, decisions, summaries, manual entries | `memory_events` local audit only | The memory content itself lives in Hindsight under per-user banks; local fallback reads relational data |

## 7.2 Request data flow pattern

The standard request path is shown in Figure 6-3 (D10). Data movement follows this pattern:

1. **Browser state → JSON request.** React form state is collected into a JSON body or `FormData`; Axios adds the Bearer token.
2. **Transport boundary.** nginx (Compose) or direct CORS (development) forwards to FastAPI. FastAPI/Pydantic validates and coerces types; invalid data becomes `422` before any database or AI call.
3. **Identity and ownership.** The JWT resolves the `User`; the route uses `user.id` in every create/filter call. Resource IDs owned by another user yield `404`.
4. **Service/orchestrator computation.** Data is combined from the database (profile, preferences, recent feedback, analytics, prior content titles), Hindsight recall/reflect, and user input.
5. **External call boundary.** Gemini receives prompt text built by an agent or direct route helper; Groq receives an audio file path/stream; Hindsight receives retained text. Inputs are sanitized (credentials redacted where the memory service scrubs them).
6. **Persistence boundary.** Validated outputs are stored in relational rows; a failed run message is stored with error status; external calls that fail do not erase earlier committed steps.
7. **Response.** The route serializes Pydantic response models. The browser replaces or merges local component state and may trigger a refresh request.

There is no hidden browser-to-database, browser-to-Gemini, browser-to-Groq, browser-to-Hindsight, or browser-to-FFmpeg path. There is also no server push: pages poll only when the user acts (open page, click refresh, save, or generate).

## 7.3 Persistent memory data flow

![Content learning loop](diagrams/d05_content_learning_loop.png)

*Figure 7-2. Memory-aware content generation and feedback learning loop. Diagram source: Appendix A, D05.*

**Bank addressing.** Each user's memory bank ID is derived from configuration prefix and user ID: `{HINDSIGHT_BANK_ID_PREFIX}_user_{user_id}`, for example `creatoros_user_12`. A demo reset deletes and recreates the user, so it produces a new user ID and bank ID.

**What gets written to Hindsight (when connected).**
- Onboarding profile fact (F05).
- Before/After demonstration feedback (F08).
- Manual retained preferences (F09).
- Idea accept/reject decisions (F10), with rejected ideas stored as `feedback_lesson`.
- Successful orchestrator summaries: Performance Learning durable lesson, otherwise ScriptWriter work summary, otherwise top two Research Trend titles (F11, F17, F20, F23).
- Content feedback lessons (F13).
- Initial demo profile fact (F03/F24).

**What gets read.** The orchestrator recalls with the query `"{workflow_type}: {request_text} | language, tone, audience, avoided topics, feedback"` and `budget="mid"`. Idea discovery, performance learning, and full pipeline also reflect with a fixed style/hook/topic question. Before/After calls recall and forces the just-stored feedback into its prompt list if recall did not return it. Section regeneration recalls with a low budget. None of these reads change the database.

**Local fallback behavior.** When Hindsight is unconfigured or unreachable:
- Recall builds text facts from the saved `CreatorProfile`, avoided topics in `CreatorPreference`, and the latest four `ContentFeedback` rows (platform, verdict, rating, lesson, improvement notes).
- Agents still run with this `relational_fallback_facts` list as `recalled_memories`.
- Retain is logged as unsynced in `memory_events`; the original business data (feedback, idea decision, onboarding profile) still exists in the database and remains usable by fallback recall.
- Reflect returns no synthesis. The orchestrator records the Hindsight failure and continues without reflection text.
- Clear Bank clears remote valid memories only; local fallback data remains.

**Audit flow.** `memory_events` records local audit facts: user ID, operation (`retain`, `recall`, `reflect`, `curate`/`invalidate`, `delete`), bank ID, content kind, summary, context, `hindsight_synced`, and timestamp. The Memory page reads this table directly. Audit events are not a copy of all Hindsight state, and some operations (such as unconfigured reflect) write no event.

**Prompt use and privacy.** Recalled memory, creator profile fields, feedback, existing/rejected titles, and (for performance learning) analytics and feedback lists are inserted into Gemini prompts. Hindsight may receive creator facts and lessons. Operators must treat Gemini, Hindsight, and Groq as third-party processors and review their data policies before production use (Chapter 12).

## 7.4 Content generation, storage, and learning flow

1. **Inputs.** Topic or accepted idea title, selected platforms, primary format, optional language/tone overrides, optional `idea_id`, fallback flag.
2. **Context assembly.** The orchestrator reads profile and preferences, recalls memory, optionally reflects, and collects the latest 12 content titles plus up to 10 rejected idea titles.
3. **Agent handoffs.** Each agent's structured JSON output is saved in `agent_messages.structured_output` and passed as `prior_handoffs` to later agents. The final `final_output_json` stores outputs keyed by agent name.
4. **Item materialization.** `/content/generate` maps agent output to rows: a core script item and, for multi-platform campaigns, platform package items. Every item gets a v1 `ContentVersion` whose snapshot matches the initial fields. If an owned `idea_id` was supplied, the idea becomes `converted`.
5. **Editing and versioning.** Manual updates overwrite the current fields, then append a new immutable version row with the next version number. Regeneration updates one field and appends a version. Versions are never deleted except by cascade when the parent item is deleted.
6. **Feedback and memory.** Feedback is stored and retained. Future recall pulls it from Hindsight or the last-four local fallback and injects it into generation and section regeneration prompts. The effect on output is probabilistic, not enforced by code.
7. **Reuse surfaces.** The Library reads items and computes duplicate warnings within the current filtered result. Scheduling adds a calendar row pointing to the item. Analytics logging may point to the item. Performance Learning reads feedback and analytics and writes a durable lesson back to Hindsight.
8. **Deletion behavior.** Deleting a `ContentItem` cascades its versions and feedback. The `content_item_id` values in `content_schedules` and `analytics_records` are set to `NULL` by the foreign-key rule, so the schedule and metric rows remain. Hindsight memories derived from that item are not deleted.

## 7.5 Video data flow

![Video pipeline](diagrams/d07_video_pipeline.png)

*Figure 7-3. Upload, audio extraction, transcription, clip analysis, editing, export, and download. Diagram source: Appendix A, D07.*

**Path 1 — Upload.**
1. Browser sends multipart bytes to `POST /video/upload`.
2. FastAPI reads chunks into a Python list up to `MAX_UPLOAD_MB`; exceeding the limit returns `413` before saving.
3. After extension/MIME/size validation, the service writes the bytes to `UPLOAD_DIR/{uuid}.{ext}` and creates `UploadedVideo` metadata.
4. FFprobe reads duration when available. FFmpeg extracts a mono MP3 for video containers or the service reuses MP3/WAV/M4A input.
5. Groq Whisper reads the audio file and returns text and timestamped segments. Segments are stored as JSON in `video_transcripts.segments_json`; full text is stored alongside.
6. No transcript, audio, or video bytes are stored in the database. The database holds file paths and metadata only.

**Path 2 — Transcript import.**
1. Browser parses `start|end|text` lines and sends JSON segments.
2. Backend validates and stores a transcript row plus an `UploadedVideo` row with an empty `file_path` and filename `transcript_import.json`. No media file is written.

**Path 3 — Clip analysis.**
1. Browser sends `POST /video/{id}/analyze`. Backend reads `segments_json`, wraps segments as delimited untrusted input, and runs the orchestrator.
2. Video Intelligence Agent returns clip suggestions with title, start/end, reason, hook, caption, platform. The agent clamps times to the min/max segment bounds and enforces a minimum 0.5-second duration.
3. Backend deletes old `video_clips` rows for the video and inserts new rows. The server computes `transcript_excerpt` from overlapping segments; it does not trust the model's excerpt text.
4. Each clip is independent of the transcript row except through the video relationship.

**Path 4 — Edit, export, download.**
1. Bounds edits are validated against the video duration (when known) and stored in `video_clips`; start/end are rounded to two decimals; excerpt is recalculated; export fields are cleared.
2. Export invokes FFmpeg on the video's `file_path` and writes an MP4 to `CLIP_EXPORT_DIR`. The clip row stores the output path and status.
3. Download streams the file from disk after checking ownership, export status, and existence. The path itself is never sent to the client.

**Data exposure and gaps.**
- Uploaded media and exported clips are not encrypted by the application on disk; protection depends on host/volume permissions.
- There is no delete endpoint for uploaded videos, transcripts, clips, or uploaded files. Disk cleanup is manual.
- There is no retention policy for uploads. The Compose volumes persist until removed.
- A re-analysis removes old clip rows but does not delete old exported files on disk.
- Upload buffering can hold up to the size limit in process memory before writing, which is a memory-exhaustion risk with concurrent large uploads.

## 7.6 Analytics, feedback, and performance learning data flow

1. **Sources.** Real metrics come from manual `POST /analytics/records`. Demo metrics come only from demo seeding with `is_sample_demo=true`. Content-derived counts come from `content_items` and `content_schedules`.
2. **Overview aggregation.** The overview query loads all records for the user (no pagination), all content and schedules, and feedback ordered by creation. It computes totals over all records and splits counts by sample flag; the data label states which mix exists.
3. **Chart inputs.** `performance_trends` supplies per-record date, platform, views, and saves to the Recharts area chart; `platform_distribution` sums content item counts by platform for the bar chart.
4. **Learning trigger.** `POST /analytics/learn` runs a workflow with the last 10 feedback rows and last 15 analytics rows. Each analytics row includes `is_sample_demo`, so the agent can state the caveat honestly. The workflow's durable lesson is retained in Hindsight.
5. **No automatic sync.** CreatorOS does not call any social platform analytics API. Counts exist only when a user, test, or demo seeder writes them.
6. **UI behavior.** The Analytics page displays the integrity banner, totals, charts, insight panel, and feedback history. It does not display `updated_strategy` or run trace from the performance-learning response.

## 7.7 Data classification and retention summary

| Data class | Examples | Where stored | Retention and deletion in current code |
|---|---|---|---|
| Account identifiers and credentials | Email, full name, bcrypt hash, plan | `users` | No self-service account deletion endpoint; deletion exists only for demo reset |
| Authentication session state | JWT in browser; revoked `jti` rows | Browser storage; `revoked_tokens` | Token expires after configured minutes; expired revoked rows pruned during logout; browser token removed on logout |
| Creator profile data | Niche, audience, tone, goals, avoided topics, handles | `creator_profiles`, `creator_preferences`, `social_accounts` | Updated by onboarding; no separate delete; removed with user cascade only on demo reset |
| Creative work | Ideas, content items, versions, feedback | `content_ideas`, `content_items`, `content_versions`, `content_feedback` | Content items can be deleted by owner; versions and feedback cascade; ideas have no delete endpoint |
| Planning data | Internal schedule entries | `content_schedules` | Owner can delete entries; content FK becomes null on content deletion |
| Media and derivatives | Uploads, extracted audio, transcripts, clips, exported MP4s | Upload and clip directories on disk; metadata/segments in database | No delete/retention endpoint for videos; old export files persist after re-analysis |
| Performance data | Views, likes, saves, shares, CTR, sample flag | `analytics_records` | No update/delete endpoint; no automatic sync |
| Operational traces and usage | Agent runs, messages, token/run usage, memory audit | `agent_runs`, `agent_messages`, `usage_records`, `memory_events` | No delete or pruning endpoint; grow with use |
| Persistent memory | Profile facts, decisions, lessons, summaries, manual entries | Hindsight bank plus local audit rows | Clear bank removes remote valid memories only; local relational fallback data remains; re-analysis/deletion of content does not remove memory |
| Configuration secrets | Database URL password, JWT secret, API keys | Environment/`.env`, process memory | Not stored in database; excluded from logs by redaction (except unredacted environment access by operators) |

**Backup and portability.** The repository defines named Docker volumes for PostgreSQL, uploads, and exported clips. It defines no scheduled backup, export, or restore procedure. A deployment must add database/volume backup and test restore separately. SQLite development data is a local file (`backend/creatoros_local.db`) and requires file-level backup if used for important data.

## 7.8 Data consistency and failure boundaries

| Scenario | What is committed | What may be missing | How to reconcile |
|---|---|---|---|
| Gemini fails during `/content/generate` | Failed `AgentRun`, earlier successful `AgentMessage` rows, `agent_run` usage row; token usage for completed steps | No `ContentItem` or version created by this route | Read the run trace in Agent Control Center; retry generation |
| Gemini succeeds but DB commit fails mid-generation | Agent run/message rows already committed; partial content rows may roll back with request session | Some content items or version rows | Check Library and run trace; regenerate if needed |
| Regenerate section succeeds in Gemini but DB fails | No new version, field remains old | Gemini call is lost; no usage record was written anyway | Retry regenerate |
| Hindsight retain fails after feedback commit | Feedback row is saved with `retained_in_memory=false` and a status note | Remote memory lesson | Local fallback recall still uses up to four recent feedback rows; reconnect Hindsight and resubmit or use manual Retain |
| Hindsight clear succeeds locally in audit but remote call partially fails | Delete audit row may record unsynced; local DB unchanged | Some remote memories may remain | Inspect Memory page after reconnect; clear again |
| Upload saved, Groq transcription fails | Video row, file on disk, `video_process` usage row, status `failed`, notes | Transcript | Fix Groq configuration and re-upload, or import a transcript |
| Clip analysis fails after old clips existed | Failed run/message rows and usage; old clips are **not** deleted because deletion happens only after a successful run | New clips | Old clips remain available; fix cause and re-analyze |
| FFmpeg export fails after status update | Clip row is committed with `failed` or `ffmpeg_unavailable` | MP4 file | Fix FFmpeg or use a video with a source file; retry export |
| Logout revocation DB write fails | Route swallows the error and returns success; browser clears local token | `revoked_tokens` row | Token stays valid until expiry; this requires the user to sign in again and is a known residual risk |
| Demo reset clear fails | Demo user is still deleted and recreated locally | Old Hindsight bank under old user ID | Old bank is unreachable through the new user ID but may still exist on the Hindsight server and needs operator cleanup |
| Browser times out at 45 seconds | Backend may still complete and commit the workflow | Client sees an error even though data or run exists | Refresh the page or check Agent Control Center before retrying to avoid duplicate work |

This table is the practical rule for support: a browser error does not always mean nothing happened on the server. Check the run trace, Library, calendar, and video lists before repeating an action.

<!-- END-FLOW -->
