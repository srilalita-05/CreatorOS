"""Writes the Mermaid source files for all CreatorOS documentation diagrams."""
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "diagrams"
OUT.mkdir(parents=True, exist_ok=True)

DIAGRAMS = {
    "d01_system_architecture": (1600, 900, r'''
flowchart LR
  subgraph Client["Browser"]
    SPA["React 19 SPA<br/>TypeScript, Vite, Tailwind"]
  end

  subgraph Edge["Web entry"]
    NGX["nginx :3000 (Docker)<br/>static SPA + /api proxy"]
    VITE["Vite dev server :5173<br/>local dev + /api proxy"]
  end

  subgraph Backend["FastAPI backend :8000"]
    ROUTES["15 route modules, 89 endpoints<br/>prefix /api/v1"]
    SEC["Security core<br/>bcrypt, JWT, jti revocation, rate limit"]
    ORCH["CreatorOrchestrator<br/>6 workflows, 10 registered agents"]
    HSM["HindsightMemoryService<br/>per-user bank"]
    VID["Video service<br/>upload, FFmpeg, transcripts"]
    MEDIA["Media production services<br/>Edge TTS, Coverr stock, FFmpeg assembly"]
    EVENT["Event Reel pipeline<br/>job runner, scene extractor, Event Director,<br/>audio mix, captions, FFmpeg event renderer"]
    ORM["SQLAlchemy 2.0 models"]
  end

  DB[("PostgreSQL 18<br/>or SQLite fallback<br/>25 mapped tables")]
  HS["Hindsight server :8888<br/>API; UI :9999"]
  GEM["Google Gemini API<br/>structured generation"]
  GROQ["Groq Whisper API<br/>optional transcription"]
  EDGE["Microsoft Edge TTS<br/>neural speech (no API key)"]
  PEX["Coverr Video API + CDN<br/>stock search and clips"]
  FF["FFmpeg / ffprobe<br/>host or backend container"]

  SPA -->|"JSON + Bearer JWT"| NGX
  SPA -.->|"dev proxy /api"| VITE
  NGX --> ROUTES
  VITE --> ROUTES
  ROUTES --> SEC
  ROUTES --> ORCH
  ROUTES --> HSM
  ROUTES --> VID
  ROUTES --> MEDIA
  ROUTES --> EVENT
  ROUTES --> ORM
  ORM --> DB
  ORCH --> GEM
  ORCH --> HSM
  VID --> FF
  VID --> GROQ
  MEDIA --> FF
  MEDIA --> EDGE
  MEDIA --> PEX
  EVENT --> FF
  EVENT --> EDGE
  EVENT --> GROQ
  EVENT --> GEM
  HSM --> HS
  HS -->|"same Postgres, schema hindsight"| DB
'''),
    "d02_user_journey": (1100, 1050, r'''
flowchart TD
  A["Open application"] --> B{"Valid saved JWT in localStorage?"}
  B -- "Yes" --> C["AuthContext calls GET /auth/me"]
  C --> D{"Token valid and not revoked?"}
  D -- "Yes" --> E["Load protected page"]
  D -- "No" --> F["Clear token; redirect /auth"]
  B -- "No" --> F
  F --> G{"Choose entry path"}
  G -- "Register" --> H["POST /auth/register"]
  G -- "Sign in" --> I["POST /auth/login"]
  G -- "Launch Demo" --> J["POST /demo/login"]
  H --> K{"onboarding_completed?"}
  I --> K
  J --> L["Dashboard"]
  K -- "No" --> M["4-step onboarding wizard"]
  M --> N["PUT /onboarding<br/>DB profile + Hindsight retain"]
  N --> L
  K -- "Yes" --> L
  L --> O["Workspace modules"]
  O --> P["Studio: ideas, generation, edits, feedback"]
  O --> Q["Hindsight Memory: inspect, proof, retain/recall/reflect"]
  O --> R["Agent Control Center: run workflows, read traces"]
  O --> S["Video Intelligence: upload/transcript, clips, export"]
  O --> T["Library, Calendar, Growth and Learning"]
  P --> U["Feedback stored in DB + Hindsight"]
  U --> O
  O --> V["Sign Out: POST /auth/logout revokes JWT"]
  V --> F
'''),
    "d03_auth_lifecycle": (1300, 850, r'''
sequenceDiagram
  actor U as User
  participant SPA as React SPA
  participant API as FastAPI auth routes
  participant SEC as Security core
  participant DB as Relational DB

  U->>SPA: Enter email and password
  SPA->>API: POST /api/v1/auth/login
  API->>SEC: verify_password(plain, bcrypt hash)
  SEC->>DB: SELECT users by normalized email
  DB-->>SEC: user row or none
  alt Credentials valid and account active
    SEC-->>API: user
    API->>SEC: create_access_token (sub, jti, iat, exp)
    SEC-->>API: HS256 JWT
    API-->>SPA: 200 {access_token, token_type, user}
    SPA->>SPA: localStorage["creatoros_access_token"] = JWT
  else Invalid email or password
    API-->>SPA: 401 Invalid email or password
  end

  Note over SPA,API: Every protected call sends Authorization: Bearer JWT
  SPA->>API: GET /api/v1/dashboard
  API->>SEC: get_current_user
  SEC->>DB: decode JWT, check revoked_tokens by jti, load User
  alt Valid, not revoked, user active
    DB-->>SEC: user
    API-->>SPA: 200 dashboard data
  else Missing, expired, revoked, or bad signature
    API-->>SPA: 401 Unauthorized
  end

  U->>SPA: Click Sign Out
  SPA->>API: POST /api/v1/auth/logout (Bearer JWT)
  API->>DB: INSERT revoked_tokens(jti, expires_at), delete expired rows
  API-->>SPA: 200 {message}
  SPA->>SPA: remove token, user = null, navigate /auth
'''),
    "d04_onboarding": (1200, 850, r'''
flowchart TD
  A["Open /onboarding"] --> B["GET /onboarding"]
  B --> C{"Existing profile and preferences?"}
  C -- "Yes, 200" --> D["Prefill all fields and social handles"]
  C -- "No, 404" --> E["First-time defaults"]
  D --> F["4-step form<br/>1 Identity, 2 Voice, 3 Platforms, 4 Guardrails"]
  E --> F
  F --> G{"Client validation:<br/>creator name, niche, audience, 1+ platform"}
  G -- "Missing" --> H["Toast error; stay on form"]
  G -- "Valid" --> I["PUT /onboarding with JSON payload"]
  I --> J["Hindsight retain_memory<br/>sanitize credentials; log MemoryEvent"]
  J --> K["Upsert creator_profiles + creator_preferences<br/>sync social_accounts; set onboarding_completed"]
  K --> L["200 OnboardingResponse + memory_sync_status"]
  L --> M["AuthContext.refreshUser; navigate /dashboard"]
'''),
    "d05_content_learning_loop": (1300, 1100, r'''
flowchart TD
  A["Creator enters topic, platforms, format, optional overrides"] --> B["POST /api/v1/content/generate"]
  B --> C{"include_platform_adaptation AND platforms > 1?"}
  C -- "Yes" --> D["workflow = cross_platform_campaign"]
  C -- "No" --> E["workflow = script_generation"]
  D --> F["Orchestrator creates AgentRun: pending"]
  E --> F
  F --> G["status = running; Hindsight recall"]
  G --> H["Selected agents run in order:<br/>CreatorIntelligence -> ScriptWriter -><br/>PlatformAdaptation (if selected) -> BrandVoice"]
  H --> I{"Any agent failed?"}
  I -- "Yes" --> J["AgentRun failed; HTTP error with upstream status"]
  I -- "No" --> K["Retain work summary in Hindsight"]
  K --> L["Save script ContentItem + version 1<br/>plus one ContentItem per platform package + version 1"]
  L --> M["200 items, brand_voice, agent_run"]
  M --> N["Studio shows tabs, MemoryUsedBadge, AgentPipelineGraph"]
  N --> O["Creator edits, regenerates a section, saves draft, or approves"]
  O --> P["PATCH /content/id adds a new ContentVersion"]
  N --> Q["Creator submits rating + directive"]
  Q --> R["ContentFeedback row + Hindsight retain"]
  R --> S["Next generation: recall returns the lesson<br/>ScriptWriter and BrandVoice adapt"]
  S --> F
'''),
    "d06_orchestrator_states": (1200, 800, r'''
stateDiagram-v2
  [*] --> pending: AgentRun created
  pending --> needs_review: no profile AND request shorter than 10 chars
  pending --> running: start workflow
  running --> running: recall, optional reflect, run agent, persist AgentMessage
  running --> failed: an agent returns failed (error_status_code preserved)
  running --> needs_review: an agent returns needs_review, or BrandVoice approved=false
  running --> completed: all selected agents complete
  completed --> [*]
  needs_review --> [*]
  failed --> [*]

  note right of running
    Selected agents come from WORKFLOW_PIPELINES:
    idea_discovery: 3
    script_generation: 3
    cross_platform_campaign: 4
    full_autonomous_pipeline: 6
    video_repurposing: 3
    performance_learning: 2
  end note
'''),
    "d07_video_pipeline": (1300, 1200, r'''
flowchart TD
  A["Creator chooses an input path"] --> B["Upload video/audio file"]
  A --> C["Import timestamped transcript"]
  B --> D["Read in 1 MB chunks; reject over MAX_UPLOAD_MB with 413"]
  D --> E["Validate extension, MIME prefix, non-empty<br/>store with UUID filename"]
  E --> F["ffprobe duration when FFmpeg is available"]
  F --> G{"FFmpeg available?"}
  G -- "No" --> H["processing_status = unavailable_ffmpeg"]
  G -- "Yes" --> I["Extract MP3, or reuse mp3/wav/m4a"]
  I --> J{"GROQ_API_KEY configured?"}
  J -- "No" --> K["processing_status = uploaded"]
  J -- "Yes" --> L["Groq Whisper verbose_json with segment timestamps"]
  L --> M{"Transcription succeeds?"}
  M -- "Yes" --> N["VideoTranscript source=groq_whisper<br/>processing_status = transcript_ready"]
  M -- "No" --> O["processing_status = failed"]
  H --> P["UploadedVideo + UsageRecord video_process"]
  K --> P
  N --> P
  O --> P

  C --> Q["Validate end > start for every segment"]
  Q --> R["UploadedVideo + VideoTranscript source=user_provided_transcript<br/>file_path is empty"]
  R --> P

  P --> S["POST /video/id/analyze"]
  S --> T{"Transcript segments exist?"}
  T -- "No" --> U["400 No timestamped transcript"]
  T -- "Yes" --> V["Orchestrator video_repurposing:<br/>CreatorIntelligence -> VideoIntelligence -> BrandVoice"]
  V --> W["VideoIntelligenceAgent clamps times to transcript range<br/>route replaces old clips, VideoClip status suggested"]
  W --> X["PATCH clip bounds: end > start and <= duration + 0.5<br/>recompute excerpt; reset export status"]
  X --> Y["POST clip export: needs source file AND FFmpeg"]
  Y -- "Success" --> Z["ready_for_download -> GET download"]
  Y -- "Failure" --> AA["422 ffmpeg_unavailable or failed"]
'''),
    "d08_er_core": (1700, 1150, r'''
erDiagram
  SUBSCRIPTION_PLANS ||--o{ USERS : "plan_id (SET NULL)"
  USERS ||--o| CREATOR_PROFILES : "user_id unique (CASCADE)"
  USERS ||--o| CREATOR_PREFERENCES : "user_id unique (CASCADE)"
  USERS ||--o{ SOCIAL_ACCOUNTS : "user_id (CASCADE)"
  USERS ||--o{ CONTENT_IDEAS : "user_id (CASCADE)"
  USERS ||--o{ CONTENT_ITEMS : "user_id (CASCADE)"
  CONTENT_IDEAS |o--o{ CONTENT_ITEMS : "idea_id (SET NULL)"
  CONTENT_ITEMS ||--o{ CONTENT_VERSIONS : "content_item_id (CASCADE)"
  CONTENT_ITEMS ||--o{ CONTENT_FEEDBACK : "content_item_id (CASCADE)"
  USERS ||--o{ CONTENT_FEEDBACK : "user_id (CASCADE)"
  USERS ||--o{ USAGE_RECORDS : "user_id (CASCADE)"
  SUBSCRIPTION_PLANS |o--o{ USAGE_RECORDS : "plan_id (SET NULL)"

  SUBSCRIPTION_PLANS {
    int id PK
    string slug UK
    string name
  }
  USERS {
    int id PK
    string email UK
    string hashed_password
    int plan_id FK
    bool is_demo
    bool onboarding_completed
  }
  CREATOR_PROFILES {
    int id PK
    int user_id FK,UK
    string creator_name
    string niche
    json sub_niches
  }
  CREATOR_PREFERENCES {
    int id PK
    int user_id FK,UK
    string preferred_language
    json main_platforms
    json topics_to_avoid
  }
  SOCIAL_ACCOUNTS {
    int id PK
    int user_id FK
    string platform
    string connection_status
  }
  CONTENT_IDEAS {
    int id PK
    int user_id FK
    string title
    string status
  }
  CONTENT_ITEMS {
    int id PK
    int user_id FK
    int idea_id FK
    int agent_run_id FK
    string title
    string platform
    string status
    string generation_source
  }
  CONTENT_VERSIONS {
    int id PK
    int user_id FK
    int content_item_id FK
    int version_number
  }
  CONTENT_FEEDBACK {
    int id PK
    int user_id FK
    int content_item_id FK
    int rating
    bool retained_in_memory
  }
  USAGE_RECORDS {
    int id PK
    int user_id FK
    int plan_id FK
    string action_type
    int units
  }
'''),
    "d09_er_ops": (1700, 1300, r'''
erDiagram
  USERS ||--o{ AGENT_RUNS : "user_id (CASCADE)"
  AGENT_RUNS ||--o{ AGENT_MESSAGES : "agent_run_id (CASCADE)"
  USERS ||--o{ AGENT_MESSAGES : "user_id (CASCADE)"
  USERS ||--o{ MEMORY_EVENTS : "user_id (CASCADE)"
  USERS ||--o{ UPLOADED_VIDEOS : "user_id (CASCADE)"
  UPLOADED_VIDEOS ||--o| VIDEO_TRANSCRIPTS : "video_id unique (CASCADE)"
  UPLOADED_VIDEOS ||--o{ VIDEO_CLIPS : "video_id (CASCADE)"
  USERS ||--o{ VIDEO_TRANSCRIPTS : "user_id (CASCADE)"
  USERS ||--o{ VIDEO_CLIPS : "user_id (CASCADE)"
  USERS ||--o{ CONTENT_SCHEDULES : "user_id (CASCADE)"
  CONTENT_ITEMS |o--o{ CONTENT_SCHEDULES : "content_item_id (SET NULL)"
  USERS ||--o{ ANALYTICS_RECORDS : "user_id (CASCADE)"
  CONTENT_ITEMS |o--o{ ANALYTICS_RECORDS : "content_item_id (SET NULL)"
  USERS ||--o{ CONTENT_ITEMS : "user_id (CASCADE)"
  AGENT_RUNS |o--o{ CONTENT_ITEMS : "agent_run_id (SET NULL)"
  USERS ||--o{ REVOKED_TOKENS : "logical only, via JWT subject"
  USERS ||--o{ GENERATED_AUDIO : "user_id (CASCADE)"
  CONTENT_ITEMS |o--o{ GENERATED_AUDIO : "content_item_id (SET NULL)"
  USERS ||--o{ VIDEO_PROJECTS : "user_id (CASCADE)"
  CONTENT_ITEMS |o--o{ VIDEO_PROJECTS : "content_item_id (SET NULL)"
  GENERATED_AUDIO |o--o{ VIDEO_PROJECTS : "audio_id (SET NULL)"

  AGENT_RUNS {
    int id PK
    int user_id FK
    string workflow_type
    string status
    json selected_agents
  }
  AGENT_MESSAGES {
    int id PK
    int user_id FK
    int agent_run_id FK
    int step_order
    string agent_name
    json structured_output
  }
  MEMORY_EVENTS {
    int id PK
    int user_id FK
    string bank_id
    string operation
    bool hindsight_synced
  }
  UPLOADED_VIDEOS {
    int id PK
    int user_id FK
    string title
    string processing_status
  }
  VIDEO_TRANSCRIPTS {
    int id PK
    int user_id FK
    int video_id FK,UK
    json segments_json
    string transcription_source
  }
  VIDEO_CLIPS {
    int id PK
    int user_id FK
    int video_id FK
    float start_seconds
    float end_seconds
    string export_status
  }
  CONTENT_SCHEDULES {
    int id PK
    int user_id FK
    int content_item_id FK
    string lifecycle_status
    datetime scheduled_for
  }
  ANALYTICS_RECORDS {
    int id PK
    int user_id FK
    int content_item_id FK
    string platform
    bool is_sample_demo
  }
  REVOKED_TOKENS {
    int id PK
    string jti UK
    datetime expires_at
  }
  GENERATED_AUDIO {
    int id PK
    int user_id FK
    int content_item_id FK
    string voice
    string status
    float duration_seconds
  }
  VIDEO_PROJECTS {
    int id PK
    int user_id FK
    int content_item_id FK
    int audio_id FK
    string aspect_ratio
    string status
    int progress_percent
    string output_file_path
  }
'''),
    "d10_request_data_flow": (1400, 1050, r'''
sequenceDiagram
  actor U as User
  participant UI as React page/context
  participant AX as Axios apiClient
  participant API as FastAPI route
  participant DEP as Dependencies (auth, validation, limiter)
  participant SVC as Service / orchestrator / memory
  participant DB as Relational DB
  participant EXT as External service (optional)

  U->>UI: Click or submit action
  UI->>UI: Local validation, build JSON or FormData
  UI->>AX: apiClient.method(path, payload)
  AX->>API: HTTP request + Authorization Bearer JWT
  API->>DEP: Rate limit (if wired), Pydantic parse, get_current_user
  alt Validation or auth fails
    DEP-->>API: HTTPException 401/403/422/429
    API-->>AX: Error JSON {detail: ...}
    AX-->>UI: Reject promise
    UI->>UI: extractApiError -> toast or inline alert
  else Valid request
    DEP-->>API: current_user + validated payload
    API->>SVC: Business operation(db, current_user, payload)
    SVC->>DB: SELECT/INSERT/UPDATE with user_id scope
    opt AI, memory, or transcription
      SVC->>EXT: Fixed configured endpoint + key
      EXT-->>SVC: Structured result or typed error
    end
    SVC->>DB: Persist result, versions, audit, usage
    DB-->>SVC: Saved rows
    SVC-->>API: Dict or Pydantic response
    API-->>AX: HTTP 2xx + JSON
    AX-->>UI: Resolve response data
    UI->>UI: setState / reload list / navigate
  end
'''),
    "d11_startup_sequence": (1300, 1050, r'''
flowchart TD
  A["Prepare .env (copy .env.example)"] --> B{"Run mode"}
  B -- "Local development" --> C["Create backend virtualenv<br/>pip install -r requirements.txt"]
  C --> D["alembic upgrade head<br/>SQLite or PostgreSQL"]
  D --> E["uvicorn app.main:app --reload --port 8000"]
  E --> F["Lifespan: create upload/clip/audio/video/event dirs<br/>Base.metadata.create_all, ensure_default_plans<br/>recover interrupted background jobs"]
  F --> G["Optional: run Hindsight server<br/>Docker or Cloud; set HINDSIGHT_API_URL"]
  E --> H["cd frontend; npm install; npm run dev :5173"]
  H --> I["Open http://localhost:5173"]
  G --> I
  B -- "Docker Compose" --> J["docker compose up --build -d"]
  J --> K["postgres starts and becomes healthy"]
  K --> L["hindsight starts (needs postgres healthy)<br/>backend starts (needs postgres healthy)"]
  L --> M["backend command: alembic upgrade head<br/>then uvicorn 0.0.0.0:8000"]
  M --> N["frontend nginx starts after backend container starts"]
  N --> O["Open http://localhost:3000<br/>API proxy /api -> backend:8000"]
  O --> P["Verify /api/v1/health<br/>(and /docs)"]
  I --> P
'''),
    "d12_security_layers": (1300, 900, r'''
flowchart TB
  subgraph Browser["Browser"]
    UI["React pages"] --> LS["localStorage: access JWT"]
    UI --> AX["Axios request interceptor<br/>adds Authorization: Bearer JWT"]
  end

  AX --> EDGE["nginx (Docker) or Vite proxy (dev)"]
  EDGE --> MW["FastAPI: CORS allowlist,<br/>generic 500 handler, HTTPException"]
  MW --> AUTHN["get_current_user<br/>verify HS256 JWT, jti not revoked, user active"]
  AUTHN --> RL["Sliding-window rate limit on 17 selected routes only<br/>auth/demo, AI, media TTS/stock/render, Event asset upload"]
  RL --> VAL["Pydantic v2 validation<br/>bounded strings, enums, Query limits"]
  VAL --> OWN["Ownership filter:<br/>user_id == current_user.id on every query"]
  OWN --> BIZ["Business services and orchestrator"]
  BIZ --> PRIV["SecretRedactingFilter on logs<br/>sanitize_memory_text before retain"]
  BIZ --> DB[("Relational DB")]
  BIZ --> HS["Hindsight bank<br/>prefix_user_{id}"]
  BIZ --> EXT["Gemini / Groq / Coverr API / Edge TTS called from backend"]
  EXT --> SAFE["Stock clip downloads: HTTPS Coverr host allowlist,<br/>DNS private-IP block, redirect limits, 80 MB cap"]
  BIZ --> FS["Uploads, clips, narration MP3s, assembled/event MP4s,<br/>event media, keyframes, SRT; UUID/safe names outside web root"]
  UI -.->|"CSP allows Coverr images/media previews"| PEXW["Coverr-hosted preview media in browser"]
'''),
    "d13_media_production": (1600, 1150, r'''
flowchart TD
  subgraph Input["Script and narration"]
    SCRIPT["Studio draft or typed script<br/>hook, body, CTA"] --> TTS_UI["AudioNarrationPanel<br/>voice, rate, script"]
    TTS_UI -->|"GET /audio/voices"| TTS_API["audio routes (7, /api/v1/audio)"]
    TTS_UI -->|"POST /audio/generate or /{id}/regenerate"| TTS_API
    TTS_API --> TTS_SVC["EdgeTTSService"] --> EDGE["Microsoft Edge TTS<br/>online neural speech (no key)"]
    TTS_SVC --> MP3["MP3 file<br/>processed_clips/audio"]
    TTS_API --> AUDIO_DB[("generated_audio")]
    TTS_API --> USAGE[("usage_records<br/>tts_audio / tts_audio_regen")]
  end

  subgraph Project["Video Producer project"]
    SCRIPT -->|"Produce Video with Stock Footage button"| UI["VideoProducerStudio<br/>/video default tab"]
    UI -->|"GET /video-studio/capabilities, /content, /audio, /projects"| P_API["video studio routes (8)"]
    UI -->|"POST /stock-videos/extract-scenes"| SCENES["Scene queries<br/>Gemini if key and configured,<br/>otherwise keyword fallback"]
    SCENES --> UI
    UI -->|"GET /stock-videos/search (query, orientation, page)"| STOCK_API["stock video routes (3)"]
    STOCK_API -->|"COVERR_API_KEY required"| COVERR["Coverr Video API"]
    COVERR --> RESULTS["Clip metadata, HD download URL,<br/>author attribution, rate-limit headers"]
    RESULTS --> UI
    RESULTS -->|"select up to 15 clips, reorder/replace/remove"| UI
    UI -->|"POST or PATCH project<br/>(audio_id, selected_clips_json, aspect, transition)"| P_API
    TTS_UI -->|"onAudioReady -> persistProject PATCH audio_id"| P_API
    P_API --> PROJ_DB[("video_projects")]
    AUDIO_DB -->|"audio_id FK (SET NULL)"| PROJ_DB
  end

  subgraph Render["Background assembly" ]
    UI -->|"POST /projects/{id}/render -> 202 queued<br/>(bucket media_render, 30/min)"| RENDER_API["Render endpoint checks:<br/>owned project, FFmpeg, ready audio, >=1 clip"]
    RENDER_API --> TASK["In-process asyncio task<br/>per-project lock (lost on restart)"]
    RENDER_API --> PROJ_DB
    TASK -->|"safe download: HTTPS Coverr host allowlist,<br/>DNS private-IP block, <=4 redirects, video MIME, 80 MB cap"| CLIPS["Temporary clip files"]
    COVERR -->|"HD MP4 URLs"| CLIPS
    CLIPS --> PROBE["ffprobe duration and resolution"]
    MP3 --> PLAN["Timeline plan:<br/>trim or loop clips to narration duration,<br/>crossfade (0.5s) or concat"]
    PROBE --> PLAN
    PLAN -->|"FFmpeg libx264 veryfast CRF 22 + AAC 192k<br/>target 1080x1920 / 1920x1080 / 1080x1080, 240s timeout"| MP4["Assembled MP4<br/>processed_clips/assembled"]
    TASK -->|"progress: downloading_clips 15-50%, rendering 60%, completed 100% or failed"| PROJ_DB
    TASK -->|"on success: video_assembly usage"| USAGE
  end

  UI -->|"poll GET /projects/{id} every 1.2s while active"| P_API
  MP4 -->|"GET /projects/{id}/file (Bearer blob) and ?download=true"| UI
  UI -->|"preview, download final MP4, show preserved attributions"| OUT["Creator delivers the video"]
'''),
    "d14_event_reel_pipeline": (1650, 1450, r'''
flowchart TD
  subgraph UI["VideoPage — Event Reel Agent tab"]
    STUDIO["EventReelStudio.tsx<br/>event brief, multi-video/audio/logo upload,<br/>style/audio settings, storyboard editor"]
  end

  subgraph API["event_projects.py — 18 routes under /api/v1/event-projects"]
    CRUD["Project CRUD + settings PATCH"]
    ASSETS["POST /{id}/assets, thumbnail/file, DELETE asset<br/>(bucket media_event 60/min)"]
    JOBS["POST analyze / storyboard / render -> 202"]
    STORY["PATCH /{id}/storyboard — validate + clamp EDL"]
    FILES["GET /{id}/file (MP4), /{id}/subtitles.srt"]
  end

  subgraph Ingest["Media ingest — media_ingest_service"]
    UPLOAD["Stream upload to EVENT_MEDIA_DIR/project_{id}<br/>ext + MIME + size check, SHA-256"]
    PROBE["ffprobe metadata validation<br/>video: thumbnail JPEG; logo: header check"]
  end

  subgraph Runner["Job runner — process-local, DB-backed"]
    QUEUE["EventJob row: analyze | storyboard | render<br/>max_attempts 2, payload_json"]
    LOCK["Per-project asyncio lock<br/>analysis semaphore 2, render semaphore 2<br/>startup recovery resets interrupted jobs"]
  end

  subgraph Analysis["Analysis worker"]
    EXTRACT["extract_video_scenes_and_transcript<br/>FFmpeg fps=6, scale=320, blackdetect + scdet<br/>keyframes <= 12; Groq Whisper (chunked, silent skip)"]
    SCENE["SceneUnderstandingAgent<br/>Gemini multimodal keyframes + transcript + brief"]
    SCENEDB[("project_detected_scenes")]
  end

  subgraph Story["Storyboard worker"]
    DIRECTOR["EventDirectorAgent<br/>Gemini structured EventDirectorOutput<br/>narrative roles, timeline budget, crop_mode"]
    EDL[("event_projects.storyboard_edl_json")]
  end

  subgraph Render["Render worker — event_pipeline_service + event_renderer_service"]
    AUDIO["Audio plan by mode:<br/>narration_only / music_only /<br/>narration_and_music / silent<br/>Edge TTS or uploaded voiceover; uploaded or bundled music"]
    RENDER["FFmpeg multi-source render:<br/>trim sub-clips, crop or fit_blur framing,<br/>xfade/hard cut, title/outro Pillow cards,<br/>logo watermark, ASS burn-in + SRT,<br/>AAC 192k mix or -an for silent; timeout 600s"]
    OUT["EVENT_VIDEO_EXPORT_DIR<br/>processed_clips/event_reels/*.mp4 + .srt"]
  end

  subgraph DB["Database — 25 mapped tables"]
    PROJ[("event_projects<br/>status + progress")]
    ASD[("project_media_assets")]
    RUN[("agent_runs / agent_messages")]
    USG[("usage_records<br/>llm_tokens, event_video_render")]
  end

  STUDIO -->|"save / PATCH project"| CRUD --> PROJ
  STUDIO -->|"upload videos, voiceover, music, logo"| ASSETS --> UPLOAD --> PROBE
  PROBE --> ASD
  ASD -->|"voiceover/music/logo links"| PROJ
  STUDIO -->|"Generate Event Highlight Reel<br/>or Analyze & Preview AI Storyboard"| JOBS --> QUEUE --> LOCK
  QUEUE --> PROJ
  LOCK -->|"analyze job"| EXTRACT --> SCENE --> SCENEDB
  SCENEDB --> SCENE
  SCENE -->|"summary + scenes JSON"| ASD
  SCENE --> RUN
  SCENE -->|"gemini tokens usage"| USG
  LOCK -->|"storyboard job (auto-analyzes if needed)"| DIRECTOR --> EDL
  DIRECTOR --> RUN
  DIRECTOR -->|"gemini tokens usage"| USG
  EDL -->|"validate/clamp and save edits"| STORY --> EDL
  LOCK -->|"render job (auto storyboard if enabled)"| AUDIO
  EDL --> RENDER
  AUDIO -->|"narration plan + tts_audio row"| RENDER
  RENDER --> OUT
  RENDER -->|"progress callbacks: preparing_audio 56%,<br/>rendering..., finalizing 97%, completed 100%"| PROJ
  RENDER -->|"usage 1 unit"| USG
  STUDIO -.->|"poll every 1.2s while active"| CRUD
  STUDIO -->|"GET /file and ?download=true (Bearer blob)"| FILES --> OUT
  STUDIO -->|"GET /subtitles.srt"| FILES
'''),
}

for name, (w, h, code) in DIAGRAMS.items():
    text = code.strip() + "\n"
    (OUT / f"{name}.mmd").write_text(text, encoding="utf-8")
    (OUT / f"{name}.size").write_text(f"{w} {h}\n", encoding="utf-8")
print(f"wrote {len(DIAGRAMS)} mermaid files to {OUT}")
