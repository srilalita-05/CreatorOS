"""Generate the API reference chapter from facts.json plus manual endpoint notes."""
import json
from pathlib import Path

from api_meta_a import META_A
from api_meta_b import META_B
from api_meta_c import META_C
from api_meta_d import META_D
from api_meta_e import META_E

BASE = Path(__file__).resolve().parent
facts = json.loads((BASE / "facts.json").read_text(encoding="utf-8"))
routes = {(r["method"], r["path"]): r for r in facts["routes"]}
schemas = facts["schemas"]
META = {}
META.update(META_A)
META.update(META_B)
META.update(META_C)
META.update(META_D)
META.update(META_E)

GROUPS = [
    ("Authentication", ["POST /api/v1/auth/register", "POST /api/v1/auth/login", "GET /api/v1/auth/me", "POST /api/v1/auth/logout"]),
    ("Onboarding", ["GET /api/v1/onboarding", "PUT /api/v1/onboarding"]),
    ("Dashboard", ["GET /api/v1/dashboard"]),
    ("Demo", ["GET /api/v1/demo/info", "POST /api/v1/demo/login", "POST /api/v1/demo/reset"]),
    ("Health", ["GET /api/v1/health"]),
    ("Memory", [
        "GET /api/v1/memory/status", "GET /api/v1/memory/gemini-status", "GET /api/v1/memory/groq-status",
        "GET /api/v1/memory/inspect", "POST /api/v1/memory/retain", "POST /api/v1/memory/recall",
        "POST /api/v1/memory/reflect", "PATCH /api/v1/memory/{memory_id}", "DELETE /api/v1/memory/bank",
        "POST /api/v1/memory/before-after-demo",
    ]),
    ("Content Studio and Library", [
        "POST /api/v1/content/ideas/generate", "GET /api/v1/content/ideas", "PATCH /api/v1/content/ideas/{idea_id}",
        "POST /api/v1/content/generate", "POST /api/v1/content/{item_id}/regenerate-section", "GET /api/v1/content",
        "GET /api/v1/content/learning/history", "GET /api/v1/content/{item_id}", "POST /api/v1/content",
        "PATCH /api/v1/content/{item_id}", "DELETE /api/v1/content/{item_id}", "POST /api/v1/content/{item_id}/feedback",
    ]),
    ("Agents", [
        "GET /api/v1/agents/catalog", "POST /api/v1/agents/orchestrate", "GET /api/v1/agents/runs", "GET /api/v1/agents/runs/{run_id}",
    ]),
    ("Analytics and Learning", [
        "GET /api/v1/analytics/overview", "POST /api/v1/analytics/records", "POST /api/v1/analytics/learn",
    ]),
    ("Smart Calendar", [
        "GET /api/v1/calendar", "POST /api/v1/calendar", "PATCH /api/v1/calendar/{schedule_id}", "DELETE /api/v1/calendar/{schedule_id}",
    ]),
    ("Video Intelligence", [
        "GET /api/v1/video/capabilities", "POST /api/v1/video/upload", "POST /api/v1/video/transcript-import",
        "GET /api/v1/video", "GET /api/v1/video/{video_id}", "POST /api/v1/video/{video_id}/analyze",
        "PATCH /api/v1/video/clips/{clip_id}", "POST /api/v1/video/clips/{clip_id}/export", "GET /api/v1/video/clips/{clip_id}/download",
    ]),
    ("Audio Narration (Edge TTS)", [
        "GET /api/v1/audio/voices", "POST /api/v1/audio/generate", "POST /api/v1/audio/{audio_id}/regenerate",
        "GET /api/v1/audio", "GET /api/v1/audio/{audio_id}", "GET /api/v1/audio/{audio_id}/file", "DELETE /api/v1/audio/{audio_id}",
    ]),
    ("Stock Video Search (Coverr)", [
        "GET /api/v1/stock-videos/capabilities", "GET /api/v1/stock-videos/search", "POST /api/v1/stock-videos/extract-scenes",
    ]),
    ("AI Video Production", [
        "GET /api/v1/video-studio/capabilities", "GET /api/v1/video-studio/projects", "POST /api/v1/video-studio/projects",
        "GET /api/v1/video-studio/projects/{project_id}", "PATCH /api/v1/video-studio/projects/{project_id}",
        "POST /api/v1/video-studio/projects/{project_id}/render", "GET /api/v1/video-studio/projects/{project_id}/file",
        "DELETE /api/v1/video-studio/projects/{project_id}",
    ]),
    ("Event Reel Agent", [
        "GET /api/v1/event-projects/capabilities", "GET /api/v1/event-projects/music-tracks",
        "GET /api/v1/event-projects", "POST /api/v1/event-projects",
        "GET /api/v1/event-projects/{project_id}", "PATCH /api/v1/event-projects/{project_id}",
        "DELETE /api/v1/event-projects/{project_id}",
        "POST /api/v1/event-projects/{project_id}/assets", "DELETE /api/v1/event-projects/{project_id}/assets/{asset_id}",
        "GET /api/v1/event-projects/{project_id}/assets/{asset_id}/thumbnail",
        "GET /api/v1/event-projects/{project_id}/assets/{asset_id}/file",
        "POST /api/v1/event-projects/{project_id}/analyze",
        "POST /api/v1/event-projects/{project_id}/storyboard",
        "PATCH /api/v1/event-projects/{project_id}/storyboard",
        "POST /api/v1/event-projects/{project_id}/render",
        "GET /api/v1/event-projects/{project_id}/file",
        "GET /api/v1/event-projects/{project_id}/subtitles.srt",
        "GET /api/v1/event-projects/{project_id}/jobs",
    ]),
]

