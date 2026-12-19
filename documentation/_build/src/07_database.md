# 8. Database Documentation

This chapter documents the relational schema created by the SQLAlchemy models and Alembic migrations. The column lists are generated directly from the live SQLAlchemy metadata in `facts.json`; the purpose text and key-column notes come from a manual review of the models, routes, and services. No application table is omitted.

**Summary.** 21 mapped application tables plus Alembic's `alembic_version` table (22 tables in the inspected SQLite file). SQLite enables `PRAGMA foreign_keys=ON` on every connection, so the declared cascade and nulling rules apply in both SQLite and PostgreSQL. CreatorOS uses application-level ownership checks (`user_id` filters), not database row-level security.

![Core workspace ER diagram](diagrams/d08_er_core.png)

*Figure 8-1. Core identity, workspace, content, and planning entities. Diagram source: Appendix A, D08.*

![Operations ER diagram](diagrams/d09_er_ops.png)

*Figure 8-2. Agent, analytics, usage, video, and memory-audit entities. Diagram source: Appendix A, D09.*

## 8.1 Table inventory by domain

| Domain | Table | Purpose | Owner / scope |
|---|---|---|---|
| Identity, account, and workspace | `users` | Core account table. | One row per registered or demo account. Ownership checks use `users.id` from the JWT `sub` claim. |
| Identity, account, and workspace | `revoked_tokens` | Stores the unique ID (`jti`) of each logged-out JWT so `get_current_user()` can reject it before natural expiry. | Authentication state; checked on every protected request that carries a `jti` claim. |
| Identity, account, and workspace | `subscription_plans` | Reference table of creator plans seeded at startup by `ensure_default_plans()`: `free` (USD 0, 150 runs, 60 video minutes), `creator_pro` (USD 29, 1,500 runs, 600 minutes), and `studio` (USD 79, 5,000 runs, 1,800 minutes). | Shared reference data; users and usage records point to a plan with `ON DELETE SET NULL`. |
| Identity, account, and workspace | `creator_profiles` | Stores identity and audience information collected in onboarding: creator/channel name, niche, sub-niches, target audience, age range, experience level, and bio summary. | One row per user; `user_id` is unique. |
| Identity, account, and workspace | `creator_preferences` | Stores voice and planning preferences: preferred and secondary languages, tone, preferred formats, main platforms, posting frequency, growth goals, topics to avoid, inspiration accounts, and preferred video length. | One row per user; `user_id` is unique. |
| Identity, account, and workspace | `social_accounts` | Stores planned social platform handles for the creator from onboarding. | Per user; one or more rows per selected platform in practice, though the table has no unique constraint on `(user_id, platform)`. |
| Content, versions, feedback, and planning | `content_ideas` | Stores AI-suggested or seeded content ideas for the pipeline, with relevance, platform, format, memory explanation, and accept/reject/converted status. | Per user. |
| Content, versions, feedback, and planning | `content_items` | Stores each content draft or package item: title, topic, platform, format, language, tone, hook, body, CTA, hashtags, status, contributing agents, memory summary, and generation source. | Per user. |
| Content, versions, feedback, and planning | `content_versions` | Immutable snapshots of a content item's title, hook, body, CTA, change summary, and author. | Per user and per content item. |
| Content, versions, feedback, and planning | `content_feedback` | Stores creator judgement on content: rating, verdict, what worked, what to improve, directive, derived lesson, and whether the lesson was retained in Hindsight. | Per user; optionally linked to a content item. |
| Content, versions, feedback, and planning | `content_schedules` | Internal editorial calendar entries. | Per user. |
| Video, audio narration, and assembled-video pipeline | `uploaded_videos` | Stores metadata for uploaded media sessions and transcript-only sessions: title, original and safe filenames, file path, MIME type, size, duration, processing status, and pipeline notes. | Per user. |
| Video, audio narration, and assembled-video pipeline | `video_transcripts` | Stores one transcript per video session: language, full text, timestamped JSON segments, and transcription source (Groq Whisper or user-provided). | Per user and per video. |
| Video, audio narration, and assembled-video pipeline | `video_clips` | Stores suggested repurposing clips: title, start/end times, transcript excerpt, selection reason, hook, caption, target platform, export status, and exported file path. | Per user and per video. |
| Video, audio narration, and assembled-video pipeline | `generated_audio` | Stores Edge TTS narration records created from Studio scripts or free text: title, source text, voice, language, rate, pitch, output file path, size, duration, status, and error message. | Per user; optionally linked to a `content_items` row. |
| Video, audio narration, and assembled-video pipeline | `video_projects` | Stores AI Video Producer projects: selected content/audio links, script text, aspect ratio, transition style, selected Coverr clip metadata, render progress, attribution summary, and final assembled MP4 metadata. | Per user; optionally linked to a content item and narration audio row. |
| Agents, analytics, usage, and memory audit | `agent_runs` | One row per orchestrator execution, including manual Control Center runs and runs launched by content, idea, video, and analytics routes. | Per user. |
| Agents, analytics, usage, and memory audit | `agent_messages` | Ordered per-agent trace for each run: step order, agent, task ID, status, input/output summaries, structured output, evidence/memory references, validation warnings, recommended next action, model used, tokens, duration, and error. | Per user and per agent run. |
| Agents, analytics, usage, and memory audit | `analytics_records` | Manually logged or demo-seeded performance metrics per platform and format: views, likes, comments, shares, saves, watch time, CTR, recorded date, sample flag, and notes. | Per user; optionally linked to a content item. |
| Agents, analytics, usage, and memory audit | `usage_records` | Append-only usage ledger for run counts, token counts, and uploaded video processing events. | Per user; plan ID is optional and nulled if a plan is deleted. |
| Agents, analytics, usage, and memory audit | `memory_events` | Local audit trail of persistent-memory operations shown on the Memory page: bank ID, operation, status, sync flag, memory kind, external ID, query/context, summary, and metadata. | Per user. Rows also cascade-delete with the user (except any old demo user rows removed by reset). |

## 8.2 Ownership, keys, and referential rules

| Rule | Tables | Behavior |
|---|---|---|
| User ownership | Every table except `users`, `subscription_plans`, and `revoked_tokens` has `user_id` | Routes filter by authenticated user; most ownership misses return `404`. Demo reset deletes the user and cascades these rows. |
| One-to-one user rows | `creator_profiles`, `creator_preferences` | `user_id` is unique; onboarding upserts one row each. |
| Child cascade | `content_versions`, `content_feedback` (when linked), `video_transcripts`, `video_clips`, `agent_messages` | Deleted automatically when the parent content item, video, or agent run is deleted. |
| Parent keep, link null | `users.plan_id`, `usage_records.plan_id`, `content_items.idea_id`, `content_items.agent_run_id`, `content_schedules.content_item_id`, `analytics_records.content_item_id` | Link is optional or set to `NULL` when the parent is deleted. Schedule and metric rows survive content deletion without a link. |
| Unlinked auth table | `revoked_tokens` | No FK to `users`; rows persist across demo user deletion until pruned. |
| Uniqueness enforced | `users.email`, `subscription_plans.slug`, `revoked_tokens.jti`, `creator_profiles.user_id`, `creator_preferences.user_id`, `video_transcripts.video_id` | Other duplicates (for example same title, same platform, same version number per item) are not prevented by the schema. |
| Application checks | Status/verdict/rating values and non-negative metrics | Validated in Pydantic/route code, not by database CHECK constraints or enums. Direct SQL can store other values. |

