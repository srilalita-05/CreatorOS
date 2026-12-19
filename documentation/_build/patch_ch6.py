from pathlib import Path
p = Path('documentation/_build/src/06_data_flow.md')
s = p.read_text(encoding='utf-8')
marker = '## 7.7 Analytics, feedback, and performance learning data flow'
section = '''## 7.7 Event Reel data flow

![Event Reel pipeline](diagrams/d14_event_reel_pipeline.png)

*Figure 7-4. Event Reel upload, background job runner, scene analysis, storyboard, audio/captions rendering, and download. Diagram source: Appendix A, D14. The step-by-step walkthrough is Flow N in Chapter 5.*

1. **Project draft.** `EventReelStudio` loads capabilities, saved projects, and voices. Saving calls `POST /event-projects` (or `PATCH /{id}`), writing event brief, style preset, aspect ratio, target duration, audio mode, narration source, brand color, and settings to `event_projects` with status `draft`.
2. **Asset ingestion.** Each upload posts multipart files to `POST /event-projects/{id}/assets` (rate bucket `media_event`, 60/min). `ingest_event_media_asset()` streams bytes into `EVENT_MEDIA_DIR/project_{id}`, checks extension/MIME/size while streaming, computes a SHA-256 hash, runs `probe_media_metadata()` (ffprobe) for duration/dimensions/codecs/stream flags, validates corruption/stream rules (and logo image header), generates a video thumbnail, and saves `project_media_assets`. Video totals are limited to 12; single-file kinds (voiceover/music/logo) update the matching project asset pointer automatically. Invalid uploads remove their partial files and return `400`/`413`.
3. **Analysis job.** `POST /{id}/analyze` or `POST /{id}/storyboard` (which auto-runs analysis if needed) creates an `event_jobs` row and calls `job_runner.enqueue_event_job()`. The runner uses a per-project lock, analysis semaphore, max attempts, and updates both job and mirrored project progress. `extract_video_scenes_and_transcript()` runs FFmpeg with `fps=6,scale=320,blackdetect,scdet`, builds candidate intervals from scene cuts/black intervals, extracts up to 12 keyframes per video, detects silent audio from loudness, and calls Groq Whisper in chunks when configured (errors leave transcript empty, they do not fail the job). `SceneUnderstandingAgent` sends keyframes, timestamps, transcript excerpts, and the event brief to Gemini multimodal analysis (or labelled fallback when allowed), validating JSON scenes. `ProjectDetectedScene` rows, asset `analysis_json`, `agent_runs`/`agent_messages`, and `llm_tokens` usage are persisted; content/frame hashes allow caching unless `force_reanalyze=true`.
4. **Storyboard planning.** `EventDirectorAgent` receives the scene pool, event settings, highlights, custom instructions, audio mode, and source metadata, and returns structured `EventDirectorOutput` (theme, title/outro text, narration script, timeline slots). The pipeline clamps/validates the EDL (asset ownership, start/end bounds, timeline budget trimming, crop modes, captions, audio flags), writes `storyboard_edl_json`, and sets `storyboard_ready`. Manual edits through `PATCH /{id}/storyboard` validate/clamp again and persist title/outro/narration/clip fields; narration is cleared for music-only/silent and clip audio is disabled for silent.
5. **Render job.** `POST /{id}/render` returns `202` after creating `EventJob(render)` and setting project `queued`. The worker optionally auto-runs analysis/storyboard (`auto_generate_pipeline=true`), prepares audio according to the four modes (uploaded voiceover or Edge TTS narration for narration modes; uploaded or bundled music tracks for music modes; sidechain ducking for narration+music; no audio for silent), creates a `generated_audio` row when Edge TTS is used, then calls `event_renderer_service.assemble_event_video()`. FFmpeg renders a multi-source timeline (trims, crop/fit_blur framing to 1080x1920/1920x1080/1080x1080, xfade or hard cuts, Pillow title/outro cards and logo watermark, ASS burn-in captions and SRT sidecar, AAC 192k or `-an` for silent) with a 600-second timeout. The output is probed, validated (including no audio stream in silent mode), atomically moved into `EVENT_VIDEO_EXPORT_DIR` as an MP4, and recorded in `event_projects` (`completed` 100%, output/subtitle paths, output metadata) with an `event_video_render` usage row (units 1). Old output/subtitle files are removed if replaced.
6. **Streaming and deletion.** The UI polls `GET /event-projects/{id}` every 1.2 seconds while active and loads thumbnails/final MP4 through Bearer blob fetches. `GET /{id}/file` returns the MP4 inline or as an attachment; `GET /{id}/subtitles.srt` returns the SRT. Deleting an asset removes its row, scenes, file, thumbnail, and keyframes; deleting a project cascades its rows and cleans the project media folder, keyframes, output, and SRT files.

**Job-runner boundary.** Event Reel jobs are persisted in `event_jobs` and reset by `recover_interrupted_jobs()` at startup, unlike the fire-and-forget Video Producer task. Workers still run as in-process asyncio tasks with per-process semaphores; a restart loses the running coroutine, and multi-instance deployments would need an external queue/lock. `REDIS_URL` is present in settings but unused.

'''
if marker not in s:
    raise SystemExit('marker not found')