RATE_LIMITED = {
    "POST /api/v1/auth/register", "POST /api/v1/auth/login", "POST /api/v1/demo/login", "POST /api/v1/demo/reset",
    "POST /api/v1/content/ideas/generate", "POST /api/v1/content/generate", "POST /api/v1/content/{item_id}/regenerate-section",
    "POST /api/v1/memory/before-after-demo", "POST /api/v1/video/{video_id}/analyze",     "POST /api/v1/analytics/learn", "POST /api/v1/agents/orchestrate",
    "POST /api/v1/audio/generate", "POST /api/v1/audio/{audio_id}/regenerate",
    "GET /api/v1/stock-videos/search", "POST /api/v1/stock-videos/extract-scenes", "POST /api/v1/video-studio/projects/{project_id}/render",
}
BUCKETS = {
    "POST /api/v1/auth/register": "auth", "POST /api/v1/auth/login": "auth",
    "POST /api/v1/demo/login": "demo", "POST /api/v1/demo/reset": "demo",
    "POST /api/v1/content/ideas/generate": "ai_content", "POST /api/v1/content/generate": "ai_content",
    "POST /api/v1/content/{item_id}/regenerate-section": "ai_content",
    "POST /api/v1/memory/before-after-demo": "ai_memory", "POST /api/v1/video/{video_id}/analyze": "ai_video",
    "POST /api/v1/analytics/learn": "ai_analytics", "POST /api/v1/agents/orchestrate": "ai_agents",
    "POST /api/v1/audio/generate": "media_tts", "POST /api/v1/audio/{audio_id}/regenerate": "media_tts",
    "GET /api/v1/stock-videos/search": "media_stock", "POST /api/v1/stock-videos/extract-scenes": "media_stock",
    "POST /api/v1/video-studio/projects/{project_id}/render": "media_render",
    "POST /api/v1/event-projects/{project_id}/assets": "media_event",
}