## 8.3 Detailed table reference

### Identity, account, and workspace

#### 8.3.1 `users`

**Purpose.** Core account table. Holds one row per creator, the bcrypt password hash, active/demo/onboarding flags, and the optional plan link. Almost every domain table has `user_id` referencing this table with cascade delete.

**Owner and scope.** One row per registered or demo account. Ownership checks use `users.id` from the JWT `sub` claim.

| Column | Type | Null | Default | Key / relationship |
|---|---|---|---|---|
| `id` | `INTEGER` | NO | — | PK |
| `email` | `VARCHAR(255)` | NO | — | UNIQUE; noted below |
| `full_name` | `VARCHAR(150)` | NO | — | — |
| `hashed_password` | `VARCHAR(255)` | NO | — | noted below |
| `is_active` | `BOOLEAN` | NO | `True` | noted below |
| `is_demo` | `BOOLEAN` | NO | `False` | noted below |
| `onboarding_completed` | `BOOLEAN` | NO | `False` | noted below |
| `plan_id` | `INTEGER` | YES | — | FK → `subscription_plans.id` (SET NULL); noted below |
| `created_at` | `DATETIME` | NO | `utcnow()` | — |
| `updated_at` | `DATETIME` | NO | `utcnow()` | — |

**Key column notes.**

- `email` — Normalized lowercase, trimmed, unique, indexed. Login and registration look up by email.
- `hashed_password` — bcrypt hash with 12 rounds. The plain password is never stored. Demo account uses the publicly documented demo password.
- `is_active` — Inactive users are rejected at login (`403`) and by `get_current_user` (`401`); no UI or API changes this flag.
- `is_demo` — Marks the seeded demo account. Enables `POST /demo/reset` and the Reset Demo button. Demo credentials are intentionally public.
- `onboarding_completed` — Set true by a successful onboarding save. Login and registration route the browser to onboarding while false.
- `plan_id` — FK to `subscription_plans.id` (`SET NULL`). New users get the Free plan.

**Indexes.** `ix_users_email` on (email) UNIQUE; `ix_users_id` on (id).

**Notes.** No self-service account deletion endpoint exists. The only user deletion path is demo reset, which deletes and recreates the demo row.

#### 8.3.2 `revoked_tokens`

**Purpose.** Stores the unique ID (`jti`) of each logged-out JWT so `get_current_user()` can reject it before natural expiry. It is not linked to `users` by a foreign key, so token rows remain when a user is deleted by demo reset and are pruned separately when expired rows are removed during logout.

**Owner and scope.** Authentication state; checked on every protected request that carries a `jti` claim.

| Column | Type | Null | Default | Key / relationship |
|---|---|---|---|---|
| `id` | `INTEGER` | NO | — | PK |
| `jti` | `VARCHAR(64)` | NO | — | UNIQUE; noted below |
| `expires_at` | `DATETIME` | NO | — | noted below |
| `revoked_at` | `DATETIME` | NO | `utcnow()` | noted below |

**Key column notes.**

- `jti` — JWT ID (UUID string) copied from the token claim. Unique index. Tokens issued before the revocation feature have no `jti` and cannot be revoked here.
- `expires_at` — Token expiry copied from the JWT. Used to delete expired revocation rows during logout.
- `revoked_at` — Time the logout revocation row was written (UTC default function).

**Indexes.** `ix_revoked_tokens_jti` on (jti) UNIQUE; `ix_revoked_tokens_id` on (id).

**Notes.** Added by Alembic migration `9c1f2a7b3d4e` (revision after the initial schema). The live metadata now has 21 mapped tables after `b4d2e8a1c7f0` added `generated_audio` and `video_projects`; older documentation that says 18 models does not count these later tables.

#### 8.3.3 `subscription_plans`

**Purpose.** Reference table of creator plans seeded at startup by `ensure_default_plans()`: `free` (USD 0, 150 runs, 60 video minutes), `creator_pro` (USD 29, 1,500 runs, 600 minutes), and `studio` (USD 79, 5,000 runs, 1,800 minutes).

**Owner and scope.** Shared reference data; users and usage records point to a plan with `ON DELETE SET NULL`.

| Column | Type | Null | Default | Key / relationship |
|---|---|---|---|---|
| `id` | `INTEGER` | NO | — | PK |
| `slug` | `VARCHAR(64)` | NO | — | UNIQUE; noted below |
| `name` | `VARCHAR(120)` | NO | — | — |
| `monthly_price_usd` | `INTEGER` | NO | `0` | noted below |
| `monthly_ai_runs_limit` | `INTEGER` | NO | `100` | noted below |
| `monthly_video_minutes_limit` | `INTEGER` | NO | `60` | — |
| `features_json` | `JSON` | NO | `{}` | noted below |
| `created_at` | `DATETIME` | NO | `utcnow()` | — |

**Key column notes.**

- `slug` — Stable plan identifier (`free`, `creator_pro`, `studio`). Unique.
- `monthly_ai_runs_limit` — Displayed on the dashboard for the user's plan. It is not enforced by any route, and the dashboard count is all-time, not per month.
- `monthly_price_usd` — Informational price. CreatorOS has no payment or billing flow.
- `features_json` — JSON dictionary intended for plan features. No plan-management or billing UI exists.

**Indexes.** `ix_subscription_plans_id` on (id).

**Notes.** There is no API to change a user's plan; all users created by registration or demo seeding are assigned the Free plan.

#### 8.3.4 `creator_profiles`

**Purpose.** Stores identity and audience information collected in onboarding: creator/channel name, niche, sub-niches, target audience, age range, experience level, and bio summary.

**Owner and scope.** One row per user; `user_id` is unique.

| Column | Type | Null | Default | Key / relationship |
|---|---|---|---|---|
| `id` | `INTEGER` | NO | — | PK |
| `user_id` | `INTEGER` | NO | — | FK → `users.id` (CASCADE); UNIQUE; noted below |
| `creator_name` | `VARCHAR(150)` | NO | — | noted below |
| `niche` | `VARCHAR(150)` | NO | — | noted below |
| `sub_niches` | `JSON` | NO | `[]` | noted below |
| `target_audience` | `TEXT` | NO | — | noted below |
| `audience_age_range` | `VARCHAR(64)` | NO | `18-30` | — |
| `experience_level` | `VARCHAR(64)` | NO | `intermediate` | noted below |
| `bio_summary` | `TEXT` | NO | empty string | — |
| `created_at` | `DATETIME` | NO | `utcnow()` | — |
| `updated_at` | `DATETIME` | NO | `utcnow()` | — |

**Key column notes.**

- `user_id` — Unique FK to `users.id` with cascade delete. Enables one-to-one profile lookup for agents and dashboard.
- `creator_name` — Display name used in prompts and onboarding facts.
- `niche` — Primary niche; required for an onboarded creator. The orchestrator treats a missing profile as onboarding incomplete for its brief-request gate.
- `sub_niches` — JSON list of secondary topics supplied in onboarding.
- `target_audience` — Required text describing the intended viewer.
- `experience_level` — Creator experience label such as beginner/intermediate/advanced; defaults to `intermediate` in the schema.

**Indexes.** `ix_creator_profiles_id` on (id); `ix_creator_profiles_user_id` on (user_id) UNIQUE.

**Notes.** Onboarding upserts this row in place. There is no separate delete endpoint; it is removed only with the user or demo reset.