s = s.replace(marker, section + '## 7.8 Analytics, feedback, and performance learning data flow')
s = s.replace('## 7.8 Data classification and retention summary', '## 7.9 Data classification and retention summary')
s = s.replace('## 7.9 Data consistency and failure boundaries', '## 7.10 Data consistency and failure boundaries')
retention_row = '| Event Reel projects and media | Event brief/EDL, uploaded videos/voiceover/music/logo, thumbnails, keyframes, scene JSON/transcripts, job rows, rendered event MP4s + SRT, generated narration MP3s | `uploads/event_projects/project_{id}`, `processed_clips/keyframes`, `processed_clips/event_reels`, `processed_clips/audio`; tables `event_projects`, `project_media_assets`, `project_detected_scenes`, `event_jobs` | Owner can delete assets or projects when no job is active; deletion cleans stored files within configured roots; jobs cap at max 2 attempts; `MEDIA_RETENTION_HOURS=168` is declared but no automatic cleanup job was observed |\n'
needle = '| Performance data | Views, likes, saves, shares, CTR, sample flag | `analytics_records` | No update/delete endpoint; no automatic sync |'
if 'Event Reel projects and media' not in s:
    s = s.replace(needle, retention_row + needle)
rows = '''| Event asset upload fails validation | No `project_media_assets` row; partial streamed file removed; `413`/`400` returned | Asset file/row | No change | Choose a valid file within limits |
| Event analysis/storyboard/render job fails | `event_jobs` row marked failed with error; project status `failed`; assets/EDL preserved where created; partial temp files cleaned | Final MP4/SRT or new scenes depending on failure point | Fix cause and retry from UI/API; up to 2 attempts automatically |
| Event render interrupted by restart | Startup recovery marks/reset interrupted active job/project state; running coroutine lost | Final MP4/SRT; partial job progress | Retry render/storyboard from UI; assets and saved EDL remain |
| Event storyboard invalid | `400`/`404`; `storyboard_edl_json` unchanged | Updated EDL | Correct timing/asset selection and save again |
| Event TTS narration fails in narration-only mode | Render job fails (`failed`), project error stored; uploaded/other modes unaffected unless fallback allowed | Narration/MP4 | Fix TTS connectivity or switch mode/voice; retry |
'''
needle2 = '| Project delete while rendering | Rejected with `409`; project and output unchanged | — | Wait for render to finish or fail before deleting |'
if '| Event asset upload fails validation' not in s:
    s = s.replace(needle2, needle2 + '\n' + rows.rstrip())
# Update figure numbering for prior D13 figure from 7-4 to 7-3? check earlier figure numbers
s = s.replace('*Figure 7-4. Edge TTS narration, Coverr stock search, and AI Video Producer assembly. Diagram source: Appendix A, D13. The step-by-step walkthrough is Flow M in Chapter 5.*', '*Figure 7-3b. Edge TTS narration, Coverr stock search, and AI Video Producer assembly. Diagram source: Appendix A, D13. The step-by-step walkthrough is Flow M in Chapter 5.*')
p.write_text(s, encoding='utf-8')
print('chapter 6 patched')