ordered = [(title, keys) for title, keys in GROUPS]
all_keys = [k for _, keys in ordered for k in keys]
assert len(all_keys) == 89, len(all_keys)
assert len(set(all_keys)) == 89
assert set(all_keys) == set(META), (sorted(set(all_keys) - set(META)), sorted(set(META) - set(all_keys)))
for k in all_keys:
    m, p = k.split(" ", 1)
    assert (m, p) in routes, f"route not in facts: {k}"

lines = []
a = lines.append

a("# 9. Complete API Reference\n")
a("This chapter documents all **89 API operations** exposed by the FastAPI application. The method, path, authentication flag, parameter list, request schema name, and response schema names come from the generated OpenAPI metadata in `facts.json`. The purpose, validation summary, behavior, error mapping, frontend usage, and implementation notes come from reading the route, schema, service, and orchestrator code. All endpoints are mounted under the `/api/v1` prefix.\n")
a("## 9.1 Conventions used by every endpoint\n")
a("- **Base URL:** `/api/v1` on the backend host (default `http://localhost:8000`; in development the Vite server proxies `/api` to port 8000, and in Compose nginx proxies `/api/` to the backend container).")
a("- **Authentication:** Protected routes require `Authorization: Bearer <JWT>`. The token comes from register, login, or demo login. Tokens are HS256, expire after 1,440 minutes by default, and are rejected if their `jti` appears in `revoked_tokens`. Public routes are `GET /health`, `POST /auth/register`, `POST /auth/login`, `GET /demo/info`, and `POST /demo/login`.")
a("- **Body format:** JSON (`application/json`) unless the request uses `multipart/form-data` (`POST /video/upload` and `POST /event-projects/{project_id}/assets`). Dates/times are ISO 8601 strings.")
a("- **Validation errors:** FastAPI returns `422` with `{\"detail\": [...]}`. Required-field, enum, range, and length constraints are enforced by Pydantic before route logic runs.")
a("- **Authentication errors:** missing/invalid/expired/revoked token → `401`. The only `403` in current routes is `/demo/reset` for a non-demo caller (login also returns `403` for an inactive account).")
a("- **Ownership:** Resource lookups include `user_id == current_user.id`. Other users' IDs normally produce `404`, not `403`.")
a("- **Rate limiting:** 17 routes use the in-memory sliding-window limiter (60-second window). The bucket name and client host form the key. Auth, demo, and AI buckets default to 30 requests/minute; media buckets default to 60/minute for TTS, stock search, and Event Reel asset uploads, while video render uses the AI limit (30/minute). Reaching the limit returns `429`. Counters are per backend process and reset on restart.")
a("- **Response schemas:** generated OpenAPI label `Successful Response` is used for several endpoints whose actual dictionary shape is described in each entry. Field constraints are shown in each endpoint entry from the generated request schemas.")
a("- **Frontend coverage:** all pages and media components call only a subset of the 89 operations. Entries marked \"not called by the frontend\" are still live API endpoints. Known API-only operations include `/demo/info`, `/memory/status`, `/memory/gemini-status`, `/memory/groq-status`, `/content/learning/history`, `POST /content` (manual create), `/agents/runs/{id}`, `/health`, `GET /video/{id}`, `GET /audio/{id}`, `DELETE /audio/{id}`, `DELETE /video-studio/projects/{id}`, `/event-projects/music-tracks`, `/event-projects/{id}/analyze`, `/event-projects/{id}/jobs`, and `DELETE /event-projects/{id}`.")
a("")

a("## 9.2 Endpoint index (89 operations)\n")
a("| ID | Group | Method | Path | Auth | Rate-limited | Request schema/params | Response |\n|---|---|---|---|---|---|---|---|")
rid = 0
for gtitle, keys in ordered:
    for k in keys:
        rid += 1
        r = routes[(k.split(" ", 1)[0], k.split(" ", 1)[1])]
        method, path = k.split(" ", 1)
        auth = "Public" if r["auth"] == "public" else "JWT"
        rl = "Yes (" + BUCKETS[k] + ")" if k in RATE_LIMITED else "No"
        if r["body"]:
            req = "`" + r["body"]["schema"] + "`"
        elif r["params"]:
            req = ", ".join(p["name"] + ("*" if p["required"] else "") for p in r["params"])
        else:
            req = "—"
        resp = "; ".join(f"{code}: {label}" for code, label in r["responses"].items())
        a(f"| API-{rid:02d} | {gtitle} | `{method}` | `{path}` | {auth} | {rl} | {req} | {resp} |")