#### 8.3.5 `creator_preferences`

**Purpose.** Stores voice and planning preferences: preferred and secondary languages, tone, preferred formats, main platforms, posting frequency, growth goals, topics to avoid, inspiration accounts, and preferred video length.

**Owner and scope.** One row per user; `user_id` is unique.

| Column | Type | Null | Default | Key / relationship |
|---|---|---|---|---|
| `id` | `INTEGER` | NO | — | PK |
| `user_id` | `INTEGER` | NO | — | FK → `users.id` (CASCADE); UNIQUE; noted below |
| `preferred_language` | `VARCHAR(80)` | NO | `English` | noted below |
| `secondary_languages` | `JSON` | NO | `[]` | noted below |
| `content_tone` | `VARCHAR(120)` | NO | `Practical & engaging` | — |
| `preferred_formats` | `JSON` | NO | `[]` | — |
| `main_platforms` | `JSON` | NO | `[]` | noted below |
| `posting_frequency` | `VARCHAR(80)` | NO | `3x per week` | noted below |
| `growth_goals` | `JSON` | NO | `[]` | — |
| `topics_to_avoid` | `JSON` | NO | `[]` | noted below |
| `inspiration_accounts` | `JSON` | NO | `[]` | noted below |
| `preferred_video_length` | `VARCHAR(80)` | NO | `45-90 seconds` | — |
| `extra_directives` | `JSON` | NO | `{}` | noted below |
| `updated_at` | `DATETIME` | NO | `utcnow()` | — |

**Key column notes.**

- `user_id` — Unique FK to `users.id` with cascade delete.
- `preferred_language` — Included in prompts and memory facts. The Before/After proof endpoint can overwrite it to `Telugu-English` when the submitted feedback contains `telugu`.
- `secondary_languages` — JSON list; passed to agents with language preferences.
- `main_platforms` — JSON list of selected platforms; also represented as rows in `social_accounts`.
- `topics_to_avoid` — JSON list included in local fallback memory facts and prompts.
- `inspiration_accounts` — JSON list collected in onboarding but not directly used by agent prompts in the current code.
- `posting_frequency` — Shown on the Smart Calendar as the recommended cadence.
- `extra_directives` — Reserved JSON dictionary; onboarding does not populate it and current routes do not read it.

**Indexes.** `ix_creator_preferences_id` on (id); `ix_creator_preferences_user_id` on (user_id) UNIQUE.

**Notes.** Updated by onboarding. Local recall uses language/tone/avoided topics from this row when Hindsight is unavailable.

#### 8.3.6 `social_accounts`

**Purpose.** Stores planned social platform handles for the creator from onboarding. Rows are internal planning records and are not connected OAuth accounts.

**Owner and scope.** Per user; one or more rows per selected platform in practice, though the table has no unique constraint on `(user_id, platform)`.

| Column | Type | Null | Default | Key / relationship |
|---|---|---|---|---|
| `id` | `INTEGER` | NO | — | PK |
| `user_id` | `INTEGER` | NO | — | FK → `users.id` (CASCADE) |
| `platform` | `VARCHAR(40)` | NO | — | noted below |
| `handle` | `VARCHAR(150)` | NO | empty string | noted below |
| `connection_status` | `VARCHAR(40)` | NO | `planned_only` | noted below |
| `is_primary` | `BOOLEAN` | NO | `True` | noted below |
| `metadata_json` | `JSON` | NO | `{}` | noted below |
| `created_at` | `DATETIME` | NO | `utcnow()` | — |

**Key column notes.**

- `platform` — Platform name such as Instagram, YouTube, or LinkedIn.
- `handle` — Public handle text. The onboarding service updates the handle when a matching platform row exists.
- `connection_status` — Defaults to `planned_only`. No route connects an account or stores OAuth tokens.
- `is_primary` — True for the primary platform. The onboarding service marks the first matching platform as primary; no database constraint enforces a single primary row.
- `metadata_json` — Reserved JSON dictionary; not populated by current onboarding.

**Indexes.** `ix_social_accounts_user_id` on (user_id); `ix_social_accounts_id` on (id).

**Notes.** Onboarding updates matching platforms and inserts new ones, but does not delete rows for platforms removed from `main_platforms`; stale rows can remain.

### Content, versions, feedback, and planning

#### 8.3.7 `content_ideas`

**Purpose.** Stores AI-suggested or seeded content ideas for the pipeline, with relevance, platform, format, memory explanation, and accept/reject/converted status.

**Owner and scope.** Per user.

| Column | Type | Null | Default | Key / relationship |
|---|---|---|---|---|
| `id` | `INTEGER` | NO | — | PK |
| `user_id` | `INTEGER` | NO | — | FK → `users.id` (CASCADE); noted below |
| `title` | `VARCHAR(255)` | NO | — | noted below |
| `angle` | `TEXT` | NO | empty string | — |
| `platform` | `VARCHAR(40)` | NO | `Instagram` | — |
| `suggested_format` | `VARCHAR(80)` | NO | `Short Video / Reel` | — |
| `relevance_explanation` | `TEXT` | NO | empty string | — |
| `source_label` | `VARCHAR(64)` | NO | `ai_generated_suggestions` | noted below |
| `memory_used_summary` | `TEXT` | NO | empty string | noted below |
| `status` | `VARCHAR(40)` | NO | `suggested` | noted below |
| `is_demo` | `BOOLEAN` | NO | `False` | noted below |
| `created_at` | `DATETIME` | NO | `utcnow()` | — |

**Key column notes.**

- `user_id` — FK to `users.id` with cascade delete.
- `status` — `suggested`, `accepted`, `rejected`, or `converted`. The idea PATCH route accepts all four; `converted` is set when `/content/generate` receives an owned `idea_id`. The Studio UI's Accept & Use does not send `idea_id`, so UI-created content leaves the idea `accepted`.
- `title` — Idea title. Rejected idea titles are read directly by the orchestrator as anti-repetition context; accepted/rejected decisions are also sent to Hindsight.
- `source_label` — Origin label; generated ideas use `ai_generated_suggestions` by default. It does not by itself prove whether preview fallback was used; inspect the run trace for that.
- `memory_used_summary` — Snapshot of the memory summary from the generating run.
- `is_demo` — Marks seeded demo ideas.

**Indexes.** `ix_content_ideas_user_id` on (user_id); `ix_content_ideas_id` on (id).

**Notes.** No delete endpoint exists for ideas. `content_items.idea_id` is set to null if an idea is ever removed by other means (for example, cascade delete of the user).

#### 8.3.8 `content_items`

**Purpose.** Stores each content draft or package item: title, topic, platform, format, language, tone, hook, body, CTA, hashtags, status, contributing agents, memory summary, and generation source. It is the central entity for versions, feedback, schedules, and analytics links.

**Owner and scope.** Per user.

