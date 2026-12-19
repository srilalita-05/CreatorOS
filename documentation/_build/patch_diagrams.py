from pathlib import Path
p = Path('documentation/_build/make_diagrams.py')
s = p.read_text(encoding='utf-8')
s = s.replace('ROUTES["14 route modules, 71 endpoints<br/>prefix /api/v1"]', 'ROUTES["15 route modules, 89 endpoints<br/>prefix /api/v1"]')
s = s.replace('ORCH["CreatorOrchestrator<br/>6 workflows, 8 agents"]', 'ORCH["CreatorOrchestrator<br/>6 workflows, 10 registered agents"]')
s = s.replace(
    'MEDIA["Media production services<br/>Edge TTS, Coverr stock, FFmpeg assembly"]',
    'MEDIA["Media production services<br/>Edge TTS, Coverr stock, FFmpeg assembly"]\n    EVENT["Event Reel pipeline<br/>job runner, scene extractor, Event Director,<br/>audio mix, captions, FFmpeg event renderer"]',
)
s = s.replace('DB[("PostgreSQL 18<br/>or SQLite fallback")]', 'DB[("PostgreSQL 18<br/>or SQLite fallback<br/>25 mapped tables")]')
s = s.replace('  ROUTES --> MEDIA\n  ROUTES --> ORM', '  ROUTES --> MEDIA\n  ROUTES --> EVENT\n  ROUTES --> ORM')
s = s.replace('  MEDIA --> PEX\n  HSM --> HS', '  MEDIA --> PEX\n  EVENT --> FF\n  EVENT --> EDGE\n  EVENT --> GROQ\n  EVENT --> GEM\n  HSM --> HS')
s = s.replace(
    'F["Lifespan: create upload/clip dirs<br/>Base.metadata.create_all<br/>ensure_default_plans"]',
    'F["Lifespan: create upload/clip/audio/video/event dirs<br/>Base.metadata.create_all, ensure_default_plans<br/>recover interrupted background jobs"]',
)
s = s.replace(
    'RL["Sliding-window rate limit on selected routes only<br/>auth register/login, demo, and AI routes (not logout)"]',
    'RL["Sliding-window rate limit on 17 selected routes only<br/>auth/demo, AI, media TTS/stock/render, Event asset upload"]',
)
s = s.replace(
    'FS["Uploads, clips, narration MP3s, assembled MP4s<br/>UUID names, outside web root"]',
    'FS["Uploads, clips, narration MP3s, assembled/event MP4s,<br/>event media, keyframes, SRT; UUID/safe names outside web root"]',
)
new_diag = '''    "d14_event_reel_pipeline": (1650, 1450, r\'\'\'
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
\'\'\'),
'''
marker = '}\n\nfor name, (w, h, code) in DIAGRAMS.items():'
idx = s.rfind(marker)
if idx == -1:
    raise SystemExit('marker not found')
s = s[:idx] + new_diag + s[idx:]
p.write_text(s, encoding='utf-8')
print('diagrams patched')
