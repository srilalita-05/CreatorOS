from pathlib import Path

# ---------- 00 front matter ----------
p = Path('documentation/_build/src/00_front.md')
s = p.read_text(encoding='utf-8')
s = s.replace(
    '| Code basis | Current working tree after commit `1255401` (`changed pexels to coverr`). At inspection time the repository also had uncommitted Coverr backend/frontend/config changes in the working tree; this document follows that working-tree code (Edge TTS + Coverr + FFmpeg assembly). |',
    '| Code basis | Current working tree after commit `1255401` (`changed pexels to coverr`). At inspection time the working tree also had uncommitted Coverr changes and a new Event Reel Agent (backend models/routes/services/agents/migration, frontend `EventReelStudio`, tests). This document follows that working-tree code: Edge TTS + Coverr + FFmpeg assembly + Event Reel Agent. |',
)
s = s.replace(
    '| Source-code changes | None by this documentation task. Another process changed application files from the earlier Pixabay state to Coverr during documentation; this document was re-verified against the resulting working tree. |',
    '| Source-code changes | None by this documentation task. Another process changed application files during documentation (Pixabay/Pexels to Coverr, then Event Reel Agent additions); this document was re-verified against the resulting working tree. |',
)
s = s.replace(
    '**71 API endpoints**, **21 application tables** (22 SQLite tables including `alembic_version`), **29 features**, **8 agents**, **6 workflow pipelines**, **14 API route modules**, **10 frontend pages**, and **13 diagrams**. A second verification pass traced four earlier workflows plus the new narration/stock-video/assembly flow against the source code and corrected the document where needed.',
    '**89 API endpoints**, **25 application tables** (26 SQLite tables including `alembic_version`), **30 features**, **10 agents**, **6 workflow pipelines**, **15 API route modules**, **10 frontend pages**, and **14 diagrams**. Verification passes traced the demo login, Studio generation/regeneration/feedback, Library/calendar, repurpose video, narration/stock-video/assembly, and Event Reel flows against the source code and corrected the document where needed.',
)
s = s.replace(
    '| Backend tests | `cd backend && .venv/Scripts/pytest.exe -q` | **29 passed** in 82.39s; external Gemini, Groq, Hindsight, Edge TTS, and Coverr calls are mocked in tests |',
    '| Backend tests | `cd backend && .venv/Scripts/pytest.exe -q` | **40 passed** in 727.44s (7 warnings); external services are mocked or conditionally skipped where not configured; final log `documentation/_build/logs/backend_pytest_final.log` |',
)
s = s.replace(
    '| Frontend tests | `cd frontend && npm test` | **3 test files passed, 7 tests passed** |',
    '| Frontend tests | `cd frontend && npm test` | **4 test files passed, 9 tests passed** (adds `EventReelStudio.test.tsx`) |',
)
s = s.replace(
    '| Frontend production build | `cd frontend && npm run build` | Passed (`tsc && vite build`); build warned that some chunks are larger than 500 kB |',
    '| Frontend production build | `cd frontend && npm run build` | Passed (`tsc && vite build`, built in 4.89s); build warned that some chunks are larger than 500 kB |',
)
s = s.replace(
    '| FFmpeg availability | `command -v ffmpeg` / `ffprobe` | Not installed on this host PATH, so live audio extraction, clip export, narration probing, and final video assembly were not exercised here |',
    '| FFmpeg availability | `command -v ffmpeg` / `ffprobe` | Not installed on this host PATH, so live audio extraction, clip export, narration probing, and real MP4 rendering/assembly were not exercised outside the automated tests (which passed) |',
)
s = s.replace(
    '| Live external services | — | Gemini, Hindsight, Groq, Edge TTS, and Coverr were not called with real credentials during this task; their behavior is documented from code, tests, and the existing security audit |',
    '| Live external services | — | Gemini, Hindsight, Groq, Edge TTS, and Coverr were not called with real credentials during this documentation task; their behavior is documented from code, tests, and the existing security audit |',
)
p.write_text(s, encoding='utf-8')