| Column | Type | Null | Default | Key / relationship |
|---|---|---|---|---|
| `id` | `INTEGER` | NO | — | PK |
| `user_id` | `INTEGER` | NO | — | FK → `users.id` (CASCADE) |
| `idea_id` | `INTEGER` | YES | — | FK → `content_ideas.id` (SET NULL); noted below |
| `agent_run_id` | `INTEGER` | YES | — | FK → `agent_runs.id` (SET NULL); noted below |
| `title` | `VARCHAR(255)` | NO | — | — |
| `topic` | `VARCHAR(255)` | NO | empty string | — |
| `platform` | `VARCHAR(40)` | NO | `Instagram` | — |
| `content_type` | `VARCHAR(64)` | NO | `reel_script` | noted below |
| `language` | `VARCHAR(80)` | NO | `English` | — |
| `tone` | `VARCHAR(120)` | NO | `Practical` | — |
| `hook` | `TEXT` | NO | empty string | — |
| `body` | `TEXT` | NO | — | — |
| `cta` | `TEXT` | NO | empty string | — |
| `hashtags` | `JSON` | NO | `[]` | noted below |
| `status` | `VARCHAR(40)` | NO | `draft` | noted below |
| `contributing_agents` | `JSON` | NO | `[]` | noted below |
| `memory_used_summary` | `TEXT` | NO | empty string | noted below |
| `generation_source` | `VARCHAR(64)` | NO | `groq_llm` | noted below |
| `is_demo` | `BOOLEAN` | NO | `False` | noted below |
| `created_at` | `DATETIME` | NO | `utcnow()` | — |
| `updated_at` | `DATETIME` | NO | `utcnow()` | — |

**Key column notes.**

- `idea_id` — Optional FK to `content_ideas.id` (`SET NULL`). Set by `/content/generate` when a caller supplies an idea ID.
- `agent_run_id` — Optional FK to `agent_runs.id` (`SET NULL`). Links the item to its generating run; direct/manual creation can leave it null.
- `status` — Comment lists `draft`, `approved`, `archived`, `published_verified`. Public create and AI generation produce `draft`; PATCH accepts only `draft`, `approved`, and `archived`. No route sets `published_verified`.
- `content_type` — Stored format label such as `reel_script`; script generation lowercases and underscores the requested format, adaptation packages use the package format.
- `hashtags` — JSON list. Section regeneration parses model text into a list by comma/whitespace.
- `generation_source` — Origin label. Route defaults/comments are legacy: DB default is `groq_llm`, but `/content/generate` explicitly writes `gemini_llm` or `offline_structural_preview`; manual POST writes `manual`; demo seeding uses seeded labels. The API exposes this value so the UI can show an Offline preview badge.
- `contributing_agents` — JSON list of agent names from the run, or `["manual"]` for manual creation.
- `memory_used_summary` — Memory explanation copied from the generating run.
- `is_demo` — Marks seeded demo content.

**Indexes.** `ix_content_items_user_id` on (user_id); `ix_content_items_id` on (id).

**Notes.** Delete cascades `content_versions` and `content_feedback`; `content_schedules.content_item_id` and `analytics_records.content_item_id` become null.

#### 8.3.9 `content_versions`

**Purpose.** Immutable snapshots of a content item's title, hook, body, CTA, change summary, and author. Every AI creation, manual save, status change, or section regeneration appends a new version.

**Owner and scope.** Per user and per content item.

| Column | Type | Null | Default | Key / relationship |
|---|---|---|---|---|
| `id` | `INTEGER` | NO | — | PK |
| `user_id` | `INTEGER` | NO | — | FK → `users.id` (CASCADE) |
| `content_item_id` | `INTEGER` | NO | — | FK → `content_items.id` (CASCADE); noted below |
| `version_number` | `INTEGER` | NO | — | noted below |
| `title` | `VARCHAR(255)` | NO | — | — |
| `hook` | `TEXT` | NO | empty string | — |
| `body` | `TEXT` | NO | — | noted below |
| `cta` | `TEXT` | NO | empty string | — |
| `change_summary` | `VARCHAR(255)` | NO | `Saved edit` | noted below |
| `created_by_agent` | `VARCHAR(80)` | NO | `user` | noted below |
| `created_at` | `DATETIME` | NO | `utcnow()` | — |

**Key column notes.**

- `content_item_id` — FK to `content_items.id` with cascade delete.
- `version_number` — Computed in application code as the highest existing version for the item plus one. There is no unique constraint on `(content_item_id, version_number)`.
- `change_summary` — Human or agent description (for example `Saved edit` or `Initial manual draft`, regeneration summary, or the PATCH request value).
- `created_by_agent` — Author label: `user`, `ScriptWriterAgent`, `PlatformAdaptationAgent`, or `user` for manual creation and PATCH.
- `body` — Snapshot of the item body at this version. Hashtags are not part of the version snapshot columns.

**Indexes.** `ix_content_versions_content_item_id` on (content_item_id); `ix_content_versions_id` on (id); `ix_content_versions_user_id` on (user_id).

**Notes.** Versions are presented newest first in Library detail and can be returned by `GET /content/{id}`.

#### 8.3.10 `content_feedback`

**Purpose.** Stores creator judgement on content: rating, verdict, what worked, what to improve, directive, derived lesson, and whether the lesson was retained in Hindsight.

**Owner and scope.** Per user; optionally linked to a content item.

| Column | Type | Null | Default | Key / relationship |
|---|---|---|---|---|
| `id` | `INTEGER` | NO | — | PK |
| `user_id` | `INTEGER` | NO | — | FK → `users.id` (CASCADE) |
| `content_item_id` | `INTEGER` | YES | — | FK → `content_items.id` (CASCADE); noted below |
| `rating` | `INTEGER` | NO | — | noted below |
| `verdict` | `VARCHAR(40)` | NO | `edited` | noted below |
| `what_worked` | `TEXT` | NO | empty string | — |
| `what_to_improve` | `TEXT` | NO | empty string | — |
| `directive_text` | `TEXT` | NO | empty string | — |
| `learned_lesson` | `TEXT` | NO | empty string | noted below |
| `retained_in_memory` | `BOOLEAN` | NO | `False` | noted below |
| `memory_status_note` | `VARCHAR(255)` | NO | empty string | noted below |
| `created_at` | `DATETIME` | NO | `utcnow()` | — |

**Key column notes.**

- `content_item_id` — Nullable FK to `content_items.id` with cascade delete. The content feedback route always supplies an item; the Before/After proof creates a feedback row with no item link.
- `rating` — Integer validated by the API as 1–5. No database check constraint.
- `verdict` — `accepted`, `edited`, or `rejected` by API validation.
- `learned_lesson` — Derived text sent to Hindsight and used by local fallback recall.
- `retained_in_memory` — True only when the Hindsight retain result reported sync. Local fallback recall does not require this flag.
- `memory_status_note` — Bank ID on sync or the Hindsight error text on failure, as returned to the creator.

**Indexes.** `ix_content_feedback_user_id` on (user_id); `ix_content_feedback_id` on (id); `ix_content_feedback_content_item_id` on (content_item_id).

**Notes.** The local fallback uses the latest four feedback rows for the user, ordered by creation time. Feedback cascades when its linked content item is deleted; feedback without an item remains until user deletion.

#### 8.3.11 `content_schedules`

**Purpose.** Internal editorial calendar entries. Tracks planned or internal-scheduled posts, optional link to a content item, and timestamps.

**Owner and scope.** Per user.

| Column | Type | Null | Default | Key / relationship |
|---|---|---|---|---|
| `id` | `INTEGER` | NO | — | PK |
| `user_id` | `INTEGER` | NO | — | FK → `users.id` (CASCADE) |
| `content_item_id` | `INTEGER` | YES | — | FK → `content_items.id` (SET NULL); noted below |
| `title` | `VARCHAR(255)` | NO | — | — |
| `platform` | `VARCHAR(40)` | NO | — | — |
| `scheduled_for` | `DATETIME` | NO | — | noted below |
| `lifecycle_status` | `VARCHAR(40)` | NO | `planned` | noted below |
| `notes` | `TEXT` | NO | empty string | — |
| `external_post_id` | `VARCHAR(150)` | NO | empty string | noted below |
| `is_demo` | `BOOLEAN` | NO | `False` | noted below |
| `created_at` | `DATETIME` | NO | `utcnow()` | — |
| `updated_at` | `DATETIME` | NO | `utcnow()` | — |

