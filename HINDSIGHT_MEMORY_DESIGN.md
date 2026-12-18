# CreatorOS AI — Hindsight Memory Architecture

## 1. Integration Overview

CreatorOS AI integrates the official **`hindsight-client` (v1.3.2+)** Python SDK against a Hindsight memory server (`HINDSIGHT_API_URL`, default `http://localhost:8888`, or Hindsight Cloud `https://api.hindsight.vectorize.io`) authenticated via `HINDSIGHT_API_KEY`.

## 2. Per-Creator Memory Bank Isolation

Every registered creator is assigned an isolated memory bank ID:

```text
{HINDSIGHT_BANK_ID_PREFIX}_user_{user_id}
```

Example: `creatoros_user_1`

When a creator finishes onboarding or triggers their first memory operation, `HindsightMemoryService` calls `client.create_bank(...)` with creator-specific framing missions:
- `retain_mission`: Extract durable creator preferences (writing style, language, tone, audience, preferred hooks/CTAs, accepted/rejected topics, content goals, and performance lessons). Ignore transient filler or secrets.
- `reflect_mission`: Synthesize cross-session patterns about why the creator accepts or rejects suggestions and how their content strategy is evolving.

No query ever accesses another user's `bank_id`. Passwords, JWT tokens, and API keys are strictly filtered out before any `retain` call.

## 3. Core Hindsight Operations (`Retain`, `Recall`, `Reflect`)

| Operation | SDK Method | Hindsight Endpoint | Purpose in CreatorOS AI |
|---|---|---|---|
| **Bank Setup** | `client.create_bank(bank_id, ...)` | `PUT /v1/default/banks/{bank_id}` | Initialize isolated creator bank with missions |
| **Retain** | `client.retain(bank_id, content, context, tags, metadata)` | `POST /v1/default/banks/{bank_id}/memories` | Store onboarding profile, content feedback lessons, accepted/rejected topic decisions |
| **Recall** | `client.recall(bank_id, query, budget, tags)` | `POST /v1/default/banks/{bank_id}/memories/recall` | Retrieve relevant preferences, prior feedback, avoided topics before every generation |
| **Reflect** | `client.reflect(bank_id, query, budget, include_facts)` | `POST /v1/default/banks/{bank_id}/reflect` | Synthesize multi-memory strategy shifts (e.g., *"Why did creator reject recent ideas?"*) |
| **Inspect** | `client.list_memories(bank_id, limit, offset, state)` | `GET /v1/default/banks/{bank_id}/memories/list` | Display stored facts vs observations in Memory Inspector UI |
| **Curate** | `client.memory.update_memory(bank_id, memory_id, UpdateMemoryRequest)` | `PATCH /v1/default/banks/{bank_id}/memories/{id}` | Let creators edit text or invalidate inaccurate memories |
| **Clear/Reset** | `client.memory.clear_bank_memories(bank_id)` / `client.delete_bank(bank_id)` | `DELETE /v1/default/banks/{bank_id}/memories` | Reset demo bank or delete user memory records |

## 4. Memory Transparency & Honest Fallback Behavior

- **Memory Attribution Badge:** Every AI generation inspects the actual recalled Hindsight items (or relational preference fallback when Hindsight is offline) and constructs a concise, evidence-grounded `"Memory used"` summary (e.g., *"Personalized using 3 Hindsight memories: Telugu-English style, practical college-student examples, avoid technical jargon intros"*).
- **Honest Unavailable Handling:** If the Hindsight service is unreachable or unconfigured:
  - Health and Memory Status endpoints honestly report `hindsight_connected: false` and `status: "unavailable"` with the connection error and Docker/Cloud setup command.
  - `MemoryEvent` records `hindsight_synced: false` — CreatorOS **never** fakes a successful Hindsight storage or recall response.
  - The app remains usable by reading structured relational preferences (`CreatorPreferences` + `ContentFeedback`), clearly badged as `local_db_only` rather than Hindsight semantic memory.