a("\n`*` in the request column marks a required path or query parameter. Path parameters are always required.\n")


def fmt_prop(v):
    if "$ref" in v:
        t = "`" + v["$ref"].split("/")[-1] + "`"
    elif "anyOf" in v:
        parts = []
        for x in v["anyOf"]:
            if x.get("type") == "null":
                parts.append("null")
            elif x.get("type") == "array":
                item = x.get("items", {})
                parts.append("array<" + str(item.get("type") or item.get("$ref", "?").split("/")[-1]) + ">")
            else:
                parts.append(str(x.get("type", x.get("$ref", "?"))))
        t = "`" + " | ".join(parts) + "`"
    elif v.get("type") == "array":
        item = v.get("items", {})
        it = item.get("type") or item.get("$ref", "?").split("/")[-1]
        if item.get("enum"):
            it += " enum(" + ", ".join(map(str, item["enum"])) + ")"
        t = f"`array<{it}>`"
    elif v.get("type") == "string" and v.get("format") == "binary":
        t = "`binary`"
    else:
        t = "`" + str(v.get("type", "object")) + "`"
    cons = []
    if v.get("enum"):
        cons.append("enum: " + ", ".join(f"`{x}`" for x in v["enum"]))
    for key, label in (("minLength", "min len"), ("maxLength", "max len"), ("minimum", "min"), ("maximum", "max"),
                       ("exclusiveMinimum", ">"), ("minItems", "min items"), ("format", "format")):
        if key in v and not (key == "format" and v[key] == "binary"):
            cons.append(f"{label} {v[key]}")
    if v.get("items", {}).get("enum"):
        cons.append("item enum: " + ", ".join(f"`{x}`" for x in v["items"]["enum"]))
    if "default" in v:
        d = v["default"]
        if d == "":
            cons.append("default empty")
        elif isinstance(d, str):
            cons.append(f"default `{d}`")
        else:
            cons.append(f"default `{json.dumps(d)}`")
    return t, "; ".join(cons) if cons else "—"