**Key column notes.**

- `content_item_id` — Optional FK to `content_items.id` (`SET NULL`). Set when scheduling from the Library; manual calendar entries leave it null.
- `scheduled_for` — Posting date/time; indexed. The API returns entries ordered by this column. The page hides entries before the current time.
- `lifecycle_status` — Comment lists `planned`, `scheduled_internal`, `submitted_external`, `published_verified`. Create/update reject the two external statuses with `400`; no route attempts external publishing.
- `external_post_id` — Reserved for external post IDs; stays empty because publishing is not implemented.
- `is_demo` — Marks demo-seeded internal entries; entries created through the API are explicitly marked false.

**Indexes.** `ix_content_schedules_scheduled_for` on (scheduled_for); `ix_content_schedules_id` on (id); `ix_content_schedules_content_item_id` on (content_item_id); `ix_content_schedules_user_id` on (user_id).

**Notes.** No scheduled job processes calendar entries. They are purely planning records.

### Video, audio narration, and assembled-video pipeline

#### 8.3.12 `uploaded_videos`

**Purpose.** Stores metadata for uploaded media sessions and transcript-only sessions: title, original and safe filenames, file path, MIME type, size, duration, processing status, and pipeline notes.

**Owner and scope.** Per user.

| Column | Type | Null | Default | Key / relationship |
|---|---|---|---|---|
| `id` | `INTEGER` | NO | — | PK |
| `user_id` | `INTEGER` | NO | — | FK → `users.id` (CASCADE) |
| `title` | `VARCHAR(255)` | NO | — | — |
| `original_filename` | `VARCHAR(255)` | NO | — | noted below |
| `safe_filename` | `VARCHAR(255)` | NO | — | noted below |
| `file_path` | `VARCHAR(512)` | NO | empty string | noted below |
| `mime_type` | `VARCHAR(120)` | NO | `video/mp4` | — |
| `size_bytes` | `INTEGER` | NO | `0` | — |
| `duration_seconds` | `FLOAT` | NO | `0.0` | noted below |
| `processing_status` | `VARCHAR(64)` | NO | `uploaded` | noted below |
| `pipeline_notes` | `TEXT` | NO | empty string | noted below |
| `created_at` | `DATETIME` | NO | `utcnow()` | — |

**Key column notes.**

- `file_path` — Filesystem path of the stored upload. Empty for transcript-only imports (no media file). It is never returned to clients; export and download use it server-side.
- `original_filename` — Client filename reduced with `Path(...).name`; `transcript_import.json` for imported transcripts.
- `safe_filename` — Generated UUID filename with a validated extension, or `transcript_import.json` for imports.
- `processing_status` — Observed values include `uploaded`, `transcript_ready`, `analyzed`, `unavailable_ffmpeg`, and `failed`. It is a free-form string, not a DB enum.
- `duration_seconds` — Probed with ffprobe when available, 0.0 if unavailable, or max segment end for transcript import. Used as the upper bound check for clip edits when greater than zero.
- `pipeline_notes` — Human-readable record of pipeline outcomes and failures shown on the video card.

**Indexes.** `ix_uploaded_videos_id` on (id); `ix_uploaded_videos_user_id` on (user_id).

**Notes.** Media files live on disk under `UPLOAD_DIR` (or the Compose volume `/app/uploads`). There is no delete endpoint for videos; metadata and files remain until manual cleanup or infrastructure removal.

#### 8.3.13 `video_transcripts`

**Purpose.** Stores one transcript per video session: language, full text, timestamped JSON segments, and transcription source (Groq Whisper or user-provided).

**Owner and scope.** Per user and per video.

| Column | Type | Null | Default | Key / relationship |
|---|---|---|---|---|
| `id` | `INTEGER` | NO | — | PK |
| `user_id` | `INTEGER` | NO | — | FK → `users.id` (CASCADE) |
| `video_id` | `INTEGER` | NO | — | FK → `uploaded_videos.id` (CASCADE); UNIQUE; noted below |
| `language` | `VARCHAR(40)` | NO | `en` | noted below |
| `full_text` | `TEXT` | NO | — | noted below |
| `segments_json` | `JSON` | NO | `[]` | noted below |
| `transcription_source` | `VARCHAR(80)` | NO | `user_provided_transcript` | noted below |
| `created_at` | `DATETIME` | NO | `utcnow()` | — |

**Key column notes.**

- `video_id` — Unique FK to `uploaded_videos.id` with cascade delete. Enforces at most one transcript per session in the schema.
- `segments_json` — JSON list of `{start, end, text}` objects consumed by clip analysis and excerpt building; start/end are seconds.
- `full_text` — Joined segment text, or the Whisper text if segments were synthesized into one entry.
- `transcription_source` — `groq_whisper` for automatic transcription or `user_provided_transcript` for imported transcripts.
- `language` — ISO-style language code from the request (default `en`).

**Indexes.** `ix_video_transcripts_video_id` on (video_id) UNIQUE; `ix_video_transcripts_user_id` on (user_id); `ix_video_transcripts_id` on (id).

**Notes.** Segments are sent to Gemini as untrusted transcript data during clip analysis. Time bounds from this JSON are used to clamp model output.

#### 8.3.14 `video_clips`

**Purpose.** Stores suggested repurposing clips: title, start/end times, transcript excerpt, selection reason, hook, caption, target platform, export status, and exported file path.

**Owner and scope.** Per user and per video.

| Column | Type | Null | Default | Key / relationship |
|---|---|---|---|---|
| `id` | `INTEGER` | NO | — | PK |
| `user_id` | `INTEGER` | NO | — | FK → `users.id` (CASCADE) |
| `video_id` | `INTEGER` | NO | — | FK → `uploaded_videos.id` (CASCADE); noted below |
| `title` | `VARCHAR(255)` | NO | — | — |
| `start_seconds` | `FLOAT` | NO | — | noted below |
| `end_seconds` | `FLOAT` | NO | — | noted below |
| `transcript_excerpt` | `TEXT` | NO | empty string | noted below |
| `reason_selected` | `TEXT` | NO | empty string | — |
| `hook` | `TEXT` | NO | empty string | — |
| `caption` | `TEXT` | NO | empty string | — |
| `platform` | `VARCHAR(40)` | NO | `Instagram Reels` | noted below |
| `clip_file_path` | `VARCHAR(512)` | NO | empty string | noted below |
| `export_status` | `VARCHAR(64)` | NO | `suggested` | noted below |
| `created_at` | `DATETIME` | NO | `utcnow()` | — |

**Key column notes.**

- `video_id` — FK to `uploaded_videos.id` with cascade delete. Re-analysis deletes old clip rows for the video and inserts new ones.
- `start_seconds` — Clip start in seconds, rounded to two decimals on edit; clamped to the transcript range on analysis.
- `end_seconds` — Clip end in seconds; edit requires `end > start` and rejects values above `duration_seconds + 0.5` when duration is known.
- `transcript_excerpt` — Server-built from overlapping transcript segments, not taken from the model's excerpt.
- `export_status` — Observed values: `suggested`, `ready_for_download`, `ffmpeg_unavailable`, `failed`. Bounds edits reset it to `suggested` and clear the path.
- `clip_file_path` — Path of the exported MP4 on disk under `CLIP_EXPORT_DIR`; empty until a successful export.
- `platform` — Target platform label such as `Instagram Reels`.