# ---------- 01 introduction ----------
p = Path('documentation/_build/src/01_intro.md')
s = p.read_text(encoding='utf-8')
s = s.replace('exposes 71 REST endpoints under `/api/v1`', 'exposes 89 REST endpoints under `/api/v1`')
s = s.replace(
    '- **Dishonest AI demos:** some tools claim that content was published, that analytics are live, or that memory is stored when no such integration exists. This destroys trust.',
    '- **Event highlight reels take hours to edit:** an organizer with several raw event videos must watch footage, find key moments, plan a story, add titles/captions/music or narration, and export for vertical and horizontal platforms.\n- **Dishonest AI demos:** some tools claim that content was published, that analytics are live, or that memory is stored when no such integration exists. This destroys trust.',
)
s = s.replace(
    '7. **Turn scripts into narrated stock-footage videos.** Generate MP3 voiceover with Edge TTS, suggest scene queries, search Coverr for clips, and assemble a finished MP4 with background FFmpeg rendering and preserved attribution.\n8. **Make memory transparent and governable.**',
    '7. **Turn scripts into narrated stock-footage videos.** Generate MP3 voiceover with Edge TTS, suggest scene queries, search Coverr for clips, and assemble a finished MP4 with background FFmpeg rendering and preserved attribution.\n8. **Turn event footage into an AI highlight reel.** Upload multiple event videos plus optional voiceover/music/logo, extract scenes and keyframes, analyze them multimodally, plan a storyboard, edit clips/captions, and render a captioned MP4 with music/narration in 9:16, 16:9, or 1:1.\n9. **Make memory transparent and governable.**',
)
s = s.replace(
    '9. **Be honest about capabilities.** Distinguish internal scheduling from external publication, label sample analytics, report Hindsight/Gemini/Groq/FFmpeg status truthfully, and avoid inventing timestamps or metrics.',
    '10. **Be honest about capabilities.** Distinguish internal scheduling from external publication, label sample analytics, report Hindsight/Gemini/Groq/FFmpeg status truthfully, and avoid inventing timestamps or metrics.',
)
s = s.replace(
    '| **Faceless or stock-footage creator** | Produce narrated videos with licensed visual footage without filming | Edge TTS narration, scene extraction, Coverr search, AI Video Producer background assembly |',
    '| **Faceless or stock-footage creator** | Produce narrated videos with licensed visual footage without filming | Edge TTS narration, scene extraction, Coverr search, AI Video Producer background assembly |\n| **Event organizer or community creator** | Turn several raw event videos into a short highlight reel quickly | Event Reel Agent: multi-video upload, multimodal scene analysis, AI storyboard, captions, music/narration, background MP4 render |',
)
# add capability rows before Not implemented rows
needle = '| External social publishing | **Not implemented** |'
add = '''| Edge TTS audio narration | Implemented; needs outbound network | Voice selection, MP3 generation/regeneration, download; tied to a content item or free text |
| Coverr stock search and scene extraction | Implemented; needs `COVERR_API_KEY` | Gemini or keyword scene queries, Coverr clip search with attribution, browser previews |
| AI Video Producer project and render | Implemented; needs FFmpeg, audio, Coverr clips | Project drafts, selected clips, background render with progress, preview/download, preserved attribution |
| Event Reel Agent (multi-video AI event reel) | Implemented; needs FFmpeg; AI/narration optional | Event brief, up to 12 videos + voiceover/music/logo, background scene analysis, AI storyboard edit, 4 audio modes, captions/title cards/logo, MP4 + SRT download |
'''
if '| Event Reel Agent (multi-video AI event reel)' not in s:
    s = s.replace(needle, add + needle)
s = s.replace(
    '| Database | **PostgreSQL 18** (`pgvector/pgvector:pg18`) in Docker; **SQLite** fallback locally | Stores users, creator profile, content, versions, feedback, agent runs/messages, memory audit events, videos, clips, schedules, analytics, usage, plans, and revoked tokens |',
    '| Database | **PostgreSQL 18** (`pgvector/pgvector:pg18`) in Docker; **SQLite** fallback locally | Stores users, creator profile, content, versions, feedback, agent runs/messages, memory audit events, videos, clips, narration, video projects, Event Reel projects/assets/scenes/jobs, schedules, analytics, usage, plans, and revoked tokens |',
)
s = s.replace(
    '| File upload parsing | **python-multipart** | Lets FastAPI accept multipart video/audio uploads |',
    '| File upload parsing | **python-multipart** | Lets FastAPI accept multipart uploads (video/audio clips, event videos, voiceover/music/logo assets) |',
)
s = s.replace(
    '| Video processing | **FFmpeg / ffprobe** subprocesses | Reads duration, extracts MP3 audio, trims clips to MP4, and assembles narration plus stock clips into a final MP4; installed in the backend Docker image, optional on a local host |',
    '| Video processing | **FFmpeg / ffprobe** subprocesses | Reads duration, extracts MP3 audio, trims clips, detects event scenes/black frames, builds keyframes, assembles narration + stock clips, and renders multi-source Event Reels with titles/captions/audio; installed in the backend Docker image, optional on a local host |\n| Event graphics/subtitles | **Pillow** | Draws event intro/outro title cards and prepares logo watermarks for the Event Reel renderer |\n| Background event jobs | **asyncio job runner** (`job_runner`, DB-backed `event_jobs`) | Per-project locks, analysis/render concurrency limits, retries, and startup recovery; runs inside the backend process |',
)
s = s.replace(
    '| Backend tests | **pytest**, **pytest-asyncio**, FastAPI `TestClient` | Runs 29 tests with isolated SQLite databases and mocked external SDKs |',
    '| Backend tests | **pytest**, **pytest-asyncio**, FastAPI `TestClient` | Runs 40 tests with isolated SQLite databases and mocked external SDKs/services |',
)
s = s.replace(
    '| Frontend tests | **Vitest**, **React Testing Library**, **jsdom** | Runs 7 tests across 3 files (CreatorOSPages, Phase1, VideoProducer): auth/session page, memory badge/pages, agent pipeline graph, and Video Producer workspace |',
    '| Frontend tests | **Vitest**, **React Testing Library**, **jsdom** | Runs 9 tests across 4 files (CreatorOSPages, EventReelStudio, Phase1, VideoProducer): auth/session page, memory/pages, agent pipeline graph, Video Producer, and Event Reel workspace |',
)
s = s.replace(
    '- It is **not** a real-time streaming interface. All AI calls are request/response and the frontend waits for the full response.',
    '- It is **not** a real-time streaming interface. All AI calls are request/response and the frontend waits for the full response; long Event Reel analysis/rendering runs as a background job with polling, not streaming.\n- It is **not** an external queue-backed video platform. Event Reel jobs run in the backend process through an asyncio job runner and do not survive a process crash without retry/reset recovery.',
)
p.write_text(s, encoding='utf-8')
print('00 and 01 patched')