sec = 0
for gi, (gtitle, keys) in enumerate(ordered, start=1):
    a(f"## 9.{gi + 2} {gtitle}\n")
    for ei, k in enumerate(keys, start=1):
        sec += 1
        method, path = k.split(" ", 1)
        r = routes[(method, path)]
        m = META[k]
        a(f"### 9.{gi + 2}.{ei} API-{sec:02d} — {method} `{path}`\n")
        auth = "Public" if r["auth"] == "public" else "JWT required"
        _bucket_limits = {"media_tts": "60/min default (RATE_LIMIT_MEDIA_PER_MINUTE)", "media_stock": "60/min default (RATE_LIMIT_MEDIA_PER_MINUTE)", "media_render": "30/min default (RATE_LIMIT_AI_PER_MINUTE)"}
        rl = "Rate-limited (bucket `" + BUCKETS[k] + "`, " + _bucket_limits.get(BUCKETS[k], "30/min default") + ")" if k in RATE_LIMITED else "Not rate-limited"
        a(f"**Auth:** {auth}. **Rate limit:** {rl}.\n")
        if r["body"]:
            a(f"**Request schema:** `{r['body']['schema']}` (`{r['body']['content_type']}`).\n")
        a(f"**Purpose.** {m['purpose']}\n")
        a(f"**Request.** {m['request']}\n")
        if r["params"]:
            a("| Parameter | In | Required | Type |\n|---|---|---|---|")
            for p in r["params"]:
                a(f"| `{p['name']}` | {p['in']} | {'Yes' if p['required'] else 'No'} | `{p['type']}` |")
            a("")
        if r["body"]:
            schema_name = r["body"]["schema"]
            sch = schemas.get(schema_name)
            if sch and sch.get("properties"):
                reqd = set(sch.get("required", []))
                a("| Body field | Type | Required | Constraints / default |\n|---|---|---|---|")
                for fname, fv in sch["properties"].items():
                    t, c = fmt_prop(fv)
                    a(f"| `{fname}` | {t} | {'Yes' if fname in reqd else 'No'} | {c} |")
                a("")
                if schema_name == "UpdateContentRequest":
                    a("> Manual correction from source review: in `schemas/content.py`, `status` is `Optional[Literal[\"draft\", \"approved\", \"archived\"]]`; the flattened schema in `facts.json` omits that Literal. The route accepts only those three values.\n")
        a(f"**Behavior and side effects.** {m['behavior']}\n")
        resp_desc = "; ".join(f"`{code}` {label}" for code, label in r["responses"].items())
        a(f"**Response.** OpenAPI responses: {resp_desc}. {m['returns']}\n")
        a(f"**Errors.** {m['errors']}\n")
        a(f"**Frontend mapping.** {m['ui']}\n")
        if m.get("notes"):
            a(f"**Notes.** {m['notes']}\n")

a("## 9.17 API reference verification notes\n")
a("- **Count.** 89 operations match the live FastAPI route table and `facts.json` extracted from the current working tree (post-commit `1255401`, with Coverr media changes and the Event Reel additions in the working tree; the earlier 53-route snapshot predated the audio, stock-video, video-production, and Event Reel work). The 17 rate-limited routes match the `dependencies=[Depends(...)]` declarations in source; logout is not limited.")
a("- **Second-pass corrections.** Source re-check found that `POST /content/{id}/regenerate-section` falls back only when the Gemini key is missing (configured failures raise), that clip time clamping occurs in `VideoIntelligenceAgent` rather than the analyze route, that `GET /calendar` entries are filtered only by an upper bound in the UI, and that Axios uses the relative base `/api/v1` with Vite/nginx proxies. This chapter and the affected chapters/diagrams reflect the corrected behavior.")
a("- **Legacy naming.** `generation_source` still documents `groq_llm` as a default/comment, but active general text generation uses Gemini and writes `gemini_llm`, `offline_structural_preview`, or `manual`; demo seeds use `manual`.")
a("- **Unverified live behavior.** Real Gemini, Groq, Hindsight, and FFmpeg calls were not exercised during documentation because credentials, services, or binaries were absent. Request/response shapes are verified from code and the existing mocked tests, not from live external responses.\n")

a("- **Media-production additions (second pass).** 18 routes added by the media commits are documented: 7 audio narration routes, 3 Coverr stock-video routes, and 8 video-production routes. Background render uses an in-process asyncio task, not a worker queue. Edge TTS and Coverr live calls were not executed during documentation; tests mock them. Earlier docs referring to Pexels/Pixabay stock media are superseded by the current Coverr working tree.\n")
a("- **Event Reel additions (latest pass).** 18 routes under `/event-projects` add the Event Reel Agent: project CRUD, mixed asset upload, thumbnails/files, background analyze/storyboard/render jobs, storyboard editing, MP4/SRT downloads, and job listing. Event Reel uses `SceneUnderstandingAgent` and `EventDirectorAgent` directly through pipeline workers rather than the chat-style orchestrator route. Background processing uses a DB-backed in-process job runner with retry and restart recovery; live FFmpeg, Gemini, and Groq rendering was not run during documentation.\n")
out = BASE / "src" / "08_api_reference.md"
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"Wrote {out}: {sec} endpoints, {len(lines)} lines")