**Indexes.** `ix_video_clips_id` on (id); `ix_video_clips_user_id` on (user_id); `ix_video_clips_video_id` on (video_id).

**Notes.** `download_ready` is derived at serialization time: status is `ready_for_download`, a file path exists, and the file exists on disk. There is no API to return the path directly.

#### 8.3.15 `generated_audio`

**Purpose.** Stores Edge TTS narration records created from Studio scripts or free text: title, source text, voice, language, rate, pitch, output file path, size, duration, status, and error message.

**Owner and scope.** Per user; optionally linked to a `content_items` row.

| Column | Type | Null | Default | Key / relationship |
|---|---|---|---|---|
| `id` | `INTEGER` | NO | — | PK |
| `user_id` | `INTEGER` | NO | — | FK → `users.id` (CASCADE) |
| `content_item_id` | `INTEGER` | YES | — | FK → `content_items.id` (SET NULL); noted below |
| `title` | `VARCHAR(255)` | NO | — | — |
| `source_text` | `TEXT` | NO | — | noted below |
| `voice` | `VARCHAR(120)` | NO | — | noted below |
| `language` | `VARCHAR(80)` | NO | `en-US` | noted below |
| `rate` | `VARCHAR(24)` | NO | `+0%` | — |
| `pitch` | `VARCHAR(24)` | NO | `+0Hz` | — |
| `file_path` | `VARCHAR(512)` | NO | empty string | noted below |
| `safe_filename` | `VARCHAR(255)` | NO | empty string | — |
| `mime_type` | `VARCHAR(80)` | NO | `audio/mpeg` | — |
| `size_bytes` | `INTEGER` | NO | `0` | — |
| `duration_seconds` | `FLOAT` | NO | `0.0` | noted below |
| `status` | `VARCHAR(40)` | NO | `ready` | noted below |
| `error_message` | `TEXT` | NO | empty string | — |
| `created_at` | `DATETIME` | NO | `utcnow()` | — |
| `updated_at` | `DATETIME` | NO | `utcnow()` | — |

**Key column notes.**

- `content_item_id` — Optional FK to `content_items.id` (`SET NULL`). Set when narration is generated from a saved content item; direct text narration leaves it null.
- `source_text` — Full narration script sent to Edge TTS; capped by `EDGE_TTS_MAX_CHARS` (15,000).
- `voice` — Selected Edge TTS short name (for example `en-US-AriaNeural`).
- `language` — Human-readable language label derived from cached Edge TTS voice metadata (for example `English (United States)`), or a locale fragment such as `en-US` when voice metadata is unavailable; not strictly a locale code.
- `file_path` — Server-side MP3 path under `AUDIO_EXPORT_DIR` (`processed_clips/audio` by default). Never returned directly; file streaming uses `/audio/{id}/file`.
- `status` — `ready` after successful synthesis; the model comment also allows `failed`, but failures generally raise before a row is created or updated.
- `duration_seconds` — Probed with ffprobe when available; otherwise the Edge TTS word/sentence boundary estimate or 0.0.

**Indexes.** `ix_generated_audio_content_item_id` on (content_item_id); `ix_generated_audio_id` on (id); `ix_generated_audio_user_id` on (user_id).

**Notes.** Deleting audio via `DELETE /audio/{id}` removes the MP3 from disk and sets any linked `video_projects.audio_id` to null. Regenerating replaces the file and deletes the old MP3. A project deletion never deletes audio; an audio deletion does not delete the project.

#### 8.3.16 `video_projects`

**Purpose.** Stores AI Video Producer projects: selected content/audio links, script text, aspect ratio, transition style, selected Coverr clip metadata, render progress, attribution summary, and final assembled MP4 metadata.

**Owner and scope.** Per user; optionally linked to a content item and narration audio row.

| Column | Type | Null | Default | Key / relationship |
|---|---|---|---|---|
| `id` | `INTEGER` | NO | — | PK |
| `user_id` | `INTEGER` | NO | — | FK → `users.id` (CASCADE) |
| `content_item_id` | `INTEGER` | YES | — | FK → `content_items.id` (SET NULL); noted below |
| `audio_id` | `INTEGER` | YES | — | FK → `generated_audio.id` (SET NULL); noted below |
| `title` | `VARCHAR(255)` | NO | — | — |
| `script_text` | `TEXT` | NO | empty string | — |
| `aspect_ratio` | `VARCHAR(20)` | NO | `9:16` | — |
| `transition_style` | `VARCHAR(32)` | NO | `crossfade` | — |
| `selected_clips_json` | `JSON` | NO | `[]` | noted below |
| `status` | `VARCHAR(40)` | NO | `draft` | noted below |
| `progress_percent` | `INTEGER` | NO | `0` | — |
| `progress_message` | `VARCHAR(255)` | NO | empty string | — |
| `output_file_path` | `VARCHAR(512)` | NO | empty string | noted below |
| `output_safe_filename` | `VARCHAR(255)` | NO | empty string | — |
| `output_duration_seconds` | `FLOAT` | NO | `0.0` | — |
| `output_size_bytes` | `INTEGER` | NO | `0` | — |
| `attribution_summary` | `TEXT` | NO | empty string | noted below |
| `error_message` | `TEXT` | NO | empty string | — |
| `created_at` | `DATETIME` | NO | `utcnow()` | — |
| `updated_at` | `DATETIME` | NO | `utcnow()` | — |

**Key column notes.**

- `content_item_id` — Optional FK to `content_items.id` (`SET NULL`); source script for the video.
- `audio_id` — Optional FK to `generated_audio.id` (`SET NULL`). Required for rendering; the route checks the attached audio is ready and its file exists.
- `selected_clips_json` — JSON list of stock clip objects supplied by the client and validated against the active provider's HTTPS host allowlist (Coverr initial hosts: `coverr.co`, `cdn.coverr.co`, `storage.coverr.co`; only provider `coverr` is enabled). Each entry includes provider, external ID, title, thumbnail/preview/download URLs, duration, width/height, aspect ratio, available_resolutions[], author, source URL, attribution text, and optional scene_label. Up to 15 clips.
- `status` — `draft`, `queued`, `downloading_clips`, `rendering`, `completed`, or `failed`. Project edits, render, and delete are blocked with `409` while a render is active.
- `output_file_path` — Server-side final MP4 path under `VIDEO_EXPORT_DIR` (`processed_clips/assembled`). Empty until completion; never returned in JSON. Output files are named `project_{uuid4hex}.mp4`; `output_safe_filename` stores that name.
- `attribution_summary` — Deduplicated credits built from selected clips as `attribution_text (source_url)` entries joined by ` | `. Coverr search clips carry `Videos by Coverr` and a Coverr source/attribution URL.

**Indexes.** `ix_video_projects_user_id` on (user_id); `ix_video_projects_audio_id` on (audio_id); `ix_video_projects_content_item_id` on (content_item_id); `ix_video_projects_id` on (id).

