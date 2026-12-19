## Contents

{{TOC}}

<div class="page-break"></div>

## Document Control

| Field | Value |
|---|---|
| Document title | Complete Project Understanding and Technical Documentation |
| Project | CreatorOS AI — memory-powered multi-agent operating system for content creators |
| Version | 1.0 |
| Date | 19 December 2026 |
| Code basis | Current working tree after commit `1255401` (`changed pexels to coverr`). At inspection time the repository also had uncommitted Coverr backend/frontend/config changes in the working tree; this document follows that working-tree code (Edge TTS + Coverr + FFmpeg assembly). |
| Intended readers | New developers, project evaluators, team members, trainers, and non-technical stakeholders |
| Primary deliverable files | `Complete_Project_Understanding_and_Technical_Documentation.docx`, `.pdf`, and `.md` in the `documentation/` folder |
| Source-code changes | None by this documentation task. Another process changed application files from the earlier Pixabay state to Coverr during documentation; this document was re-verified against the resulting working tree. |

### Purpose of this document

This document explains the whole CreatorOS AI project from the ground up. It describes what the product does, who uses it, how each feature works, how the frontend and backend communicate, how data is stored and processed, how the multi-agent workflow and persistent memory operate, and how to set up, run, test, and troubleshoot the application. It is written so that a reader can understand the project **before opening the source code**.

The document is based on the actual implementation in this repository. Where the code, README, and older design notes disagree, this document follows the code and states the difference. Where something could not be verified at runtime, the document says so.

### Scope and verification basis

The following parts of the repository were inspected directly:

- **Backend:** all files under `backend/app` (models, schemas, API routes, services, agents, workflows, memory adapter, LLM clients, core security/configuration, tests), `backend/alembic`, `backend/scripts`, `backend/requirements.txt`, `backend/Dockerfile`, `backend/alembic.ini`, and `backend/pytest.ini`.
- **Frontend:** all files under `frontend/src` (entry point, router, contexts, layout, shared components, 10 pages, API service, types, tests and styles), plus `package.json`, `vite.config.ts`, `tsconfig.json`, `index.html`, `Dockerfile`, and `nginx.conf`.
- **Project and operations:** `README.md`, `ARCHITECTURE.md`, `AGENT_WORKFLOW.md`, `HINDSIGHT_MEMORY_DESIGN.md`, `GEMINI_INTEGRATION.md`, `GROQ_INTEGRATION.md`, `DEMO_SCRIPT.md`, `TEST_REPORT.md`, `SECURITY_AUDIT_REPORT.md`, `.env.example`, `docker-compose.yml`, and `.gitignore`. The local `.env` was checked for variable names only; secret values are not reproduced.
- **Machine-readable extraction:** the FastAPI OpenAPI schema was generated without starting the server, and SQLAlchemy metadata plus the local SQLite table list were read directly. These checks produced the documented counts: **71 API endpoints**, **21 application tables** (22 SQLite tables including `alembic_version`), **29 features**, **8 agents**, **6 workflow pipelines**, **14 API route modules**, **10 frontend pages**, and **13 diagrams**. A second verification pass traced four earlier workflows plus the new narration/stock-video/assembly flow against the source code and corrected the document where needed.

The following automated checks were run during documentation work:

| Check | Command | Observed result |
|---|---|---|
| Backend tests | `cd backend && .venv/Scripts/pytest.exe -q` | **29 passed** in 82.39s; external Gemini, Groq, Hindsight, Edge TTS, and Coverr calls are mocked in tests |
| Frontend tests | `cd frontend && npm test` | **3 test files passed, 7 tests passed** |
| Frontend production build | `cd frontend && npm run build` | Passed (`tsc && vite build`); build warned that some chunks are larger than 500 kB |
| FFmpeg availability | `command -v ffmpeg` / `ffprobe` | Not installed on this host PATH, so live audio extraction, clip export, narration probing, and final video assembly were not exercised here |
| Docker runtime | `docker compose ps` | Docker daemon was not running, so the Docker Compose stack was not started or tested here |
| Live external services | — | Gemini, Hindsight, Groq, Edge TTS, and Coverr were not called with real credentials during this task; their behavior is documented from code, tests, and the existing security audit |

> **Verification note:** The documentation describes the code as written. Passing unit tests with mocked SDKs does not prove that a paid external API, a running Hindsight server, FFmpeg trimming, or the browser interface works in every environment. Check the "What was not verified" appendix before treating any behavior as production-proven.

### How to read this document

1. **Non-technical reader or evaluator:** read Chapter 1, Chapter 2, Chapter 5, and Chapter 15.
2. **New developer:** read Chapters 1–3 in order, then run the setup in Chapter 10, then study Chapters 6–9.
3. **Feature owner or tester:** use Chapter 4 for feature-by-feature behavior and Chapter 5 for end-to-end journeys.
4. **Backend developer:** focus on Chapters 6–9, especially the orchestrator, memory adapter, and API reference.
5. **Security reviewer or operator:** focus on Chapters 10–12 and Appendix B.

### Conventions used in this document

| Convention | Meaning |
|---|---|
| **Implemented** | The behavior exists in the current code and is reachable by a user or API caller. |
| **Partial** | Some parts exist, but a stated capability is limited or depends on an optional service. |
| **Not implemented** | The repository has no working code for this capability. Do not assume it exists from a roadmap or design note. |
| **Verified by code** | Confirmed by reading the implementation and/or its automated tests. |
| `Code style` | File paths, class names, function names, routes, and environment variables appear in monospace. |
| API prefix | Unless stated otherwise, every route starts with `/api/v1`. Example: `/auth/login` means `/api/v1/auth/login`. |
| "DB" | The application relational database: PostgreSQL in Docker, SQLite for local fallback. |
| "Hindsight" | The external persistent-memory service accessed through `hindsight-client`. |
| "LLM" | Large language model. In this project, the live generating model is Google Gemini unless a note says otherwise. |

> **Important accuracy note:** Older project notes (`GROQ_INTEGRATION.md`, parts of `TEST_REPORT.md`, and default text in some models) still mention Groq for text generation. The current code uses **Google Gemini** for all agent and script generation. Groq is used only for optional Whisper audio transcription in Video Intelligence. This document follows the current code. See Appendix C for the full discrepancy list.