**Notes.** Rendering runs as an in-process asyncio background task using a separate DB session factory; progress is stored in the row and polled by the frontend every 1.2 s. A successful render records a `usage_records` row (`video_assembly`, units 1, metadata project_id, clips_count, duration_seconds) and deletes any previous output file if the path changed. `output_ready` is derived at serialization time from completed status and file existence. Stock clips are downloaded to a temporary directory and removed after assembly; only the final MP4 is kept. If the backend restarts during a render, the task is lost and the row may remain in an active status.

### Agents, analytics, usage, and memory audit

#### 8.3.17 `agent_runs`

**Purpose.** One row per orchestrator execution, including manual Control Center runs and runs launched by content, idea, video, and analytics routes. Stores workflow, request, status, selected agents, summaries, memory operations, duration, error message, final outputs, and completion time.

**Owner and scope.** Per user.

| Column | Type | Null | Default | Key / relationship |
|---|---|---|---|---|
| `id` | `INTEGER` | NO | — | PK |
| `user_id` | `INTEGER` | NO | — | FK → `users.id` (CASCADE) |
| `workflow_type` | `VARCHAR(80)` | NO | — | noted below |
| `request_text` | `TEXT` | NO | — | — |
| `status` | `VARCHAR(40)` | NO | `pending` | noted below |
| `selected_agents` | `JSON` | NO | `[]` | noted below |
| `input_summary` | `TEXT` | NO | empty string | — |
| `output_summary` | `TEXT` | NO | empty string | — |
| `memory_operations` | `JSON` | NO | `[]` | noted below |
| `memory_used_summary` | `TEXT` | NO | empty string | — |
| `total_duration_ms` | `INTEGER` | NO | `0` | — |
| `error_message` | `TEXT` | NO | empty string | noted below |
| `final_output_json` | `JSON` | NO | `{}` | noted below |
| `created_at` | `DATETIME` | NO | `utcnow()` | — |
| `completed_at` | `DATETIME` | YES | — | — |

**Key column notes.**

- `workflow_type` — Workflow key such as `idea_discovery`, `script_generation`, `cross_platform_campaign`, `full_autonomous_pipeline`, `video_repurposing`, or `performance_learning`.
- `status` — `pending`, `running`, `completed`, `failed`, or `needs_review`.
- `selected_agents` — JSON list of agent names chosen from `WORKFLOW_PIPELINES`.
- `memory_operations` — JSON list of recall/reflect/retain entries with bank ID, sync status, counts, and summaries.
- `final_output_json` — JSON object keyed by agent name containing each successful agent's structured output. Absent for agents that did not run or failed.
- `error_message` — Failure text or missing-information gate message; empty on success.

**Indexes.** `ix_agent_runs_user_id` on (user_id); `ix_agent_runs_id` on (id).

**Notes.** `error_status_code` is not a column; it is derived during serialization and used by routes to choose an HTTP error response. Failed runs are kept in history. Token/run usage is recorded in `usage_records`.

#### 8.3.18 `agent_messages`

**Purpose.** Ordered per-agent trace for each run: step order, agent, task ID, status, input/output summaries, structured output, evidence/memory references, validation warnings, recommended next action, model used, tokens, duration, and error.

**Owner and scope.** Per user and per agent run.

| Column | Type | Null | Default | Key / relationship |
|---|---|---|---|---|
| `id` | `INTEGER` | NO | — | PK |
| `user_id` | `INTEGER` | NO | — | FK → `users.id` (CASCADE) |
| `agent_run_id` | `INTEGER` | NO | — | FK → `agent_runs.id` (CASCADE); noted below |
| `step_order` | `INTEGER` | NO | — | noted below |
| `agent_name` | `VARCHAR(80)` | NO | — | — |
| `task_id` | `VARCHAR(120)` | NO | — | — |
| `status` | `VARCHAR(40)` | NO | `completed` | — |
| `input_summary` | `TEXT` | NO | empty string | — |
| `output_summary` | `TEXT` | NO | empty string | — |
| `structured_output` | `JSON` | NO | `{}` | noted below |
| `evidence_refs` | `JSON` | NO | `[]` | noted below |
| `validation_warnings` | `JSON` | NO | `[]` | noted below |
| `next_recommended_action` | `VARCHAR(255)` | NO | empty string | — |
| `model_used` | `VARCHAR(120)` | NO | empty string | noted below |
| `tokens_used` | `INTEGER` | NO | `0` | noted below |
| `duration_ms` | `INTEGER` | NO | `0` | — |
| `error_message` | `TEXT` | NO | empty string | — |
| `created_at` | `DATETIME` | NO | `utcnow()` | — |

**Key column notes.**

- `agent_run_id` — FK to `agent_runs.id` with cascade delete. One message per executed step.
- `step_order` — 1-based position in the workflow. Messages are committed as each agent finishes.
- `structured_output` — JSON output validated by the agent's Pydantic schema.
- `model_used` — Actual model identifier, or `offline_structural_preview` when the agent used fallback.
- `validation_warnings` — JSON list of warnings, including preview-fallback or schema-repair notices.
- `tokens_used` — Token count reported for this step; zero for preview fallback.
- `evidence_refs` — JSON list of memory/evidence references returned by the agent.

**Indexes.** `ix_agent_messages_agent_run_id` on (agent_run_id); `ix_agent_messages_id` on (id); `ix_agent_messages_user_id` on (user_id).

**Notes.** Used by Agent Control Center and embedded in route responses that return `agent_run` (content generation, idea generation, video analysis, performance learning).

#### 8.3.19 `analytics_records`

**Purpose.** Manually logged or demo-seeded performance metrics per platform and format: views, likes, comments, shares, saves, watch time, CTR, recorded date, sample flag, and notes.

**Owner and scope.** Per user; optionally linked to a content item.

| Column | Type | Null | Default | Key / relationship |
|---|---|---|---|---|
| `id` | `INTEGER` | NO | — | PK |
| `user_id` | `INTEGER` | NO | — | FK → `users.id` (CASCADE) |
| `content_item_id` | `INTEGER` | YES | — | FK → `content_items.id` (SET NULL); noted below |
| `platform` | `VARCHAR(40)` | NO | — | — |
| `content_format` | `VARCHAR(64)` | NO | `Reel` | — |
| `views` | `INTEGER` | NO | `0` | — |
| `likes` | `INTEGER` | NO | `0` | — |
| `comments` | `INTEGER` | NO | `0` | — |
| `shares` | `INTEGER` | NO | `0` | — |
| `saves` | `INTEGER` | NO | `0` | — |
| `watch_time_seconds` | `FLOAT` | NO | `0.0` | — |
| `ctr_percent` | `FLOAT` | NO | `0.0` | — |
| `recorded_date` | `DATETIME` | NO | `utcnow()` | noted below |
| `is_sample_demo` | `BOOLEAN` | NO | `True` | noted below |
| `notes` | `TEXT` | NO | empty string | — |

**Key column notes.**

- `content_item_id` — Optional FK to `content_items.id` (`SET NULL`). The UI logging form does not set it; API callers may.
- `is_sample_demo` — Database default is `True`, so sample seeding and some tests rely on it; `POST /analytics/records` explicitly writes `False`. Always read this flag when presenting totals.
- `recorded_date` — Time of the metric entry. Overview uses it for ordering and trend points.

**Indexes.** `ix_analytics_records_id` on (id); `ix_analytics_records_content_item_id` on (content_item_id); `ix_analytics_records_user_id` on (user_id).

**Notes.** No external analytics sync exists. There is no update or delete endpoint for individual records.

#### 8.3.20 `usage_records`

**Purpose.** Append-only usage ledger for run counts, token counts, and uploaded video processing events.

**Owner and scope.** Per user; plan ID is optional and nulled if a plan is deleted.

| Column | Type | Null | Default | Key / relationship |
|---|---|---|---|---|
| `id` | `INTEGER` | NO | — | PK |
| `user_id` | `INTEGER` | NO | — | FK → `users.id` (CASCADE) |
| `plan_id` | `INTEGER` | YES | — | FK → `subscription_plans.id` (SET NULL); noted below |
| `action_type` | `VARCHAR(64)` | NO | — | noted below |
| `units` | `INTEGER` | NO | `1` | noted below |
| `model_name` | `VARCHAR(120)` | NO | empty string | noted below |
| `metadata_json` | `JSON` | NO | `{}` | noted below |
| `created_at` | `DATETIME` | NO | `utcnow()` | — |

**Key column notes.**

- `action_type` — Recorded values include `agent_run` (units 1 per executed or failed run loop), `llm_tokens` (total tokens from agent handoffs when above zero), and `video_process` (units 1 per upload). Comments also mention legacy Groq/Hindsight types; dashboard sums `llm_tokens` and `groq_tokens` units.
- `units` — Run count, token count, or video count depending on `action_type`.
- `plan_id` — Snapshot link to the user's current plan (`SET NULL`).
- `metadata_json` — Context such as the workflow type.
- `model_name` — Model name column with empty default; not populated by the observed inserts.

**Indexes.** `ix_usage_records_id` on (id); `ix_usage_records_user_id` on (user_id).

**Notes.** Token usage from direct section regeneration is not recorded here. Usage counts are never aggregated by calendar month in the current code, despite the `monthly_*` naming on plans and dashboard fields.

#### 8.3.21 `memory_events`

**Purpose.** Local audit trail of persistent-memory operations shown on the Memory page: bank ID, operation, status, sync flag, memory kind, external ID, query/context, summary, and metadata.

**Owner and scope.** Per user. Rows also cascade-delete with the user (except any old demo user rows removed by reset).

| Column | Type | Null | Default | Key / relationship |
|---|---|---|---|---|
| `id` | `INTEGER` | NO | — | PK |
| `user_id` | `INTEGER` | NO | — | FK → `users.id` (CASCADE) |
| `bank_id` | `VARCHAR(120)` | NO | — | noted below |
| `operation` | `VARCHAR(40)` | NO | — | noted below |
| `status` | `VARCHAR(40)` | NO | — | noted below |
| `hindsight_synced` | `BOOLEAN` | NO | `False` | noted below |
| `memory_kind` | `VARCHAR(40)` | NO | `stored_fact` | noted below |
| `external_memory_id` | `VARCHAR(150)` | NO | empty string | noted below |
| `query_or_context` | `TEXT` | NO | empty string | — |
| `summary` | `TEXT` | NO | empty string | noted below |
| `metadata_json` | `JSON` | NO | `{}` | — |
| `created_at` | `DATETIME` | NO | `utcnow()` | — |

**Key column notes.**

- `bank_id` — Hindsight bank identifier used for the operation, indexed for lookup.
- `operation` — Observed values include `retain`, `recall`, `reflect`, `curate`, and `delete`.
- `status` — Free-form success/unavailable/failure label. Both operation and status are strings, not database enums.
- `hindsight_synced` — True only if the remote Hindsight operation actually succeeded.
- `memory_kind` — Examples: `stored_fact`, `feedback_lesson`, AI inference/observation for reflected memories.
- `external_memory_id` — Optional remote memory identifier returned by Hindsight.
- `summary` — Short text displayed in the Memory page audit trail; no secrets should be placed here by design.

**Indexes.** `ix_memory_events_bank_id` on (bank_id); `ix_memory_events_user_id` on (user_id); `ix_memory_events_id` on (id).

**Notes.** The audit table is not a mirror of Hindsight state. Some operations (for example reflecting while Hindsight is unconfigured) do not write an event, and remote memory invalidation does not add an event through the curate route.

## 8.4 Migration history and schema creation

| Revision | Description | Relationship |
|---|---|---|
| `4fa6bb0bdfd2` | Initial schema (`backend/alembic/versions/4fa6bb0bdfd2_initial_schema.py`) | Base revision |
| `9c1f2a7b3d4e` | Add `revoked_tokens` with unique `jti` index (`backend/alembic/versions/9c1f2a7b3d4e_add_revoked_tokens.py`) | Revises initial schema |
| `b4d2e8a1c7f0` | Add `generated_audio` and `video_projects` (`backend/alembic/versions/b4d2e8a1c7f0_add_audio_and_video_projects.py`) | Revises `9c1f2a7b3d4e`; uses batch mode for SQLite alterations |

- The applied SQLite file contains `alembic_version` plus the 21 application tables. Always inspect the current Alembic revision before a manual migration; this document did not run a migration.
- FastAPI startup calls `Base.metadata.create_all(bind=engine)`, which creates missing tables for the current models. It does not alter existing tables to add new columns. The project README gives `alembic upgrade head` as the migration command.
- On PostgreSQL in Docker Compose, the backend image command runs `alembic upgrade head` before Uvicorn starts, so migrations are applied inside the backend container; there is no separate migration service. The FastAPI lifespan then calls `create_all()` for any missing tables. Hindsight uses the same PostgreSQL instance with a separate `hindsight` schema, so its internal tables are separate from CreatorOS's 21 application tables (plus `alembic_version`) and are not documented here.
- No database seed script is required for normal registration; subscription plans are seeded on every startup, and demo data is seeded on first demo login.

## 8.5 Data conventions and legacy discrepancies

- **Time.** Model timestamps default to `datetime.now(timezone.utc)`; the columns are declared timezone-aware. API requests accept ISO date/time strings. The UI uses the browser's local clock for new schedule defaults (for example, Library scheduling adds 24 hours).
- **JSON fields.** Lists and objects are stored in SQLAlchemy `JSON` columns: agent outputs, transcript segments, memory operations, hashtags, platforms, and metadata. They are not queryable relationally without JSON operators.
- **Soft deletes.** There is no soft-delete column on content, ideas, videos, or analytics. Deletes are hard deletes where endpoints exist. Account deletion is absent except for demo reset.
- **Legacy naming.** `generation_source` still defaults/comments around `groq_llm` even though current text generation uses Gemini and records `gemini_llm`, `offline_structural_preview`, `manual`, or seeded labels. `usage_records.action_type` comments mention Groq/Hindsight counters, while current inserts use `agent_run`, `llm_tokens`, and `video_process`. `analytics_records.is_sample_demo` defaults to true in the model; the real-metric route explicitly overrides it to false.
- **Model count discrepancy.** The README/presentation outline says 18 SQLAlchemy models; live metadata now contains 21 mapped tables because `revoked_tokens` was added by `9c1f2a7b3d4e` and `generated_audio`/`video_projects` by `b4d2e8a1c7f0`. This document uses the code-verified count of 21 application tables (22 SQLite tables with `alembic_version`).
- **Missing indexes for common filters.** Several frequent filters (for example `content_items.platform`, `content_ideas.status`, `agent_runs.created_at`, `analytics_records.recorded_date`) rely on primary/user indexes rather than dedicated composite indexes. This is acceptable at demo scale but should be reviewed for production volumes.

