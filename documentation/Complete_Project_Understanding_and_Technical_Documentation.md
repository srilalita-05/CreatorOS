# Complete Project Understanding and Technical Documentation

**CreatorOS AI — memory-powered multi-agent operating system for content creators**

Version 1.0 — 19 December 2026

**Code basis:** Current working tree after commit 1255401 (`changed pexels to coverr`), with uncommitted Coverr backend/frontend/config changes at inspection time (Edge TTS + Coverr + FFmpeg assembly)

**Deliverables:** `Complete_Project_Understanding_and_Technical_Documentation.docx`, `.pdf`, and `.md` in `documentation/`

---

## Contents

- [Document Control](#document-control)
- [1. Project Introduction](#1-project-introduction)
  - [1.1 Project name and one-sentence summary](#11-project-name-and-one-sentence-summary)
  - [1.2 Project overview](#12-project-overview)
  - [1.3 Problem statement](#13-problem-statement)
  - [1.4 Why this project is needed](#14-why-this-project-is-needed)
  - [1.5 Main objectives](#15-main-objectives)
  - [1.6 Target users](#16-target-users)
  - [1.7 Real-world applications](#17-real-world-applications)
  - [1.8 Major capabilities](#18-major-capabilities)
  - [1.9 Technology stack and the role of each technology](#19-technology-stack-and-the-role-of-each-technology)
  - [1.10 What CreatorOS AI is not](#110-what-creatoros-ai-is-not)
- [2. Technology Stack and Why It Is Used Together](#2-technology-stack-and-why-it-is-used-together)
  - [2.1 Stack at a glance](#21-stack-at-a-glance)
  - [2.2 Why this combination fits the problem](#22-why-this-combination-fits-the-problem)
  - [2.3 Version notes](#23-version-notes)
- [3. Repository and Module Map](#3-repository-and-module-map)
  - [3.1 Top-level layout](#31-top-level-layout)
  - [3.2 Backend module map](#32-backend-module-map)
  - [3.3 Frontend module map](#33-frontend-module-map)
  - [3.4 Configuration, infrastructure, and documentation files](#34-configuration-infrastructure-and-documentation-files)
  - [3.5 How the layers connect: call chain examples](#35-how-the-layers-connect-call-chain-examples)
- [4. Complete Functionality Documentation](#4-complete-functionality-documentation)
  - [4.1 F01 — Creator registration](#41-f01-creator-registration)
  - [4.2 F02 — Sign-in and session restore](#42-f02-sign-in-and-session-restore)
  - [4.3 F03 — Demo account login and seeded workspace](#43-f03-demo-account-login-and-seeded-workspace)
  - [4.4 F04 — Logout and token revocation](#44-f04-logout-and-token-revocation)
  - [4.5 F05 — Creator onboarding and profile editing](#45-f05-creator-onboarding-and-profile-editing)
  - [4.6 F06 — Dashboard overview](#46-f06-dashboard-overview)
  - [4.7 F07 — Memory inspection and audit trail](#47-f07-memory-inspection-and-audit-trail)
  - [4.8 F08 — Before/After cross-session memory proof](#48-f08-beforeafter-cross-session-memory-proof)
  - [4.9 F09 — Manual memory tools: retain, recall, reflect, curate, clear](#49-f09-manual-memory-tools-retain-recall-reflect-curate-clear)
  - [4.10 F10 — Memory-aware idea discovery and decisions](#410-f10-memory-aware-idea-discovery-and-decisions)
  - [4.11 F11 — AI content generation and cross-platform adaptation](#411-f11-ai-content-generation-and-cross-platform-adaptation)
  - [4.12 F12 — Content editing, approval, section regeneration, and version history](#412-f12-content-editing-approval-section-regeneration-and-version-history)
  - [4.13 F13 — Feedback learning loop](#413-f13-feedback-learning-loop)
  - [4.14 F14 — Content Library: search, detail, duplicate warnings, reuse tips, lifecycle](#414-f14-content-library-search-detail-duplicate-warnings-reuse-tips-lifecycle)
  - [4.15 F15 — Scheduling content from the Library](#415-f15-scheduling-content-from-the-library)
  - [4.16 F16 — Smart Calendar management](#416-f16-smart-calendar-management)
  - [4.17 F17 — Agent Control Center and manual orchestration](#417-f17-agent-control-center-and-manual-orchestration)
  - [4.18 F18 — Video upload, audio extraction, and Whisper transcription](#418-f18-video-upload-audio-extraction-and-whisper-transcription)
  - [4.19 F19 — Timestamped transcript import](#419-f19-timestamped-transcript-import)
  - [4.20 F20 — Transcript-grounded clip analysis](#420-f20-transcript-grounded-clip-analysis)
  - [4.21 F21 — Clip boundary editing, FFmpeg export, and download](#421-f21-clip-boundary-editing-ffmpeg-export-and-download)
  - [4.22 F22 — Growth analytics overview and real metric logging](#422-f22-growth-analytics-overview-and-real-metric-logging)
  - [4.23 F23 — Performance Learning Agent](#423-f23-performance-learning-agent)
  - [4.24 F24 — Demo workspace reset](#424-f24-demo-workspace-reset)
  - [4.25 F25 — Offline structural preview mode](#425-f25-offline-structural-preview-mode)
  - [4.26 F26 — Workspace usage and integration/health diagnostics](#426-f26-workspace-usage-and-integrationhealth-diagnostics)
  - [4.27 F27 — Edge TTS audio narration and voiceover studio](#427-f27-edge-tts-audio-narration-and-voiceover-studio)
  - [4.28 F28 — Coverr stock video search and script scene extraction](#428-f28-coverr-stock-video-search-and-script-scene-extraction)
  - [4.29 F29 — AI Video Producer projects, background assembly, and final MP4 download](#429-f29-ai-video-producer-projects-background-assembly-and-final-mp4-download)
  - [4.30 Feature summary matrix](#430-feature-summary-matrix)
- [5. Complete User Flows](#5-complete-user-flows)
  - [5.1 Flow A — Visitor registers, onboards, and sees the dashboard](#51-flow-a-visitor-registers-onboards-and-sees-the-dashboard)
  - [5.2 Flow B — Returning creator signs in, session restores or expires](#52-flow-b-returning-creator-signs-in-session-restores-or-expires)
  - [5.3 Flow C — Evaluator uses the demo workspace and resets it](#53-flow-c-evaluator-uses-the-demo-workspace-and-resets-it)
  - [5.4 Flow D — Creator proves cross-session memory adaptation and uses manual memory tools](#54-flow-d-creator-proves-cross-session-memory-adaptation-and-uses-manual-memory-tools)
  - [5.5 Flow E — Creator discovers ideas and records accept/reject decisions](#55-flow-e-creator-discovers-ideas-and-records-acceptreject-decisions)
  - [5.6 Flow F — Creator generates a multi-platform package and adapts it](#56-flow-f-creator-generates-a-multi-platform-package-and-adapts-it)
  - [5.7 Flow G — Creator edits, regenerates a section, and approves content](#57-flow-g-creator-edits-regenerates-a-section-and-approves-content)
  - [5.8 Flow H — Creator gives feedback and sees it influence a later generation](#58-flow-h-creator-gives-feedback-and-sees-it-influence-a-later-generation)
  - [5.9 Flow I — Library search, approval, scheduling, and calendar management](#59-flow-i-library-search-approval-scheduling-and-calendar-management)
  - [5.10 Flow J — Creator uploads media, extracts audio, and transcribes with Groq Whisper](#510-flow-j-creator-uploads-media-extracts-audio-and-transcribes-with-groq-whisper)
  - [5.11 Flow K — Transcript import, clip analysis, timeline edit, export, and download](#511-flow-k-transcript-import-clip-analysis-timeline-edit-export-and-download)
  - [5.12 Flow L — Creator logs real performance and runs the Performance Learning Agent](#512-flow-l-creator-logs-real-performance-and-runs-the-performance-learning-agent)
  - [5.13 Flow M — Creator makes narration, finds stock clips, and assembles a final video](#513-flow-m-creator-makes-narration-finds-stock-clips-and-assembles-a-final-video)
  - [5.14 Cross-flow failure and recovery matrix](#514-cross-flow-failure-and-recovery-matrix)
- [6. System Architecture](#6-system-architecture)
  - [6.1 Architectural style](#61-architectural-style)
  - [6.2 High-level architecture](#62-high-level-architecture)
  - [6.3 Layer responsibilities](#63-layer-responsibilities)
  - [6.4 Configuration and runtime wiring](#64-configuration-and-runtime-wiring)
  - [6.5 Frontend architecture and request handling](#65-frontend-architecture-and-request-handling)
  - [6.6 Multi-agent orchestration](#66-multi-agent-orchestration)
  - [6.7 Request and data lifecycle](#67-request-and-data-lifecycle)
  - [6.8 Authentication and security architecture](#68-authentication-and-security-architecture)
  - [6.9 Data architecture overview](#69-data-architecture-overview)
  - [6.10 Deployment architecture](#610-deployment-architecture)
  - [6.11 Cross-cutting concerns](#611-cross-cutting-concerns)
- [7. Data Flow Diagrams and Data Movement](#7-data-flow-diagrams-and-data-movement)
  - [7.1 End-to-end data lifecycle](#71-end-to-end-data-lifecycle)
  - [7.2 Request data flow pattern](#72-request-data-flow-pattern)
  - [7.3 Persistent memory data flow](#73-persistent-memory-data-flow)
  - [7.4 Content generation, storage, and learning flow](#74-content-generation-storage-and-learning-flow)
  - [7.5 Video data flow](#75-video-data-flow)
  - [7.6 Narration, stock search, and AI Video Producer data flow](#76-narration-stock-search-and-ai-video-producer-data-flow)
  - [7.7 Analytics, feedback, and performance learning data flow](#77-analytics-feedback-and-performance-learning-data-flow)
  - [7.8 Data classification and retention summary](#78-data-classification-and-retention-summary)
  - [7.9 Data consistency and failure boundaries](#79-data-consistency-and-failure-boundaries)
- [8. Database Documentation](#8-database-documentation)
  - [8.1 Table inventory by domain](#81-table-inventory-by-domain)
  - [8.2 Ownership, keys, and referential rules](#82-ownership-keys-and-referential-rules)
  - [8.3 Detailed table reference](#83-detailed-table-reference)
  - [8.4 Migration history and schema creation](#84-migration-history-and-schema-creation)
  - [8.5 Data conventions and legacy discrepancies](#85-data-conventions-and-legacy-discrepancies)
- [9. Complete API Reference](#9-complete-api-reference)
  - [9.1 Conventions used by every endpoint](#91-conventions-used-by-every-endpoint)
  - [9.2 Endpoint index (71 operations)](#92-endpoint-index-71-operations)
  - [9.3 Authentication](#93-authentication)
  - [9.4 Onboarding](#94-onboarding)
  - [9.5 Dashboard](#95-dashboard)
  - [9.6 Demo](#96-demo)
  - [9.7 Health](#97-health)
  - [9.8 Memory](#98-memory)
  - [9.9 Content Studio and Library](#99-content-studio-and-library)
  - [9.10 Agents](#910-agents)
  - [9.11 Analytics and Learning](#911-analytics-and-learning)
  - [9.12 Smart Calendar](#912-smart-calendar)
  - [9.13 Video Intelligence](#913-video-intelligence)
  - [9.14 Audio Narration (Edge TTS)](#914-audio-narration-edge-tts)
  - [9.15 Stock Video Search (Coverr)](#915-stock-video-search-coverr)
  - [9.16 AI Video Production](#916-ai-video-production)
  - [9.17 API reference verification notes](#917-api-reference-verification-notes)
- [10. Setup, Configuration, and Execution Order](#10-setup-configuration-and-execution-order)
  - [10.1 Prerequisites](#101-prerequisites)
  - [10.2 Environment variables](#102-environment-variables)
  - [10.3 Local development setup](#103-local-development-setup)
  - [10.4 Docker Compose setup](#104-docker-compose-setup)
  - [10.5 Correct execution order for a first-time use](#105-correct-execution-order-for-a-first-time-use)
  - [10.6 Run tests and build checks](#106-run-tests-and-build-checks)
  - [10.7 Quick command reference](#107-quick-command-reference)
  - [10.8 Configuration failure notes](#108-configuration-failure-notes)
- [11. Error Handling, Failure Modes, and Troubleshooting](#11-error-handling-failure-modes-and-troubleshooting)
  - [11.1 Error-handling architecture](#111-error-handling-architecture)
  - [11.2 Status codes used by CreatorOS](#112-status-codes-used-by-creatoros)
  - [11.3 New media pipeline error behavior](#113-new-media-pipeline-error-behavior)
  - [11.4 Other error domains](#114-other-error-domains)
  - [11.5 How to read a failure in the UI](#115-how-to-read-a-failure-in-the-ui)
  - [11.6 Fast triage checklist](#116-fast-triage-checklist)
- [12. Security Review](#12-security-review)
  - [12.1 Security model at a glance](#121-security-model-at-a-glance)
  - [12.2 Security controls for the new media pipeline](#122-security-controls-for-the-new-media-pipeline)
  - [12.3 Existing audit findings and current status](#123-existing-audit-findings-and-current-status)
  - [12.4 Additional new risks and technical gaps](#124-additional-new-risks-and-technical-gaps)
  - [12.5 Pre-deployment security checklist](#125-pre-deployment-security-checklist)
- [13. Limitations, Technical Debt, and Future Improvements](#13-limitations-technical-debt-and-future-improvements)
  - [13.1 Product scope limitations](#131-product-scope-limitations)
  - [13.2 Media pipeline limitations](#132-media-pipeline-limitations)
  - [13.3 Existing workspace and platform limitations](#133-existing-workspace-and-platform-limitations)
  - [13.4 Priority improvements](#134-priority-improvements)
- [14. Glossary](#14-glossary)
- [15. Quick Reference Guide](#15-quick-reference-guide)
  - [15.1 URLs and ports](#151-urls-and-ports)
  - [15.2 Common commands](#152-common-commands)
  - [15.3 Environment variables (most important)](#153-environment-variables-most-important)
  - [15.4 Main API groups (71 routes)](#154-main-api-groups-71-routes)
  - [15.5 Key tables (21 mapped)](#155-key-tables-21-mapped)
  - [15.6 Feature-to-screen quick map](#156-feature-to-screen-quick-map)
  - [15.7 New media flow in one line](#157-new-media-flow-in-one-line)
  - [15.8 Where to look first when something fails](#158-where-to-look-first-when-something-fails)
- [Appendices](#appendices)
  - [Appendix A — Mermaid diagram sources](#appendix-a-mermaid-diagram-sources)
  - [Appendix B — Verification checklist and second verification pass](#appendix-b-verification-checklist-and-second-verification-pass)
  - [Appendix C — Discrepancy register (code vs older notes)](#appendix-c-discrepancy-register-code-vs-older-notes)
  - [Appendix D — Feature-to-code traceability](#appendix-d-feature-to-code-traceability)
  - [Appendix E — File and function traceability (quick index)](#appendix-e-file-and-function-traceability-quick-index)

---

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

# 1. Project Introduction

## 1.1 Project name and one-sentence summary

**CreatorOS AI** is a full-stack, memory-powered, multi-agent content workspace. A creator describes their niche, audience, language, tone, platforms, and goals once. CreatorOS stores that identity in a relational database and in an isolated persistent-memory bank. It then uses a team of specialized AI agents to suggest ideas, write scripts, adapt content for different social platforms, analyze video transcripts for short clips, plan an internal calendar, label performance data honestly, and learn from the creator's feedback across sessions.

The project tagline is: **"Your AI creator partner that learns and grows with you."**

## 1.2 Project overview

CreatorOS AI is made of three main parts:

1. **A React single-page application (SPA)** that runs in the browser. It provides the sign-in screen, onboarding wizard, dashboard, content studio, memory inspector, agent control center, video studio, content library, calendar, and analytics pages.
2. **A FastAPI backend** that exposes 71 REST endpoints under `/api/v1`. It validates requests, checks the logged-in user, applies ownership rules, runs business logic, calls external AI and memory services, and reads or writes the relational database.
3. **Supporting services and storage:** PostgreSQL or SQLite for permanent application data, Hindsight for persistent creator memories, Google Gemini for structured AI generation, optional Groq Whisper for video/audio transcription, Microsoft Edge TTS for neural narration, Coverr for licensed stock-video search and clips, and FFmpeg for audio extraction, clip trimming, and final video assembly.

The key idea is **continuity**. A generic chat assistant starts every conversation with no knowledge of the creator. CreatorOS instead performs a memory cycle:

```text
Onboarding / feedback / decisions
        → stored as facts and lessons
        → recalled before new generation
        → injected into agent prompts
        → new drafts reflect the creator's preferences
        → new feedback is retained again
```

That loop is visible in the user interface. Every generated content item shows a **"How memory shaped this"** badge, and every multi-agent run shows an **Agent Execution Trace** with the agents that ran, their timing, token counts, and whether Hindsight recall and retain succeeded.

## 1.3 Problem statement

Independent content creators usually work across several platforms and tools. They must repeatedly explain the same context to AI assistants: who they are, who their audience is, what language and tone they use, what topics to avoid, what worked before, and what failed. This creates several practical problems:

- **Creative amnesia:** generic AI tools forget previous feedback, so the creator corrects the same issues again and again.
- **Generic output:** without audience and voice context, AI output sounds like corporate marketing instead of the creator's own style (for example, conversational Telugu-English for college students).
- **Platform mismatch:** copy-pasting the same caption to YouTube, Instagram, LinkedIn, and X produces poor results because each platform has a different format, length, and reader expectation.
- **Scattered content assets:** ideas, drafts, versions, schedules, feedback, and analytics live in different places, or not in any system at all.
- **Long-form video repurposing is slow:** finding short, high-value clip moments in a long video requires reading or listening to the whole transcript and choosing accurate timestamps.
- **Turning a script into a finished narrated video is multi-tool work:** recording voiceover, finding licensed footage, trimming clips to the script length, and exporting a correctly sized vertical or horizontal video usually requires several separate tools.
- **Dishonest AI demos:** some tools claim that content was published, that analytics are live, or that memory is stored when no such integration exists. This destroys trust.

CreatorOS addresses these problems with persistent per-user memory, an explicit multi-agent workflow, versioned content records, transcript-grounded video clips, and deliberate honesty rules. When an external service or external publication channel is not available, the system says so instead of pretending.

## 1.4 Why this project is needed

CreatorOS is needed because the value of an AI assistant for a creator depends on **context that survives time**. A creator's preferences are durable assets. The language they speak with their audience, the examples that resonate, and the topics they reject should not be retyped for every request.

The project also demonstrates a practical architecture for combining:

- deterministic application logic (authentication, ownership, SQL persistence, versioning, validation),
- probabilistic AI generation (structured JSON outputs from Gemini),
- external long-term memory (Hindsight banks per user), and
- honest fallback behavior when optional integrations are missing.

This combination is useful well beyond a hackathon demonstration. It is a template for any assistant that must remember a user across sessions while still giving the user control over what is remembered.

## 1.5 Main objectives

The project's objectives, as supported by the current implementation, are:

1. **Remember each creator separately.** Give every user a dedicated Hindsight bank named `{prefix}_user_{id}` and store matching relational profile and feedback records.
2. **Turn one idea into platform-native content.** Generate a core script and adapt it for Instagram, YouTube, LinkedIn, X, and Facebook with distinct hooks, formats, calls to action, and hashtags.
3. **Coordinate specialized agents instead of one giant prompt.** Use a state-machine orchestrator that selects only the agents needed for a workflow and passes structured JSON handoffs between them.
4. **Learn from feedback.** Store ratings, verdicts, and corrective directives, convert them into lessons, and recall them in later generations.
5. **Repurpose long-form video safely.** Base clip timestamps only on real transcript segments, let the creator edit boundaries, and export a real MP4 clip with FFmpeg when a source file and FFmpeg are available.
6. **Manage the content lifecycle.** Provide drafts, approval, version history, search and filters, duplicate warnings, reuse suggestions, internal scheduling, and labelled analytics.
7. **Turn scripts into narrated stock-footage videos.** Generate MP3 voiceover with Edge TTS, suggest scene queries, search Coverr for clips, and assemble a finished MP4 with background FFmpeg rendering and preserved attribution.
8. **Make memory transparent and governable.** Let the creator inspect stored memories, perform retain/recall/reflect operations, invalidate inaccurate memories, clear the memory bank, and see a before/after demonstration of adaptation.
9. **Be honest about capabilities.** Distinguish internal scheduling from external publication, label sample analytics, report Hindsight/Gemini/Groq/FFmpeg status truthfully, and avoid inventing timestamps or metrics.

## 1.6 Target users

| User type | Needs | How CreatorOS serves them |
|---|---|---|
| **Solo content creator** | Faster idea generation, scripts, and platform adaptations that match their voice | Onboarding profile, Studio generation, feedback loop, Library and Calendar |
| **Bilingual or regional creator** | Content in a specific language mix, such as Telugu-English or Hinglish, with local examples | Preferred language and tone fields, memory directives, language override in Studio |
| **Video creator or podcaster** | Turn long recordings into short clips without manually scanning the whole transcript | Video upload, Whisper transcription or transcript import, transcript-grounded clips, FFmpeg export |
| **Faceless or stock-footage creator** | Produce narrated videos with licensed visual footage without filming | Edge TTS narration, scene extraction, Coverr search, AI Video Producer background assembly |
| **Student or early-career creator** | Practical templates and examples without heavy jargon | Niche/audience fields, demo workspace built around a student AI creator |
| **Content team member or editor** | Review drafts, history, and brand consistency | Content Library versions, Brand Voice agent output, Agent traces |
| **Evaluator or judge** | Understand and test the memory claim quickly with realistic sample data | One-click demo account, seeded workspace, Before/After memory proof, reset control |
| **Developer or operator** | Clear setup, diagnostics, and safe configuration | Health endpoint, status endpoints, `.env.example`, Docker Compose, test suites |

There is **no admin role**, no team/organisation hierarchy, and no billing administrator in the current code. The only special account flag is `is_demo`, which allows the demo user to reset its own workspace.

## 1.7 Real-world applications

- **Creator coaching and personal brand management:** keep a consistent voice while producing more drafts.
- **Content repurposing agency:** convert a client's long videos and webinars into platform packages and short clips.
- **Student and educator creator workflows:** turn lectures, notes, and exam topics into short educational content.
- **Regional-language media:** preserve code-switching and local examples that generic tools flatten into formal English.
- **Marketing teams with multiple creators:** the data model isolates each user; a future team layer could be added without changing the core memory pattern.
- **Demonstration and teaching:** the project is a compact example of FastAPI, React, SQLAlchemy, multi-agent orchestration, external memory, and honest fallback design.

## 1.8 Major capabilities

| Capability | Status | Short description |
|---|---|---|
| Account registration, login, logout revocation | Implemented | Bcrypt passwords, HS256 JWT with `jti`, revoked-token check on every protected request |
| Four-step creator onboarding | Implemented | Saves profile, preferences, social targets, and retains an onboarding fact in Hindsight |
| Dashboard overview | Implemented | Shows profile, ideas, schedule, recent runs, recent content, memory status, usage, and integration status |
| Per-user Hindsight memory | Implemented; depends on Hindsight server | Bank isolation, retain, recall, reflect, list, curate/invalidate, clear, audit trail, credential sanitization |
| Before/After cross-session proof | Implemented | Runs a stateless baseline, stores feedback, recalls it, and generates a memory-adapted second answer |
| Memory-aware idea discovery | Implemented | Research and strategy agents create ideas; accept/reject decisions are retained in memory |
| Content generation and platform adaptation | Implemented | Gemini agents generate a script and platform-native packages saved as draft content items |
| Editing, section regeneration, version history | Implemented | Manual edits and regenerations create numbered `ContentVersion` snapshots |
| Feedback learning loop | Implemented | Ratings and directives stored as `ContentFeedback` and retained in Hindsight for later recall |
| Content Library | Implemented | Search, platform/status filters, detail view, duplicate warning, reuse suggestion, approve/archive/delete, schedule |
| Smart Calendar | Implemented (internal only) | Add, move by one day, delete, weekly/monthly horizon; blocks fake external publication states |
| Agent Control Center | Implemented | Agent catalog, workflow selection, manual orchestration, handoff details, run history |
| Video upload and transcription | Implemented; FFmpeg/Groq optional | Validated upload, duration probe, audio extraction, Whisper transcript or honest unavailable status |
| Timestamped transcript import | Implemented | Creates a transcript-ready video record without FFmpeg or a media file |
| Clip discovery and timeline editing | Implemented | Transcript-grounded clips with clamped timestamps, editable bounds, recomputed excerpt |
| Clip export and download | Implemented; needs FFmpeg and source file | Real MP4 trim via FFmpeg; download is gated on a ready exported file |
| Edge TTS audio narration | Implemented; needs outbound network | Select voice/rate, generate, regenerate, preview, and download MP3; linked to a content item and usable in video projects |
| Stock video search and scene extraction | Implemented; search needs `COVERR_API_KEY` | Gemini or keyword scene queries; Coverr clip search with attribution; browser displays Coverr previews |
| AI Video Producer and final MP4 assembly | Implemented; needs FFmpeg, audio, Coverr clips | Project drafts, selected clips, background render with progress, preview/download, preserved attribution |
| Growth analytics | Implemented | Real vs. sample data labeling, totals, platform distribution, trends, manual real-metric logging |
| Performance Learning Agent | Implemented | Synthesizes feedback and analytics into lessons and a revised strategy |
| Demo workspace | Implemented | Seeded creator with content, feedback, schedule, sample analytics, transcript, clips, and run; own-account reset |
| Offline preview fallback | Implemented (explicit toggle) | Uses clearly labelled structural preview output when Gemini is missing, only when the caller opts in |
| External social publishing | **Not implemented** | No OAuth or posting API integration exists |
| Billing and quota enforcement | **Not implemented** | Plans are seeded and shown, but no payment or quota enforcement code exists |

## 1.9 Technology stack and the role of each technology

| Layer | Technology found in the repository | Actual role in CreatorOS |
|---|---|---|
| Browser UI | **React 19** | Builds the interactive single-page interface (forms, tabs, lists, editors, charts); no server-side rendering |
| UI language | **TypeScript** (strict mode) | Adds static types to components and API payloads; `npm run build` runs `tsc` first |
| Build tool | **Vite 8** with `@vitejs/plugin-react` | Serves the app in development at port 5173, proxies `/api` to port 8000, and builds production assets into `dist/` |
| Styling | **Tailwind CSS v4** with `@tailwindcss/vite` | Utility-first styling and custom glass-panel classes defined in `index.css`; dark navy visual theme |
| UI motion and icons | **Framer Motion**, **Lucide React** | Entrance animations and icons on pages such as Auth and Dashboard |
| Routing | **React Router 7** | Client-side routes (`/auth`, `/onboarding`, `/dashboard`, `/studio`, `/memory`, `/agents`, `/video`, `/library`, `/calendar`, `/analytics`); unknown paths redirect to `/dashboard` |
| Charts | **Recharts** | Renders the views/saves area chart and platform distribution bar chart on the Growth & Learning page |
| HTTP client | **Axios** | Sends JSON and multipart requests, adds `Authorization: Bearer <token>` from `localStorage`, applies a 45-second timeout |
| Backend framework | **FastAPI** | Routes HTTP requests, validates payloads with Pydantic, injects database/auth dependencies, exposes OpenAPI docs at `/docs` |
| Backend server | **Uvicorn** (`uvicorn[standard]`) | Runs the ASGI app; Docker command runs migrations then Uvicorn on port 8000 |
| Data validation | **Pydantic v2** and **pydantic-settings** | Validates request bodies and query bounds; loads environment variables from `backend/.env` and root `.env`; rejects weak production JWT secrets |
| ORM | **SQLAlchemy 2.0** | Maps Python classes to relational tables and runs parameterised queries through sessions |
| Migrations | **Alembic** | Creates and upgrades schema revisions; Docker startup runs `alembic upgrade head` |
| Database | **PostgreSQL 18** (`pgvector/pgvector:pg18`) in Docker; **SQLite** fallback locally | Stores users, creator profile, content, versions, feedback, agent runs/messages, memory audit events, videos, clips, schedules, analytics, usage, plans, and revoked tokens |
| Authentication | **python-jose** HS256 JWT, **bcrypt** (cost 12), FastAPI `HTTPBearer` | Hashes passwords, issues and verifies tokens, checks revocation, protects routes |
| File upload parsing | **python-multipart** | Lets FastAPI accept multipart video/audio uploads |
| Primary AI | **`google-genai`** SDK → Google Gemini API, default `gemini-3.1-flash-lite` | Produces all structured agent outputs and section regenerations; model ID is configurable and can be validated against `models.list()` |
| Optional audio AI | **`groq`** SDK → Groq Whisper `whisper-large-v3-turbo` | Transcribes extracted audio (or uploaded audio) into timestamped segments; not used for agent text generation in current code |
| Persistent memory | **`hindsight-client`** → Hindsight server | Stores, recalls, reflects on, lists, edits, and clears creator memories in per-user banks |
| Edge TTS client | **`edge-tts`** SDK → Microsoft Edge online speech service | Lists neural voices, synthesizes narration MP3s with rate/pitch control and boundary timing; no API key |
| Coverr stock video | Coverr Stock Videos API via **`httpx`** (`x-api-key` header), Coverr/CDN-hosted previews in browser | Searches stock clips, normalizes resolution metadata, streams safe downloads with SSRF/host/size checks, sends non-fatal download telemetry, and records `Videos by Coverr` attribution. `httpx` is used only for this integration, not for Gemini, Groq, or Hindsight |
| Video processing | **FFmpeg / ffprobe** subprocesses | Reads duration, extracts MP3 audio, trims clips to MP4, and assembles narration plus stock clips into a final MP4; installed in the backend Docker image, optional on a local host |
| Frontend production server | **nginx 1.27 Alpine** | Serves built static files, falls back to `index.html`, proxies `/api/` to `backend:8000`, sets security headers and a 100 MB upload body limit |
| Containers | **Docker Compose** | Runs postgres, hindsight, backend, and frontend on a shared network with named volumes |
| Backend tests | **pytest**, **pytest-asyncio**, FastAPI `TestClient` | Runs 29 tests with isolated SQLite databases and mocked external SDKs |
| Frontend tests | **Vitest**, **React Testing Library**, **jsdom** | Runs 7 tests across 3 files (CreatorOSPages, Phase1, VideoProducer): auth/session page, memory badge/pages, agent pipeline graph, and Video Producer workspace |
| Evaluation script | Python script using Gemini and Hindsight directly | Compares stateless generation with the memory-enabled workflow on three tasks; exits with a skipped status when Gemini is not configured |

> **No library should be treated as proof of a feature.** For example, `httpx` is installed but is not the transport used by the Gemini or Hindsight SDKs; React Router exists, but there is no server-side route guard beyond the client `ProtectedRoute`; Alembic exists, but `Base.metadata.create_all()` also runs at startup. Each behavior is described from its actual implementation in later chapters.

## 1.10 What CreatorOS AI is not

To prevent wrong assumptions, note these boundaries of the current implementation:

- It is **not** a social media scheduler that publishes to real platforms. Calendar entries are internal plans only.
- It is **not** a live social analytics connector. Metrics are either manually entered by the creator or seeded demo samples.
- It is **not** a general autonomous agent with tool execution. The Gemini agents only generate structured text/JSON; they do not run external tools or take actions on the user's behalf. Separate backend services (not agents) call Edge TTS, Coverr, and FFmpeg when the creator explicitly requests narration, stock search, or video render.
- It is **not** a billing system. Subscription plans exist in the database and are displayed, but no payment flow or usage enforcement exists.
- It is **not** an admin console. There is no admin role, user management screen, or moderation interface.
- It is **not** a real-time streaming interface. All AI calls are request/response and the frontend waits for the full response.

# 2. Technology Stack and Why It Is Used Together

## 2.1 Stack at a glance

```text
Browser
  React 19 + TypeScript + Vite + Tailwind + React Router + Recharts + Axios
        │  HTTP/JSON or multipart, Authorization: Bearer JWT
        ▼
nginx (Docker, port 3000)  or  Vite dev server + proxy (port 5173)
        │  /api/ → backend:8000  or  localhost:8000/api
        ▼
FastAPI (port 8000)
  Routes → dependencies/security → Pydantic → services/orchestrator → SQLAlchemy
        │                         │                         │
        ▼                         ▼                         ▼
  PostgreSQL/SQLite       Hindsight server        Gemini API / Groq Whisper / FFmpeg
                          Edge TTS / Coverr API (media production)
```

## 2.2 Why this combination fits the problem

- **React SPA + FastAPI** gives a clear split between interface and business rules. The browser never holds API keys or database credentials.
- **Relational storage** fits structured ownership and lifecycle data: users own content items, items have versions and feedback, videos have transcripts and clips, and runs have ordered messages. Foreign keys and `user_id` filters make ownership explicit.
- **Hindsight** fits fuzzy, language-like memory (preferences, lessons, decisions) that does not map neatly to fixed columns. It is kept separate from the relational database and accessed through one adapter.
- **Gemini structured output** fits multi-step content generation where each agent must return a predictable JSON shape. Pydantic response models validate every output before it is stored or displayed.
- **Groq Whisper + FFmpeg** are isolated to the video pipeline. If they are absent, the user can still import a timestamped transcript and use analysis, editing, and scheduling features.
- **Docker Compose** bundles Postgres, Hindsight, backend, and the nginx-served frontend for repeatable setup; SQLite plus local Python/Node remains available for lightweight development.
- **Explicit status fields and audit tables** (`MemoryEvent`, `AgentRun`, `AgentMessage`, `ContentVersion`, `ContentFeedback`, `is_sample_demo`, `hindsight_synced`) make the system observable. A developer can reconstruct what happened instead of guessing.

## 2.3 Version notes

The dependency versions below come from the repository manifests. Ranges such as `>=` leave room for newer releases.

| Component | Declared version / range | Notes |
|---|---|---|
| Python (Docker) | `python:3.11-slim` | The README asks for Python 3.11+; the local machine's virtual environment reported Python 3.14.4 during this task |
| Backend dependencies | `fastapi>=0.115.0`, `sqlalchemy>=2.0.35`, `alembic>=1.13.0`, `pydantic>=2.9.0`, `google-genai>=1.0.0`, `groq>=0.11.0`, `hindsight-client>=1.0.0`, `httpx>=0.27.0`, `edge-tts>=7.0.0` | Installed versions on this machine are whatever the local virtual environment resolved; no lock file is present for pip |
| Node (Docker frontend build) | `node:22-alpine` | Local machine used Node 24.15.0 / npm 11.12.1 |
| Frontend libraries | React `^19.3.1`, Vite `^8.4.3`, TypeScript `~7.0.2`, Tailwind `^4.3.5`, React Router `^7.18.8`, Axios `^1.22.0`, Recharts `^3.11.3`, Vitest `^5.1.2` | `package-lock.json` is present, so `npm ci` is repeatable in Docker; local `npm install` was used per README |
| Database image | `pgvector/pgvector:pg18` | Hindsight stores its own data in a separate `hindsight` schema in the same Postgres instance |
| Hindsight image | `ghcr.io/vectorize-io/hindsight:latest` | Floating tag; pin a digest or version for production repeatability |
| nginx | `nginx:1.27-alpine` | Reverse proxy and static file server for the built frontend |

# 3. Repository and Module Map

## 3.1 Top-level layout

```text
CreatorOS/
├── backend/                         FastAPI application and database migrations
│   ├── app/
│   │   ├── main.py                  App creation, lifespan, CORS, error handler, router registration
│   │   ├── core/                    Config, DB engine/session, security, rate limit, logging redaction
│   │   ├── models/                  SQLAlchemy ORM models (21 tables, incl. media_production.py)
│   │   ├── schemas/                 Pydantic request/response and agent output contracts (incl. media_production.py)
│   │   ├── api/routes/              14 route modules (71 endpoints)
│   │   ├── services/                9 service modules: auth, onboarding, dashboard, demo, plan seeding,
│   │   │                            video helpers, Edge TTS, Coverr stock video, FFmpeg assembly
│   │   ├── agents/                  BaseAgent + 8 specialized agents
│   │   ├── workflows/orchestrator.py State-machine multi-agent orchestration
│   │   ├── memory/hindsight_service.py Hindsight adapter, bank isolation, fallback, audit
│   │   ├── llm/                     GeminiService and GroqService clients
│   │   └── tests/                   Pytest suite (29 tests across 8 phase files)
│   ├── alembic/                     Migration environment and three revisions
│   ├── scripts/evaluate_memory_vs_stateless.py  Live evaluation script
│   ├── requirements.txt, Dockerfile, alembic.ini, pytest.ini
│   ├── uploads/                     Uploaded source files (runtime, gitignored)
│   ├── processed_clips/             Exported clips, audio/ narration MP3s, assembled/ final MP4s (runtime)
│   └── creatoros_local.db           Local SQLite database (runtime, gitignored)
├── frontend/                        React + TypeScript SPA
│   ├── src/
│   │   ├── main.tsx, App.tsx        Entry point and route table
│   │   ├── contexts/                AuthContext, ToastContext
│   │   ├── components/              ProtectedRoute, MemoryUsedBadge, AgentPipelineGraph,
│   │   │                            AudioNarrationPanel, VideoProducerStudio
│   │   ├── layouts/AppShell.tsx     Sidebar, header, mobile navigation
│   │   ├── pages/                   10 pages (Auth, Onboarding, Dashboard, Studio, Memory, Agents, Video, Library, Calendar, Analytics)
│   │   ├── services/api.ts          Axios client, token interceptor, error extractor, authorized blob/download helpers
│   │   ├── types/api.ts             TypeScript interfaces for API data
│   │   └── test/                    Vitest tests
│   ├── package.json, package-lock.json, vite.config.ts, tsconfig.json, index.html
│   ├── Dockerfile, nginx.conf
├── docs/PRESENTATION_OUTLINE.md     Existing presentation notes
├── documentation/                   This documentation deliverable
├── README.md, ARCHITECTURE.md, AGENT_WORKFLOW.md, GEMINI_INTEGRATION.md, GROQ_INTEGRATION.md
├── HINDSIGHT_MEMORY_DESIGN.md, DEMO_SCRIPT.md, TEST_REPORT.md, SECURITY_AUDIT_REPORT.md
├── THIRD_PARTY_NOTICES.md
├── .env.example                     Safe template; real .env is gitignored
├── .gitignore
└── docker-compose.yml               PostgreSQL, Hindsight, backend, frontend
```

> **Folder note:** `backend/uploads/`, `backend/processed_clips/`, `backend/creatoros_local.db`, `.venv/`, `node_modules/`, and `frontend/dist/` are runtime or build artifacts. They are not application source. The `.gitignore` excludes them, but there is **no `.dockerignore` file**, so a local Docker build can send those folders into the build context (see Chapter 13).

## 3.2 Backend module map

### 3.2.1 Application entry and core

| File | Purpose | Receives / processes / returns | Communicates with | Main features |
|---|---|---|---|---|
| `backend/app/main.py` | Creates `FastAPI`, configures logging redaction (including `COVERR_API_KEY`), lifespan startup, CORS, generic 500 handler, registers 14 routers under `/api/v1` | On startup: creates upload, clip, audio, and assembled-video folders, calls `Base.metadata.create_all`, seeds subscription plans. On request: routes to routers; unhandled exceptions become a generic 500 JSON | Settings, database, all routers, `plan_seed`, `logging_utils` | All API features; app startup; error safety |
| `backend/app/core/config.py` | Pydantic Settings loaded from `backend/.env` then root `.env` (environment variables also apply); default values; production JWT check | Reads env values; exposes `cors_origins_list`, `max_upload_bytes`; includes upload/video/audio export paths, Edge TTS settings, Coverr key/base URL/timeout/cache, stock clip cap, and rate-limit buckets; raises at startup in production if JWT secret is weak | Every backend module reads `settings` | Configuration, CORS, uploads, AI/memory/media keys, narration, stock video, assembly, auth |
| `backend/app/core/database.py` | SQLAlchemy engine/session factory; enables SQLite foreign keys; defines `Base` and `get_db` dependency | Opens/closes sessions per request; `get_db` yields a session | Models, routes, services | All DB reads/writes |
| `backend/app/core/security.py` | Bcrypt hash/verify, JWT create/decode, `get_current_user` | Reads Bearer token; verifies signature/expiry using `JWT_SECRET_KEY` and configured algorithm; checks `RevokedToken.jti`; loads active `User` | `users`, `revoked_tokens`, routes via dependency | Registration, login, every protected endpoint, logout revocation |
| `backend/app/core/rate_limit.py` | In-memory sliding-window limiter keyed by `scope:client_host` | `check()` raises 429 when a key reaches its limit in 60 seconds; dependency factory wires limits for auth/demo, AI, and media buckets | 16 limited routes: auth/demo, content/agents/memory/video/AI actions, audio generate/regenerate (`media_tts`, 60/min), stock search/extract (`media_stock`, 60/min), and video render (`media_render`, 30/min via AI limit) | Brute-force and AI/media-abuse throttling (with limitations) |
| `backend/app/core/logging_utils.py` | `SecretRedactingFilter` and `configure_logging` | Scrubs `Bearer ...`, `AIza...`, `gsk_...`, `hsk_...`, URL parameters named `api_key`/`key`/`token`, and configured secret strings (Gemini, Groq, Hindsight, JWT, Coverr) from log messages/args | Used in `main.py`; SDK/service clients log under `creatoros.*` logger hierarchy | Log hygiene |

### 3.2.2 API route modules

All routes are registered with prefix `/api/v1`. Every module except public auth/health/demo entry points uses `Depends(get_current_user)`.

| Route module | Prefix | Endpoints | Responsibility | Main tables / services |
|---|---|---:|---|---|
| `api/routes/health.py` | `/health` | 1 | Public readiness snapshot: DB, Gemini, Groq Whisper, Hindsight, FFmpeg, Edge TTS flag, Coverr key presence | `SELECT 1`, Hindsight health, FFmpeg check, settings flags |
| `api/routes/auth.py` | `/auth` | 4 | Register, login, logout (token revocation), current user | `users`, `revoked_tokens`, `subscription_plans`; security helpers |
| `api/routes/onboarding.py` | `/onboarding` | 2 | Read/save creator profile, prefs, social accounts; retain onboarding fact | `creator_profiles`, `creator_preferences`, `social_accounts`, `users`; Hindsight |
| `api/routes/dashboard.py` | `/dashboard` | 1 | Aggregate profile, ideas, schedule, runs, content, memory status, usage, integration flags | `dashboard_service`; many tables read-only |
| `api/routes/memory.py` | `/memory` | 10 | Status, model status, inspect, retain, recall, reflect, curate (`PATCH /{memory_id}`), clear, Before/After proof | `hindsight_service`, `content_feedback`, `creator_preferences`, `memory_events`; Gemini |
| `api/routes/agents.py` | `/agents` | 4 | Agent catalog/workflows, manual orchestration, run history/detail | `creator_orchestrator`, `agent_runs`, `agent_messages` |
| `api/routes/content.py` | `/content` | 12 | Idea generation/listing/decision, content generation, section regeneration, library CRUD, detail, feedback, learning history | `content_ideas`, `content_items`, `content_versions`, `content_feedback`; orchestrator, Hindsight, Gemini |
| `api/routes/video.py` | `/video` | 9 | Capabilities, upload, transcript import, analysis, clip edit/export/download, list/detail | `uploaded_videos`, `video_transcripts`, `video_clips`, `usage_records`; Groq, orchestrator, FFmpeg |
| `api/routes/audio.py` | `/audio` | 7 | Edge TTS voices, generate/regenerate narration, list/get, stream/download MP3, delete | `generated_audio`, `usage_records`, `content_items`; `tts_service`, `probe_duration_seconds` |
| `api/routes/stock_video.py` | `/stock-videos` | 3 | Capabilities, Coverr stock search, script-to-scene query extraction | `stock_video_service` (Coverr client, Gemini scene fallback), `content_items` |
| `api/routes/video_studio.py` | `/video-studio` | 8 | Capabilities, projects list/create/get/patch/delete, background render, final file preview/download | `video_projects`, `generated_audio`, `content_items`, `usage_records`; stock validation, FFmpeg assembly, in-process background task |
| `api/routes/calendar.py` | `/calendar` | 4 | List schedule, create, update, delete with external-publication guard | `content_schedules`, `content_items`, `creator_preferences` |
| `api/routes/analytics.py` | `/analytics` | 3 | Overview with real/sample labels, log a real metric, run performance learning | `analytics_records`, `content_schedules`, `content_items`, `content_feedback`; orchestrator |
| `api/routes/demo.py` | `/demo` | 3 | Demo info, demo login/seed, demo reset (demo user only) | `demo_service`, `users` and all demo-owned tables; Hindsight clear/retain |

### 3.2.3 Models, schemas, services, memory, and LLM clients

| Area | Files | Purpose |
|---|---|---|
| ORM models | `models/user.py`, `creator.py`, `content.py`, `agent_memory.py`, `video.py`, `analytics.py`, `media_production.py`, `models/__init__.py` | Define 21 tables and relationships, including `generated_audio` and `video_projects`. `__init__.py` imports all models so metadata and Alembic see them. |
| Pydantic schemas | `schemas/auth.py`, `onboarding.py`, `dashboard.py`, `memory.py`, `agent.py`, `content.py`, `video.py`, `calendar_analytics.py`, `media_production.py` | Request validation, response serialization, and agent structured-output contracts, including narration, stock clip, search response, scene extraction, and video project models. |
| Auth service | `services/auth_service.py` | Duplicate-email check, bcrypt hashing, user creation with Free plan, credential authentication, token response mapping. |
| Onboarding service | `services/onboarding_service.py` | Create/update profile and preferences; create/update social accounts; set `onboarding_completed`; read combined onboarding response. |
| Dashboard service | `services/dashboard_service.py` | Build dashboard payload from scoped queries; resolve FFmpeg/ffprobe (including WinGet lookup on Windows); derive memory/usage/integration summaries including `edge_tts_available: true` and `coverr_configured`. |
| Plan seeding | `services/plan_seed.py` | Insert `free`, `creator_pro`, and `studio` plans if missing; return the Free plan. Called at startup and during registration/demo seeding. |
| Demo service | `services/demo_service.py` | Reset or seed the demo user and sample data; issue demo token; retain initial demo memory. |
| Video service | `services/video_service.py` | Validate extension/MIME/size/empty, UUID storage and traversal guard, `ffprobe` duration (`probe_duration_seconds`), audio extraction, FFmpeg clip trim. |
| TTS service | `services/tts_service.py` | Edge TTS voice catalog (one-hour cache, stale cache fallback), text/voice/rate/pitch validation, MP3 streaming to temp file and atomic replace, boundary-duration estimate, safe file deletion. |
| Stock video service | `services/stock_video_service.py` | Provider registry (active `coverr`), Coverr search with hourly cache and normalization, scene extraction (Gemini + keyword fallback), URL/HTTPS/host validation, DNS/SSRF check, capped streaming download with telemetry ping. |
| Video assembly service | `services/video_assembly_service.py` | Timeline planning (trim water-fill, looping, crossfade/concat), ffprobe stream check, FFmpeg assembly, atomic output, safe output deletion. |
| Hindsight adapter | `memory/hindsight_service.py` | Bank naming, health, create bank, retain/recall/reflect, list memories, curate, clear, local relational fallback, audit events, sanitization. |
| Gemini client | `llm/gemini_client.py` | Central structured generation with Pydantic `response_schema`, retries, timeouts, model validation, typed errors, token/latency logging. |
| Groq client | `llm/groq_client.py` | Optional structured text client (present but unused by agents) and Whisper transcription; model validation, retries, typed errors. |
| Orchestrator | `workflows/orchestrator.py` | Workflow definitions, agent registry, run state machine, memory recall/reflect/retain, handoff persistence, usage records, serialization. |
| Agents | `agents/base.py` plus eight agent files | Shared execution context and structured-run helper; specialized prompts, output models, offline fallback builders, post-validation. |
| Tests | `app/tests/conftest.py` and eight phase test files (`test_phase1_auth_onboarding.py` through `test_phase8_video_assembly.py`) | Isolated SQLite per test, dependency override, mocked SDKs/services, covering auth/onboarding/memory/agents/content/video/calendar/analytics/demo plus audio TTS, Coverr stock search, and video assembly. |
| Evaluation script | `scripts/evaluate_memory_vs_stateless.py` | Live comparison script; skips with an explicit message when `GEMINI_API_KEY` is missing. |

### 3.2.4 The eight agents and six workflows

| Agent class / registry name | Main output | Used in workflows |
|---|---|---|
| `CreatorIntelligenceAgent` | Profile summary, audience, style, constraints, confidence, evidence | `idea_discovery`, `script_generation`, `cross_platform_campaign`, `full_autonomous_pipeline`, `video_repurposing` |
| `ResearchTrendAgent` | Topic opportunities, content gaps, honest source disclaimer | `idea_discovery`, `full_autonomous_pipeline` |
| `ContentStrategyAgent` | Pillars, weekly themes, platform priorities, formats, cadence, anti-repetition notes | `idea_discovery`, `full_autonomous_pipeline`, `performance_learning` |
| `ScriptWriterAgent` | Title, hook, story beats, full script, examples, CTA, duration, language | `script_generation`, `cross_platform_campaign`, `full_autonomous_pipeline` |
| `PlatformAdaptationAgent` | One package per requested platform | `cross_platform_campaign`, `full_autonomous_pipeline` |
| `BrandVoiceAgent` | Brand score, tone/vocabulary/language/audience checks, issues, corrections, approval flag | `script_generation`, `cross_platform_campaign`, `full_autonomous_pipeline`, `video_repurposing` |
| `VideoIntelligenceAgent` | Summary and timestamp-grounded clip suggestions | `video_repurposing` only |
| `PerformanceLearningAgent` | What works, improvements, explanations, experiments, strategy changes, durable lesson, caveat | `performance_learning` only |

| Workflow key | Agents in order | Triggered by |
|---|---|---|
| `idea_discovery` | CreatorIntelligence → ResearchTrend → ContentStrategy | `POST /content/ideas/generate`; manual `POST /agents/orchestrate` |
| `script_generation` | CreatorIntelligence → ScriptWriter → BrandVoice | `POST /content/generate` when adaptation is off or only one platform; manual orchestration |
| `cross_platform_campaign` | CreatorIntelligence → ScriptWriter → PlatformAdaptation → BrandVoice | `POST /content/generate` when adaptation is on and more than one platform is selected; manual orchestration |
| `full_autonomous_pipeline` | CreatorIntelligence → ResearchTrend → ContentStrategy → ScriptWriter → PlatformAdaptation → BrandVoice | Manual `POST /agents/orchestrate` (default workflow) |
| `video_repurposing` | CreatorIntelligence → VideoIntelligence → BrandVoice | `POST /video/{id}/analyze` only; not selectable in the Agents page and not allowed by the orchestrate request schema |
| `performance_learning` | PerformanceLearning → ContentStrategy | `POST /analytics/learn`; manual orchestration |

## 3.3 Frontend module map

### 3.3.1 App shell, routing, and shared state

| File | Purpose |
|---|---|
| `src/main.tsx` | Mounts `<App />` inside React `StrictMode`; imports global CSS. |
| `src/App.tsx` | Wraps `ToastProvider` → `AuthProvider` → `BrowserRouter`; lazy-loads feature pages; `/auth` is public; all workspace routes use `ProtectedLayout` (`ProtectedRoute` + `AppShell` + `Suspense`); `*` redirects to `/dashboard`. |
| `src/contexts/AuthContext.tsx` | Holds `user` and `loading`; restores session by calling `/auth/me` when a token exists in `localStorage`; exposes `login`, `register`, `setSessionFromToken`, `refreshUser`, `logout`. Removes token if `/auth/me` fails. |
| `src/contexts/ToastContext.tsx` | Holds up to the latest four toasts; shows success/error/info messages for 4.5 seconds; renders accessible live region. |
| `src/components/ProtectedRoute.tsx` | Shows a restore spinner while auth loads; redirects unauthenticated users to `/auth` with the source path in router state. |
| `src/layouts/AppShell.tsx` | Responsive sidebar with nine navigation links, user card with optional Demo badge, Sign Out button, header link to Memory Proof, skip-to-content link. |
| `src/services/api.ts` | Axios instance with `BASE_URL = VITE_API_BASE_URL || '/api/v1'`, 45s timeout, JSON content type; request interceptor adds Bearer token; `extractApiError` normalizes string/array/object errors; `fetchAuthorizedBlobUrl` and `downloadAuthorizedFile` use `fetch()` with Bearer token for audio, clip, and final-video files. |
| `src/components/MemoryUsedBadge.tsx` | Renders "How memory shaped this", generation source label (Gemini AI, Offline preview, Groq AI, Sample data, AI generated), memory summary, and contributing agent chips. |
| `src/components/AgentPipelineGraph.tsx` | Renders workflow status, duration, Creator Request → Hindsight Recall → agent boxes → optional Hindsight Retain; indicates live Hindsight vs local DB fallback and sync vs logged locally. |
| `src/components/AudioNarrationPanel.tsx` | Edge TTS narration UI in compact mode (Studio: no title field/saved selector) or full mode (Producer: saved-narration selector and title). Loads voices, generates/regenerates via API, auto-selects locale from language hint, shows MP3 preview and download. |
| `src/components/VideoProducerStudio.tsx` | AI Video Producer workspace: workspace load/prefill, script/audio/project controls, scene suggestions, Coverr search with preview modal and paging, selected clip list, project save/render, 1.2 s polling, final MP4 blob preview/download, Video Credits panel. |

### 3.3.2 Pages and the backend calls they make

| Page / route | Main UI actions | Backend endpoints called |
|---|---|---|
| `AuthPage` (`/auth`) | Sign in, register, launch demo | `POST /auth/login`, `POST /auth/register`, `POST /demo/login` (plus `POST /auth/logout` via shell) |
| `OnboardingPage` (`/onboarding`) | Prefill existing profile; four-step wizard; save and activate memory | `GET /onboarding`, `PUT /onboarding` |
| `DashboardPage` (`/dashboard`) | View status cards and recent items; open features; reset demo for demo user | `GET /dashboard`, `POST /demo/reset` |
| `StudioPage` (`/studio`) | Discover ideas; accept/reject ideas; generate content package; edit, save, approve, regenerate sections; submit feedback; generate narration in compact Edge TTS panel; open AI Video Producer for the active item | `GET /content/ideas`, `POST /content/ideas/generate`, `PATCH /content/ideas/{id}`, `POST /content/generate`, `PATCH /content/{id}`, `POST /content/{id}/regenerate-section`, `POST /content/{id}/feedback`, `GET /audio/voices`, `POST /audio/generate`, `POST /audio/{id}/regenerate`, `GET /audio/{id}/file` (blob); navigates to `/video?contentId=...&tab=producer` |
| `MemoryPage` (`/memory`) | View connection status and bank records; run Before/After proof; manually retain, recall, reflect; invalidate a memory; clear bank | `GET /memory/inspect`, `POST /memory/before-after-demo`, `POST /memory/retain`, `POST /memory/recall`, `POST /memory/reflect`, `PATCH /memory/{id}`, `DELETE /memory/bank` |
| `AgentsPage` (`/agents`) | Load catalog and runs; execute a workflow; inspect pipeline and handoffs | `GET /agents/catalog`, `GET /agents/runs`, `POST /agents/orchestrate` |
| `VideoPage` (`/video`) | Two tabs: **AI Video Producer** (default unless `?tab=repurpose`): script/audio, scene suggestions, Coverr search, clip selection, project save, render polling, final preview/download, Video Credits. **Repurpose Video** tab: upload media, import timestamped transcript, analyze, edit clip bounds, export, download | Producer tab: `GET /video-studio/capabilities`, `GET /content`, `GET /audio`, `GET /audio/voices`, `POST /audio/generate`, `POST /audio/{id}/regenerate`, `GET /audio/{id}/file` (blob), `GET /stock-videos/search`, `POST /stock-videos/extract-scenes`, `GET/POST /video-studio/projects`, `GET/PATCH /video-studio/projects/{id}`, `POST /video-studio/projects/{id}/render`, `GET /video-studio/projects/{id}/file` (blob). Repurpose tab: `GET /video/capabilities`, `GET /video`, `POST /video/upload`, `POST /video/transcript-import`, `POST /video/{id}/analyze`, `PATCH /video/clips/{id}`, `POST /video/clips/{id}/export`, `GET /video/clips/{id}/download` (authorized blob helper) |
| `LibraryPage` (`/library`) | Filter/search; open detail/version history; approve; schedule; archive; delete | `GET /content`, `GET /content/{id}`, `PATCH /content/{id}`, `DELETE /content/{id}`, `POST /calendar` |
| `CalendarPage` (`/calendar`) | List; add entry; shift by ±1 day; delete; weekly/monthly horizon toggle | `GET /calendar`, `POST /calendar`, `PATCH /calendar/{id}`, `DELETE /calendar/{id}` |
| `AnalyticsPage` (`/analytics`) | View KPI cards, charts, data-integrity label, learning history; log real metric; run learning agent | `GET /analytics/overview`, `POST /analytics/records`, `POST /analytics/learn` |

The frontend calls only these endpoints. Other backend endpoints exist for completeness or external clients: `GET /health`, `GET /auth/me`, `GET /onboarding` (404 path), `GET /dashboard`, `GET /memory/status`, `GET /memory/gemini-status`, `GET /memory/groq-status`, `GET /agents/runs/{id}`, `GET /content/learning/history`, `GET /video/{id}`, `GET /demo/info`, memory tools exposed through Memory page, `GET /audio/{id}`, `DELETE /audio/{id}`, `GET /stock-videos/capabilities`, `DELETE /video-studio/projects/{id}`, and `POST /content`/manual create.

## 3.4 Configuration, infrastructure, and documentation files

| File | Role |
|---|---|
| `.env.example` | Template for app, security, database, Gemini, Groq, Hindsight, video, Edge TTS, Coverr, and frontend variables. Includes `COVERR_API_KEY`, `AUDIO_EXPORT_DIR`, `VIDEO_EXPORT_DIR`, `FFPROBE_PATH`, `EDGE_TTS_DEFAULT_VOICE`, `EDGE_TTS_MAX_CHARS`, and `MAX_STOCK_CLIP_MB`. Must be copied to `.env` and filled. Never commit the real `.env`. |
| `.env` (not in repo) | Actual secrets and local overrides; ignored by `.gitignore`; loaded by backend settings and Docker Compose substitution. |
| `docker-compose.yml` | Four services: `postgres`, `hindsight`, `backend`, `frontend`; named volumes `pg_data`, `upload_data`, `clip_data` (mounts `/app/processed_clips`, including `audio/` and `assembled/`); Postgres healthcheck; backend receives `COVERR_API_KEY`, `EDGE_TTS_DEFAULT_VOICE`, `AUDIO_EXPORT_DIR`, `VIDEO_EXPORT_DIR`. |
| `backend/Dockerfile` | Python 3.11 slim + FFmpeg + pip requirements + app copy; command: `alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000`. |
| `frontend/Dockerfile` | Multi-stage Node 22 build (`npm ci`, `npm run build`) then nginx 1.27 Alpine serving `dist/`. |
| `frontend/nginx.conf` | SPA fallback, `/api/` proxy to `backend:8000`, 100 MB client body limit, 180s proxy timeouts, security headers (`CSP` allows Coverr/Google storage media previews, `frame-ancestors 'none'`, etc.), `server_tokens off`. |
| `frontend/vite.config.ts` | React and Tailwind plugins; dev port 5173; dev proxy `/api` → `http://localhost:8000`; Vitest jsdom config. |
| `backend/alembic.ini`, `backend/alembic/env.py` | Alembic config; reads `settings.DATABASE_URL`; uses batch mode for SQLite alterations. |
| `backend/requirements.txt` | Backend runtime and test dependencies. |
| `frontend/package.json`, `package-lock.json` | Frontend scripts and exact dependency lock. |
| `README.md` | High-level product description, quick start, Docker startup, tests, demo credentials, troubleshooting. |
| `ARCHITECTURE.md` | Architecture overview, user journeys, entity table, phased checklist. It is older than the code: live metadata has 21 mapped tables after `revoked_tokens`, `generated_audio`, and `video_projects`; the current working tree uses Coverr, not Pixabay/Pexels. |
| `AGENT_WORKFLOW.md` | Agent responsibilities and handoff contract. |
| `HINDSIGHT_MEMORY_DESIGN.md` | Memory bank design, Hindsight operations, honest fallback. |
| `GEMINI_INTEGRATION.md` | Current Gemini integration design, error mapping, telemetry, secret redaction. |
| `GROQ_INTEGRATION.md` | Older Groq-centric design note; text-generation sections are superseded by Gemini. Whisper transcription sections still apply. |
| `DEMO_SCRIPT.md`, `docs/PRESENTATION_OUTLINE.md`, `TEST_REPORT.md` | Hackathon demo, presentation outline, and historical test report. Historical counts predate the media commit (current tests: backend 29, frontend 3 files/7 tests); some live model names reflect an earlier configuration. |
| `SECURITY_AUDIT_REPORT.md` | Detailed security audit with findings V01–V16, fixes, retesting, residual risks, and user-flow narratives. Chapter 12 combines it with review of the newer media code (Coverr downloads, TTS, background render). |
| `THIRD_PARTY_NOTICES.md` | Third-party attributions (Edge TTS, Coverr, etc., as listed in the file). |

## 3.5 How the layers connect: call chain examples

**Example A — load the dashboard**

```text
DashboardPage.tsx
  → apiClient.get('/dashboard')                         [axios interceptor adds Bearer JWT]
  → GET /api/v1/dashboard
  → routes/dashboard.py: dashboard_overview()
  → get_current_user() validates JWT and loads User
  → hindsight_service.check_health()                    [Hindsight server, 3s timeout]
  → dashboard_service.get_dashboard_overview(db, user, health flags)
  → SQLAlchemy queries scoped by user.id
  → DashboardOverviewResponse JSON
  → DashboardPage setData() and render status cards and lists
```

**Example B — generate a content package**

```text
StudioPage.tsx handleGenerateContent()
  → POST /api/v1/content/generate
  → routes/content.py: generate_content_package()
  → orchestrator.execute_workflow(workflow_type = cross_platform_campaign | script_generation)
  → memory recall (+ optional reflect) → agents (BaseAgent.run_structured → GeminiService)
  → AgentRun + AgentMessage rows; memory retain; UsageRecord rows
  → ContentItem + ContentVersion rows for script and each platform package
  → response {items, brand_voice, agent_run}
  → StudioPage shows tabs, MemoryUsedBadge, AgentPipelineGraph, editor and feedback form
```

**Example C — analyze a video transcript**

```text
VideoPage.tsx handleAnalyze()
  → POST /api/v1/video/{video_id}/analyze
  → routes/video.py: analyze_video_for_clips()
  → verifies video belongs to user and has transcript segments
  → orchestrator.execute_workflow('video_repurposing', extra_inputs={segments})
  → CreatorIntelligenceAgent → VideoIntelligenceAgent (clamps timestamps) → BrandVoiceAgent
  → deletes previous clips for this video, inserts new VideoClip rows (export_status = suggested)
  → response UploadedVideoResponse with transcript and clips
  → VideoPage updates selected video and renders editable timeline cards
```

**Example D — narrate a script and assemble a stock-footage video**

```text
AudioNarrationPanel.tsx handleGenerateNew()
  → POST /api/v1/audio/generate {text, voice, rate, pitch, content_item_id}
  → routes/audio.py generate_audio()
  → tts_service.synthesize_to_mp3() → Microsoft Edge TTS → MP3 under AUDIO_EXPORT_DIR
  → probe_duration_seconds() (ffprobe if available, else Edge TTS boundary estimate)
  → GeneratedAudio row (status=ready) + UsageRecord(tts_audio) → response

VideoProducerStudio.tsx executeSearch() / handleSelectOrReplaceClip() / handleAssembleVideo()
  → GET /api/v1/stock-videos/search → stock_video_service (Coverr /videos, x-api-key, 1h cache)
  → POST or PATCH /api/v1/video-studio/projects (selected_clips_json, audio_id, attribution)
  → POST /api/v1/video-studio/projects/{id}/render → 202 queued + asyncio background task
  → task: download_stock_clip_safely() → ffprobe clip durations → compute_timeline_plan()
          → FFmpeg assembly → project_{uuid}.mp4 in VIDEO_EXPORT_DIR
          → video_projects status/progress + UsageRecord(video_assembly)
  → frontend polls GET /api/v1/video-studio/projects/{id} every 1.2 s
  → GET /api/v1/video-studio/projects/{id}/file (Bearer blob) → final preview/download
```

# 4. Complete Functionality Documentation

This chapter documents **29 functionalities** in the current application: 15 primary creator features and 14 supporting or account-level features. Features F27–F29 cover the audio narration, stock-footage search, and AI video production features added in commit `5ecfd74`. Each entry uses the same structure so that a reader can compare features and locate the implementation quickly.

**How to read each feature entry**

| Field | Meaning |
|---|---|
| Purpose | What the feature does and why it exists |
| Users and location | Who can use it and where it appears |
| User steps | What the person does in the interface or through the API |
| Behind the scenes | The actual internal sequence in the code |
| Implementation map | Frontend files, API endpoints, tables, services, and external calls |
| Data in / data out | Inputs accepted and results returned |
| Success / failure | Normal result and error behavior |
| Example | A realistic dummy-data walkthrough |

## 4.1 F01 — Creator registration

**Purpose.** Creates a new creator account, stores a bcrypt password hash, assigns the Free subscription plan, and returns a signed JWT so the creator can start onboarding immediately.

**Users and location.** Anonymous visitors on `/auth` who switch the form to **Register** and click **Create Account**.

**User steps.**
1. Open `/auth` and select the **Register** tab.
2. Enter Full Name, Email Address, and Password (at least 8 characters).
3. Click **Create Account**. On success the app navigates to `/onboarding`; on failure it shows an error alert and toast.

**Behind the scenes.**
1. `AuthPage` calls `AuthContext.register()` → `POST /api/v1/auth/register`.
2. Pydantic validates: email 5–255 characters with `@` and a dot in the domain, full name 2–150, password 8–128. Email is trimmed and lowercased.
3. The route is rate-limited (30 requests per minute per client key in the current process).
4. `register_user()` checks for an existing email → `409` if found.
5. `ensure_default_plans()` creates/returns the `free` plan; a `User` row is inserted with `hashed_password = bcrypt(rounds=12)`, `is_demo=False`, `onboarding_completed=False`, `plan_id=free.id`.
6. `create_access_token()` signs an HS256 JWT with `sub`, `email`, `jti`, `iat`, and `exp` (default 1,440 minutes).
7. The frontend stores the token in `localStorage["creatoros_access_token"]`, sets the user in context, and routes to onboarding.

**Implementation map.**
- Frontend: `src/pages/AuthPage.tsx`, `src/contexts/AuthContext.tsx`, `src/services/api.ts`.
- API: `POST /api/v1/auth/register` (`api/routes/auth.py`).
- Tables: `users`, `subscription_plans`. Service: `services/auth_service.py`.
- External: none.

**Data in / data out.** Input: `{email, full_name, password}`. Output (`201`): `{access_token, token_type: "bearer", user: {id, email, full_name, is_active, is_demo, onboarding_completed, plan_slug, created_at}}`. The password hash is never returned.

**Success / failure.** Success: account created, JWT returned, onboarding page opens. Failure: `409` duplicate email; `422` invalid fields; `429` rate limit; `500` unexpected server error.

**Example.** Priya enters `priya@example.com`, `Priya Sharma`, `MyPass1234!`. CreatorOS stores user 12 with the Free plan and returns a token. Because `onboarding_completed` is false, her browser opens the onboarding wizard, not the dashboard.

## 4.2 F02 — Sign-in and session restore

**Purpose.** Lets an existing creator access their workspace and keeps the session across page reloads until the JWT expires, is revoked by logout, or is removed.

**Users and location.** Registered creators on `/auth` (Sign In tab), and any protected page during page load through `AuthContext`.

**User steps.**
1. Enter email and password and click **Sign In**.
2. If onboarding is complete, the app opens `/dashboard`; otherwise it opens `/onboarding`.
3. On a later visit or reload, the app checks the saved token by calling `GET /auth/me`; a valid session restores the page, an invalid session returns to `/auth`.

**Behind the scenes.**
1. `POST /auth/login` normalizes the email and looks up the user.
2. `verify_password()` uses `bcrypt.checkpw`; unknown email and wrong password return the same generic `401 "Invalid email or password."`.
3. An inactive account returns `403`. A valid account receives a new JWT with a new `jti`.
4. `AuthContext` stores the token and user. `ProtectedRoute` shows a restore spinner while `loading` is true, then redirects unauthenticated users to `/auth`.
5. On reload, `refreshUser()` sends the stored JWT to `GET /auth/me`. On any error it removes the token and clears the user.
6. The Axios interceptor adds `Authorization: Bearer <token>` to every later request.

**Implementation map.**
- Frontend: `AuthContext.tsx`, `ProtectedRoute.tsx`, `App.tsx`, `services/api.ts`.
- API: `POST /auth/login`, `GET /auth/me`; dependency `core/security.py:get_current_user`.
- Tables: `users`, `revoked_tokens`. External: none.

**Data in / data out.** Input: `{email, password}`. Output: `TokenResponse` (same shape as F01) or `401`. `/auth/me` returns the same `user` object.

**Success / failure.** Success: token issued and workspace opened. Failure: `401` invalid credentials or invalid/expired/revoked token; `403` inactive account (login only; `get_current_user` treats inactive as `401`); `422` validation; `429` rate limit.

**Example.** Kiran signs in with a saved demo-style account. The API returns a token; two days later, if the token has expired, `/auth/me` returns `401`, the browser deletes it, and the sign-in page appears. CreatorOS has no refresh-token flow, so the user signs in again.

## 4.3 F03 — Demo account login and seeded workspace

**Purpose.** Provides a ready-made creator workspace so an evaluator can see populated ideas, content, feedback, schedules, labelled sample analytics, a timestamped video transcript, clips, and an agent run without manual setup.

**Users and location.** Anonymous visitors on `/auth` who click **Launch Live Hackathon Demo Account**. The login button and demo email are public by design.

**User steps.**
1. Click **Launch Live Hackathon Demo Account**.
2. Wait while the workspace loads.
3. The app opens `/dashboard` as the demo creator. The README also lists manual credentials: `demo@creatoros.ai` / `DemoCreator123!`.

**Behind the scenes.**
1. `AuthPage` calls `POST /demo/login` (rate-limited).
2. `demo_login_token()` calls `seed_or_reset_demo_user(reset_existing=False)`.
3. If the demo user already exists, it is returned **without resetting** its data.
4. If it does not exist, CreatorOS creates the user (bcrypt-hashed password, `is_demo=True`, onboarding complete, Free plan) and inserts:
   - `CreatorProfile` (`TechWithKiran`, AI Tools & Student Productivity, ages 18–24);
   - `CreatorPreference` (Telugu-English, energetic/practical tone, 4x/week, avoids crypto speculation and heavy jargon);
   - three `SocialAccount` rows (Instagram, YouTube, LinkedIn; `planned_only`);
   - two `ContentIdea` rows and two `ContentItem` rows with initial `ContentVersion` rows;
   - one `ContentFeedback` row and two `ContentSchedule` rows (future, internal status);
   - four `AnalyticsRecord` rows with `is_sample_demo=True`;
   - one `UploadedVideo` with a four-segment `VideoTranscript` (no media file) and one grounded `VideoClip`;
   - one completed `AgentRun` and one `AgentMessage`.
5. It calls Hindsight `retain_memory` with the initial demo profile fact. If Hindsight is offline, this is logged as unsynced and login still succeeds.
6. A JWT is returned with `is_demo: true`; the frontend stores it and opens the dashboard.

**Implementation map.**
- Frontend: `AuthPage.tsx`.
- API: `POST /demo/login`, `GET /demo/info` (public metadata, returns `demo_email` and description only).
- Service: `services/demo_service.py`. Tables: all demo-seeded tables listed above.
- External: Hindsight retain (best effort).

**Data in / data out.** Input for login: none. Output: `TokenResponse`. `GET /demo/info` returns `{demo_email, description}` and no password.

**Success / failure.** Success: demo token and populated dashboard; repeated logins reuse existing state. Failure: `429` if rate limit is reached; database failure returns `500`; Hindsight failure does not block login.

**Example.** A judge clicks the demo button. The dashboard shows the seeded Telugu-English creator, two ideas, two content items, upcoming internal schedule, one transcript session with a clip, and analytics marked as sample demo data.

## 4.4 F04 — Logout and token revocation

**Purpose.** Ends the browser session and makes the presented JWT unusable before its natural expiry by recording its unique ID in a revocation table.

**Users and location.** Any signed-in creator using the **Sign Out** button at the bottom of the sidebar.

**User steps.**
1. Click **Sign Out**.
2. The app returns to `/auth`.
3. Any later request that reuses the old token is rejected with `401`.

**Behind the scenes.**
1. `AuthContext.logout()` calls `POST /auth/logout` if a token exists.
2. `get_current_user` validates the token first. The route decodes it again to read `jti` and `exp`.
3. If the `jti` is not already in `revoked_tokens`, the route inserts `{jti, expires_at}` and deletes expired rows from the table.
4. The route always returns `{message: "Logged out successfully."}`. A database exception is rolled back and swallowed, so the response can still be `200` even if revocation failed.
5. In `finally`, the frontend removes the token from `localStorage` and clears the user, even if the network call failed.

**Implementation map.**
- Frontend: `AuthContext.tsx`, `AppShell.tsx`.
- API: `POST /auth/logout`; `get_current_user` revocation check in `core/security.py`.
- Table: `revoked_tokens` (migration `9c1f2a7b3d4e`). No external service.

**Data in / data out.** Input: Bearer token only. Output: `{message}`. No token body is needed.

**Success / failure.** Normal success: local session cleared and `jti` recorded. If the same token is reused: `401 "Authentication token has been revoked"`. Tokens created before the `jti` feature (no `jti` claim) cannot be revoked by this mechanism. Logout is not rate-limited.

**Example.** A creator signs out. An attacker who copied the old token tries `GET /auth/me`; the backend finds the `jti` in `revoked_tokens` and returns `401`. When the creator signs in again, the new token has a different `jti` and works normally.

## 4.5 F05 — Creator onboarding and profile editing

**Purpose.** Collects the creator identity and preferences that calibrate every agent and the persistent memory bank. The same page is later used as **Creator Profile** to edit those settings.

**Users and location.** Every signed-in creator at `/onboarding`, reached automatically after registration or from the sidebar (**Creator Profile**) and dashboard (**Onboarding** / **Edit Profile**).

**User steps.**
1. Step 1 — **Identity & Niche:** creator/channel name, experience level, primary niche, sub-niches, target audience, age range, bio.
2. Step 2 — **Voice & Formats:** preferred language, secondary languages, tone, preferred video length, content formats.
3. Step 3 — **Platforms & Goals:** main platforms, posting frequency, growth goals.
4. Step 4 — **Guardrails & Handles:** topics to avoid, inspiration accounts, a handle for each selected platform.
5. Click **Save & Activate Creator Memory**. On success the app refreshes the user and returns to the dashboard.

**Behind the scenes.**
1. On load, the page calls `GET /onboarding`. A `200` prefills the form; the `404` for a first-time creator is ignored and defaults are shown.
2. Client validation requires creator name, niche, target audience, and at least one platform.
3. `PUT /onboarding` sends the full payload (`OnboardingUpsertRequest`, 18 fields including `social_handles`).
4. The route builds a readable profile fact and calls `hindsight_service.retain_memory()` (sanitized) under the user's bank. This happens **before** the relational upsert.
5. `upsert_onboarding()` creates or updates one `CreatorProfile` and one `CreatorPreference` for the user, sets `users.onboarding_completed=True`, and syncs `social_accounts` by platform: existing matching platforms are updated; new selected platforms are inserted with `connection_status="planned_only"`; the first selected platform is marked primary.
6. The response includes all saved fields, social accounts, and `memory_sync_status` (synced note or "Saved in DB (Hindsight ...)").

**Implementation map.**
- Frontend: `src/pages/OnboardingPage.tsx`.
- API: `GET /onboarding`, `PUT /onboarding`.
- Tables: `creator_profiles`, `creator_preferences`, `social_accounts`, `users`; audit: `memory_events`.
- Services: `services/onboarding_service.py`, `memory/hindsight_service.py`. External: Hindsight retain.

**Data in / data out.** Input fields: `creator_name`, `niche`, `sub_niches`, `target_audience`, `audience_age_range`, `preferred_language`, `secondary_languages`, `content_tone`, `preferred_formats`, `main_platforms`, `posting_frequency`, `growth_goals`, `experience_level`, `topics_to_avoid`, `inspiration_accounts`, `preferred_video_length`, `bio_summary`, `social_handles[{platform, handle}]`. Output: `OnboardingResponse` with `onboarding_completed`, all fields, `social_accounts[{id, platform, handle, connection_status, is_primary}]`, `memory_sync_status`, `updated_at`.

**Success / failure.** Success: rows saved, flag set, memory retained or honestly marked unsynced. Failure: `401` not signed in; `404` on GET before onboarding; `422` missing required fields (for example no `main_platforms`); `500` on database error. Removing a platform from `main_platforms` does not delete its old `social_accounts` row in current code; it remains stored and can still appear in the returned list.

**Example.** Priya selects Instagram, YouTube, and LinkedIn, enters `@priya.codes` for Instagram, sets preferred language `Telugu-English`, tone `Friendly and practical`, and avoids `Crypto speculation`. The backend saves three preferences/profile rows and three social accounts, marks onboarding complete, and writes the profile fact to `creatoros_user_12` in Hindsight (or logs it as unsynced if Hindsight is offline).

## 4.6 F06 — Dashboard overview

**Purpose.** Gives the creator one landing page that summarizes profile status, ideas, upcoming plan, recent agent activity, recent content, memory health, usage, and integration readiness.

**Users and location.** Every signed-in creator at `/dashboard` (the default landing page).

**User steps.** Open the app and review the status cards and four lists. Use the quick links to open AI Studio, Memory Proof, Video Studio, Onboarding, the Agent Control Center, Calendar, Library, or Analytics. A demo user also sees **Reset Demo**.

**Behind the scenes.**
1. `DashboardPage` calls `GET /dashboard`.
2. The route first checks Hindsight health, then calls `get_dashboard_overview()`.
3. The service queries only `user.id`: profile and preferences; latest 6 ideas; up to 6 future schedules (or latest 5 schedules if none are in the future); latest 6 agent runs; latest 6 content items; count of `MemoryEvent` rows and synced rows; latest memory event; count of `AgentRun` rows; sum of `UsageRecord.units` for `llm_tokens` and `groq_tokens`; count of uploaded videos.
4. It builds labels such as `Hindsight Connected`, `Hindsight Server Offline (Local DB Active)`, or `Hindsight Unconfigured`, and integration flags for Gemini, Groq Whisper, Hindsight, and FFmpeg.

**Implementation map.**
- Frontend: `src/pages/DashboardPage.tsx`.
- API: `GET /dashboard`; service `services/dashboard_service.py`.
- Tables read: `creator_profiles`, `creator_preferences`, `users`, `content_ideas`, `content_schedules`, `agent_runs`, `content_items`, `memory_events`, `usage_records`, `uploaded_videos`, `subscription_plans`. External: Hindsight health check.

**Data in / data out.** Input: none. Output `DashboardOverviewResponse`: `user_full_name`, `is_demo`, `profile_summary` (or null), `recommended_ideas`, `upcoming_schedule`, `recent_agent_activity`, `recent_content`, `memory_status`, `usage_summary`, `integrations`.

**Success / failure.** Success: cards and lists render. Missing profile shows an onboarding prompt, and empty lists show guidance instead of errors. Failure: `401` redirects through session handling; request/network error shows an inline error panel. Loading shows six skeleton panels.

**Example.** Priya logs in and sees `Active in AI Tools & Student Productivity (Telugu-English) across Instagram, YouTube, LinkedIn`, `0 / 150` AI runs, `1` uploaded video, and `Gemini Inference Engine: Connected` when a key is configured.

> **Label caution:** The dashboard field names say `monthly_ai_runs_used` and `monthly_ai_runs_limit`, but the query counts **all** `AgentRun` rows for the user, not rows from the current month. Limits are displayed, not enforced.

## 4.7 F07 — Memory inspection and audit trail

**Purpose.** Makes persistent memory visible: the creator can see the memory bank ID, connection state, valid memories stored in Hindsight, and a local audit trail of memory operations.

**Users and location.** Signed-in creators at `/memory` (Hindsight Memory page). The page loads automatically and has **Refresh Status** and **Clear Bank** controls.

**User steps.** Open **Hindsight Memory**; read the connection banner; review **Live Hindsight Bank Records** (each tagged as Stored Fact or AI Inference/Observation) and **Memory Operations Audit Trail**; use Refresh Status to reload.

**Behind the scenes.**
1. `GET /memory/inspect?limit=50` (limit allowed 1–200) resolves the bank ID `{prefix}_user_{id}`.
2. If Hindsight is configured, the service calls `ensure_bank()` and then `list_memories(bank_id, limit, state="valid")`. Returned items become `hindsight_memories`; `type == "observation"` is classified as `ai_inference`, other types as `stored_fact`.
3. If listing fails, `hindsight_connected` stays false and `error_message` explains the failure; the request itself still returns `200` with local audit data.
4. The service always loads the latest `MemoryEvent` rows for the user as `audit_events` (operation, status, sync flag, kind, summary, context, timestamp).

**Implementation map.**
- Frontend: `src/pages/MemoryPage.tsx`; calls `GET /memory/inspect`.
- API/service: `api/routes/memory.py`, `memory/hindsight_service.py:list_bank_memories`.
- Tables: `memory_events`; external: Hindsight list and bank setup.

**Data in / data out.** Input: optional `limit`. Output: `{bank_id, hindsight_configured, hindsight_connected, error_message, hindsight_memories[], audit_events[]}`.

**Success / failure.** Connected: memories and audit rows appear. Hindsight offline: amber banner, local audit rows still appear, live list is empty. Failure: `401`; `422` for invalid limit; Hindsight errors are reported inside a `200` response.

**Example.** A creator opens the page and sees bank `creatoros_user_12`, one stored fact about Telugu-English student content, and audit rows for `retain` (synced), `recall` (synced), and `curate` (synced).

## 4.8 F08 — Before/After cross-session memory proof

**Purpose.** Demonstrates the core product claim in one action: a stateless Session 1 produces a generic answer, feedback is stored, and Session 2 recalls the feedback to produce an adapted answer.

**Users and location.** Signed-in creators in the first panel of `/memory` (**Before vs. After: Cross-Session Memory Adaptation**).

**User steps.**
1. Keep or edit the Session 1/Session 2 request (default: an Instagram Reel idea about using AI tools effectively).
2. Keep or edit the feedback (default: prefers Telugu-English, no heavy technical introductions, practical college-student examples).
3. Optionally tick **Offline preview fallback** (checked by default on this page).
4. Click **Run Live Before & After Proof** and compare Session 1 and Session 2.

**Behind the scenes.**
1. `POST /memory/before-after-demo` is rate-limited. If Gemini is not configured and fallback is off, it returns `503`.
2. **Session 1:** Gemini generates a generic Reel concept with a system prompt that explicitly says it has **no creator memory**. If generation fails and fallback is on, the fixed offline baseline is used.
3. **Store feedback:** a `ContentFeedback` row is inserted (`rating=2`, `verdict=rejected`, lesson `Creator directive: ...`). If the feedback text contains `telugu`, the creator's `preferred_language` is set to `Telugu-English`. The feedback is sent to Hindsight `retain_memory`; `retained_in_memory` becomes true only if Hindsight actually synced.
4. **Recall:** the service recalls memories for the prompt. The feedback text is forced into the memory list if recall did not return it.
5. **Session 2:** Gemini receives the recalled memories and must apply them. If Gemini is unavailable and fallback is on, a fixed Telugu-English student example is returned.
6. The response includes both outputs, the stored feedback, sync flags, recalled memories, the memory-used summary, an explanation, and a Hindsight status note.

**Implementation map.**
- Frontend: `MemoryPage.tsx`; API: `POST /memory/before-after-demo`.
- Tables: `content_feedback`, `creator_preferences`, `memory_events`; services: `gemini_service`, `hindsight_service`.
- External: Gemini and Hindsight (both optional only when fallback is allowed).

**Data in / data out.** Input: `{topic_prompt, feedback_text, allow_preview_fallback}`. Output: `{session_1_baseline, feedback_stored, hindsight_retain_synced, hindsight_recall_synced, recalled_memories[], memory_used_summary, session_2_adapted, what_changed_and_why, hindsight_status_note}`.

**Success / failure.** Success: two cards and the explanation render, and audit rows refresh. Failure with fallback off: `503` missing Gemini key, or `401/404/429/502/504` mapped Gemini errors; `429` own rate limit; `422` validation. This endpoint writes real feedback and may overwrite the stored preferred language, even though it is presented as a demonstration.

**Example.** Session 1 returns `Top 5 AI Productivity Frameworks` in formal English. The demo stores the Telugu-English feedback, Session 2 returns a Telugu-English hook about a 50-page PDF and a campus example, and Hindsight notes show whether retain and recall actually synced.

## 4.9 F09 — Manual memory tools: retain, recall, reflect, curate, clear

**Purpose.** Gives the creator direct control over the memory lifecycle beyond automatic agent calls: add a preference, query memories, ask for a synthesis, invalidate an incorrect memory, or clear the bank.

**Users and location.** Signed-in creators in the three tool cards and **Clear Bank** / **Invalidate** controls on `/memory`. All five operations are also direct API endpoints.

**User steps.**
- **Retain:** type a preference in **Retain New Preference** and click **Retain to Hindsight**.
- **Recall:** type a question in **Recall Memories** and click **Query Recall**; results are tagged `[Hindsight]` or `[Local DB Fallback]`.
- **Reflect:** edit the synthesis question and click **Run Hindsight Reflect**.
- **Invalidate:** click **Invalidate** on a live memory record.
- **Clear:** click **Clear Bank** in the connection banner. There is no confirmation dialog in the current UI.

**Behind the scenes.**
1. **Retain** (`POST /memory/retain`): sanitizes content and tags it with `user:{id}`, then calls Hindsight retain after creating the bank; logs a `MemoryEvent` with `hindsight_synced` true or false. If Hindsight is unavailable, the audit event is still saved and the response is `200` with `status="unavailable"`.
2. **Recall** (`POST /memory/recall`): builds local fallback facts from the profile, avoided topics, and last four feedback entries; calls Hindsight `recall(bank_id, query, budget, tags)` when configured; returns up to the service limit (8 by default) and logs `recall`. On failure it returns fallback facts and `hindsight_connected=false`.
3. **Reflect** (`POST /memory/reflect`): calls Hindsight `reflect(..., include_facts=True)`, returning `synthesis_text` and extracted `based_on_facts`; logs `reflect` only when configured (the unconfigured early return writes no audit event).
4. **Curate** (`PATCH /memory/{memory_id}`): sends `state="invalidated"` or `"valid"` and optional sanitized `new_text` through `client.memory.update_memory()`. Failure returns `{success:false, message}` with HTTP `200`.
5. **Clear** (`DELETE /memory/bank`): calls `clear_bank_memories(bank_id)` when configured and logs a `delete` event. It does **not** delete local `CreatorPreference`, `CreatorProfile`, or `ContentFeedback` rows, so local-fallback memories can still be recalled after a clear.

**Implementation map.**
- Frontend: `MemoryPage.tsx`; API: `/memory/retain`, `/memory/recall`, `/memory/reflect`, `PATCH /memory/{memory_id}`, `DELETE /memory/bank`.
- Service: `memory/hindsight_service.py`. Tables: `memory_events`; fallback reads `creator_profiles`, `creator_preferences`, `content_feedback`.
- External: Hindsight. No AI model is called for reflect from CreatorOS itself; Hindsight performs the synthesis.

**Data in / data out.** Retain input: `{content, context, tags, memory_kind}`; output includes `bank_id`, `hindsight_synced`, `status`, `items_count`, `operation_id`, `error_message`, `event_id`. Recall input: `{query, budget, tags}`; output includes `hindsight_connected`, `memory_used_summary`, `hindsight_memories[]`, `relational_fallback_facts[]`. Reflect input: `{query, budget, context}`; output includes `hindsight_synced`, `synthesis_text`, `based_on_facts[]`, `error_message`. Curate input: `{new_text?, invalidate, reason}`. Clear has no body.

**Success / failure.** Connected operations succeed and create audit rows; Hindsight errors return honest unavailable flags rather than throwing for most memory calls. Validation: `401` auth; `422` for empty/too-long text; `404` is not produced for an unknown memory ID because Hindsight errors are returned in the body. Rate limiting is **not** applied to these memory endpoints.

**Example.** A creator retains "Keep hooks under 4 seconds with one concrete student example." Hindsight recall for "hook style" can return it; reflect can synthesize recurring preferences; invalidating a bad memory removes it from the valid list; clearing the bank removes remote memories but leaves the local feedback fallback available.

## 4.10 F10 — Memory-aware idea discovery and decisions

**Purpose.** Suggests topic opportunities tailored to the creator's niche, audience, language, and past choices, and records accept/reject decisions in memory so future runs avoid repetition.

**Users and location.** Signed-in creators in the **Idea Pipeline** section of `/studio`. The Studio **Discover Memory-Aware Ideas** button triggers generation; the dashboard shows the latest ideas.

**User steps.**
1. Enter a topic focus (or leave it blank to use a default), choose platforms, optionally enable offline preview fallback.
2. Click **Discover Memory-Aware Ideas**; new idea cards appear with title, platform, status, and relevance explanation.
3. Click **Accept & Use** (loads the idea title into the Studio topic field) or **Reject** (sends a fixed rejection reason and stores it in memory).

**Behind the scenes.**
1. `POST /content/ideas/generate` (rate-limited) runs orchestrator workflow `idea_discovery`: recall → reflect → CreatorIntelligenceAgent → ResearchTrendAgent → ContentStrategyAgent.
2. After success, the route reads `ResearchTrendAgent.topic_opportunities` from `run.final_output_json`.
3. Each opportunity becomes a `ContentIdea` with status `suggested`, the run's memory summary, and `source_label` from the opportunity's `source_type` (normally `ai_generated_suggestions`). The response contains the created ideas and the full `agent_run`.
4. `PATCH /content/ideas/{idea_id}` changes status to `suggested`, `accepted`, `rejected`, or `converted`. Ownership is checked. For `accepted` and `rejected`, it calls Hindsight retain with the decision and optional `rejection_reason`; a rejected idea uses `memory_kind="feedback_lesson"`, an accepted idea uses `stored_fact`.
5. `GET /content/ideas` lists the latest 40 ideas for the user.

**Implementation map.**
- Frontend: `StudioPage.tsx`, `DashboardPage.tsx`.
- API: `POST /content/ideas/generate`, `GET /content/ideas`, `PATCH /content/ideas/{idea_id}`.
- Tables: `content_ideas`, `agent_runs`, `agent_messages`, `memory_events`; orchestrator, Gemini, Hindsight.

**Data in / data out.** Generate input: `{topic_focus, platforms, allow_preview_fallback}`. Output: `{ideas[], agent_run}`. Decision input: `{status, rejection_reason?}`. Idea output fields: `id`, `title`, `angle`, `platform`, `suggested_format`, `relevance_explanation`, `source_label`, `memory_used_summary`, `status`, `is_demo`, `created_at`.

**Success / failure.** Success: ideas saved and returned; accept/reject updates status and attempts memory retention. Failure: `503` if Gemini is missing and fallback is off; upstream `401/404/429/502/504`; `404` for another user's idea; `429` rate limit. The Studio UI never sends `idea_id` during content generation, so **Accept & Use** leaves the idea in `accepted` rather than `converted`; `converted` is reachable only by an API caller that passes `idea_id` to `/content/generate`.

**Example.** Priya asks for exam-prep ideas for Instagram. The Research agent returns "3 AI Prompts for Lab Viva Prep". She rejects another idea about crypto; CreatorOS stores that rejection, and the next idea run receives the rejected title in its anti-repetition context.

## 4.11 F11 — AI content generation and cross-platform adaptation

**Purpose.** Turns a topic into a ready-to-edit draft script and, when multiple platforms are selected, a separate platform-native package for each platform. Every saved item carries its memory explanation and agent trace.

**Users and location.** Signed-in creators in `/studio` using the topic form and **Generate Tailored Content Package**.

**User steps.**
1. Enter a topic or core idea.
2. Choose a primary format (Reel Script, YouTube Outline, LinkedIn Post, X Thread, Caption Pack).
3. Select one or more platforms (Instagram, YouTube, LinkedIn, X, Facebook). At least one remains selected.
4. Optionally enter a language override and/or tone override; leave blank to use memory/profile values.
5. Optionally tick **Offline preview fallback**.
6. Click **Generate Tailored Content Package**, then switch between result tabs and review the memory badge, agent trace, and editor.

**Behind the scenes.**
1. `POST /content/generate` (rate-limited) chooses `cross_platform_campaign` when `include_platform_adaptation` is true **and** more than one platform is selected; otherwise it chooses `script_generation`.
2. The orchestrator recalls memory, runs the selected agents, and records the run. If the run fails, the route raises an HTTP error with the run's upstream status code.
3. The route marks `generation_source` as `offline_structural_preview` if any agent message used the preview model; otherwise `gemini_llm`.
4. From `ScriptWriterAgent` output it creates one script `ContentItem` for the first selected platform (or Instagram if none) plus version 1 (`created_by_agent="ScriptWriterAgent"`). It maps title, `opening_hook` → hook, `main_script` → body, `call_to_action` → CTA, language, tone, format, and the run's selected agents.
5. From each `PlatformAdaptationAgent.packages` entry it creates another `ContentItem` (for example YouTube, LinkedIn, X) plus version 1 (`PlatformAdaptationAgent`), using the package's hook, `caption_or_post`, CTA, hashtags, format, and platform.
6. If `idea_id` was supplied and belongs to the user, that idea's status becomes `converted`.
7. The response returns `{items, brand_voice, agent_run}`.

**Implementation map.**
- Frontend: `src/pages/StudioPage.tsx`; components `MemoryUsedBadge.tsx`, `AgentPipelineGraph.tsx`.
- API: `POST /content/generate` (`api/routes/content.py`).
- Orchestrator: `workflows/orchestrator.py`; agents `CreatorIntelligenceAgent`, `ScriptWriterAgent`, optional `PlatformAdaptationAgent`, `BrandVoiceAgent`.
- Tables: `content_items`, `content_versions`, `agent_runs`, `agent_messages`, `usage_records`, `memory_events`, optional `content_ideas`; external: Gemini, Hindsight.

**Data in / data out.** Input: `{topic, platforms[], content_format, language?, tone?, include_platform_adaptation, idea_id?, allow_preview_fallback}`. Output items contain the full content fields plus `duplicate_warning` and `reuse_suggestion` (both `null` in this generate response), along with `brand_voice` and `agent_run`.

**Success / failure.** Success: draft items and versions saved, Studio shows tabs and the execution graph. Failure: `503` missing Gemini key (fallback off), `404` bad model, `401` bad Gemini key, `429` quota/own rate limit, `504` timeout, `502` malformed output, `422` invalid request. A run with BrandVoice `approved=false` finishes as `needs_review`, but this content endpoint still returns `200` with the generated items and a `needs_review` run.

> **Behavior to know:** With multi-platform adaptation, CreatorOS saves the core script for the first platform **and** a platform package for each adapted platform, so the first platform can appear twice. With one platform or adaptation disabled, only the script item is saved. Section regeneration and manual edits are separate features below.

**Example.** Priya enters "AI tools for lab viva prep", selects Instagram, LinkedIn, and X, and leaves language/tone blank. Gemini recalls Telugu-English and practical examples. The response contains a script item for Instagram plus Instagram, LinkedIn, and X package items (with the script counted separately); the Studio tabs show each platform and the trace lists CreatorIntelligence → ScriptWriter → PlatformAdaptation → BrandVoice.

## 4.12 F12 — Content editing, approval, section regeneration, and version history

**Purpose.** Lets the creator refine generated drafts without losing prior versions, regenerate a single weak section, and move content through draft/approved/archived states.

**Users and location.** `/studio` editor (title, hook, body, CTA, hashtags; Save Draft Version; Approve Content; four **Regenerate** links) and `/library` detail panel and action buttons.

**User steps.**
1. In Studio, edit any field and click **Save Draft Version** or **Approve Content**.
2. Click **Regenerate Hook / Body / CTA / Hashtags** on the editor to replace only that section using recalled memory.
3. In Library, click an item title or **Versions & Detail** to inspect the body, memory badge, and editing history; use **Approve**, **Archive**, or **Delete**.

**Behind the scenes — manual save.** `PATCH /content/{item_id}` checks ownership, applies any provided fields (`title`, `hook`, `body`, `cta`, `hashtags`, `status` in `draft|approved|archived`), then always computes the highest existing version number and inserts a new `ContentVersion` (number + 1, `created_by_agent="user"`, the provided `change_summary`). A status-only change therefore also creates a version snapshot.

**Behind the scenes — regenerate section.**
1. `POST /content/{item_id}/regenerate-section` (rate-limited) accepts `section` in `hook|body|cta|hashtags`, an `instruction`, and `allow_preview_fallback`.
2. It recalls memory with a low budget, builds a prompt for only that section, and calls Gemini directly with the `_SectionRegenOut` schema (`revised_text`, `rationale`).
3. If Gemini is not configured and fallback is off → `503`. If Gemini is not configured and fallback is on, it writes a clearly synthetic placeholder such as `[Telugu-English Revised HOOK] ... tailored per: ...`. If Gemini is configured but the call fails, the route raises the mapped Gemini error even when the fallback flag is on; it does not fall back for this direct call.
4. It replaces the chosen field (hashtags are split on commas/whitespace), then inserts a new `ContentVersion` with `created_by_agent="ScriptWriterAgent"` and the change summary.
5. This direct call does **not** create an `AgentRun`/`AgentMessage` or record Gemini token usage; it does create a version and a memory recall audit event.

**Behind the scenes — detail.** `GET /content/{item_id}` loads the item, versions sorted newest first, and feedback entries. `LibraryPage` displays the body and version list (not the hook/CTA fields separately).

**Manual creation API.** `POST /content` exists for API callers who want to create a draft by hand without AI (required `title` and `body`; creates version 1 with `generation_source="manual"`). The current frontend does not call it; Studio creation goes through `/content/generate`.

**Implementation map.**
- Frontend: `StudioPage.tsx`, `LibraryPage.tsx`.
- API: `PATCH /content/{item_id}`, `POST /content/{item_id}/regenerate-section`, `GET /content/{item_id}`.
- Tables: `content_items`, `content_versions`, `content_feedback`; external: Gemini, Hindsight (recall).

**Data in / data out.** Update input: `{title?, hook?, body?, cta?, hashtags?, status?, change_summary}`. Regenerate input: `{section, instruction, allow_preview_fallback}`. Output: `ContentItemResponse`; detail adds `versions[]` and `feedback_entries[]`.

**Success / failure.** Success: item updated, version saved, toast shown. Failure: `404` not found or owned by another user; `422` invalid section/status/too-short title; `503/4xx/5xx` Gemini errors during regeneration. `published_verified` cannot be set through `PATCH /content/{id}` because it is not in the update schema.

**Example.** Priya regenerates the hook three times, then saves the best one; versions v2, v3, and v4 appear in Library with `ScriptWriterAgent` and the change note. She clicks **Approve**, producing v5 with `created_by_agent="user"` and status `approved`.

## 4.13 F13 — Feedback learning loop

**Purpose.** Captures the creator's judgement on a content item and stores a durable lesson so future generations adapt. This is the main learning mechanism inside the Studio.

**Users and location.** Signed-in creators in the **Teach Your Creator Agent** panel on the right side of `/studio`, below the generated item tabs.

**User steps.**
1. Choose a rating from 1 to 5, a verdict (`accepted`, `edited`, `rejected`), optional "what worked well", optional "what should change", and a memory directive.
2. Click **Save Feedback & Retain in Hindsight**.
3. A toast confirms either retention in Hindsight or saving to local learning history with the Hindsight status.

**Behind the scenes.**
1. `POST /content/{item_id}/feedback` checks ownership and validates the rating (1–5), verdict enum, and text lengths (up to 1,000 each).
2. It builds `learned_lesson` from directive, improvement, and "keep doing" notes, prefixed with the platform and content type. If all notes are empty, it uses `Creator rated 'title' X/5 (verdict).`
3. A `ContentFeedback` row is inserted and committed.
4. `hindsight_service.retain_memory()` stores the lesson with context `content_feedback_{verdict}`, tags `feedback`, verdict, and platform, and `memory_kind="feedback_lesson"`. Credentials are scrubbed.
5. `retained_in_memory` is set to `retain_res.hindsight_synced`; `memory_status_note` records the bank ID on sync or the error message on failure.
6. Later generations recall this lesson from Hindsight, or from the local fallback (last four feedback rows) when Hindsight is offline.

**Implementation map.**
- Frontend: `StudioPage.tsx`; `AnalyticsPage.tsx` displays feedback in learning history.
- API: `POST /content/{item_id}/feedback`; `GET /content/learning/history` returns the latest 50 entries for API callers (not currently called by a page).
- Tables: `content_feedback`, `memory_events`; external: Hindsight retain. No LLM call occurs here.

**Data in / data out.** Input: `{rating, verdict, what_worked, what_to_improve, directive_text}`. Output (`ContentFeedbackResponse`): `id`, `content_item_id`, `rating`, `verdict`, all text fields, `learned_lesson`, `retained_in_memory`, `memory_status_note`, `created_at`.

**Success / failure.** Success: feedback saved; when Hindsight is connected it is synced, otherwise it is still saved locally and the response says so. Failure: `404` item not found/not owned; `422` rating outside 1–5 or invalid verdict; `401`; `500` DB failure. This endpoint is not rate-limited.

**Example.** Priya rates a LinkedIn post 4/5 (`edited`) and writes: "Lead with a student example; skip the long intro." The lesson is stored in Hindsight as `For LinkedIn (linkedin_post): Lead with a student example; skip the long intro.` In the next Studio generation, the ScriptWriter prompt includes that recalled lesson.

## 4.14 F14 — Content Library: search, detail, duplicate warnings, reuse tips, lifecycle

**Purpose.** Central place to find, inspect, version-check, and manage every saved content item across platforms.

**Users and location.** Signed-in creators at `/library` (sidebar **Content Library**).

**User steps.**
1. Type in the search box and/or choose platform and status filters; the list reloads automatically.
2. Click a title or **Versions & Detail** to view the body, memory badge, and version history in the right panel.
3. Use **Approve**, **Schedule**, **Archive**, or **Delete** on a card.

**Behind the scenes.**
1. `GET /content?q=&platform=&status=` (owned by user) filters `platform` with case-insensitive partial match, `status` exactly, and `q` against title/body/topic; orders by `updated_at` descending; returns up to 100 items.
2. For each returned item, `_serialize_item` compares its lowercase title with the other **returned** titles using `difflib.SequenceMatcher`; a ratio ≥ 0.78 produces `duplicate_warning`. Because comparison uses only the filtered page, a duplicate outside the current result set is not flagged.
3. `reuse_suggestion` is generated for `youtube` or `instagram` items in `draft` or `approved` status. It is a simple text tip, not an AI conversion.
4. `GET /content/{id}` returns detail with versions and feedback. Detailed duplicate warnings are not computed by this endpoint.
5. `PATCH /content/{id}` updates status and creates a version (see F12). `DELETE /content/{id}` deletes the row; its `ContentVersion` and `ContentFeedback` rows cascade-delete; schedules and analytics that pointed to it have `content_item_id` set to `NULL`.

**Implementation map.**
- Frontend: `LibraryPage.tsx`, `MemoryUsedBadge.tsx`.
- API: `GET /content`, `GET /content/{id}`, `POST /content` (manual create, not called by the UI), `PATCH /content/{id}`, `DELETE /content/{id}`.
- Tables: `content_items`, `content_versions`, `content_feedback`, `content_schedules`, `analytics_records`.

**Data in / data out.** Query params: `q?`, `platform?`, `status?`. Output list: `ContentItemResponse[]`; detail adds `versions[]` and `feedback_entries[]`; delete returns `{deleted: true, id}`.

**Success / failure.** Success: filtered list, detail, and state changes render with toasts. Failure: `404` for items not owned by the caller; `422` invalid status; `401`; network errors show a toast. There is no confirmation dialog before **Delete** in current code, and the frontend has no debounce on search.

**Example.** Priya has "How Students Can Use AI Notes" and "How Students Can Use AI Notes Quickly". The list marks the second with a similarity warning. She opens the first, sees v1 manual draft and v2 approved snapshot, then clicks **Schedule** to add it to tomorrow's internal calendar.

## 4.15 F15 — Scheduling content from the Library

**Purpose.** Connects a finished library item to the internal calendar with one click.

**Users and location.** Signed-in creators on any Library card with the **Schedule** button.

**User steps.** Click **Schedule**; the app creates an internal schedule for the next day and navigates to `/calendar`.

**Behind the scenes.**
1. `LibraryPage.handleSendToCalendar()` builds `scheduled_for = now + 24 hours` in ISO format.
2. It calls `POST /calendar` with `content_item_id`, title, platform, `scheduled_for`, `lifecycle_status="scheduled_internal"`, and note `Scheduled from Content Library`.
3. The calendar route rejects `submitted_external`/`published_verified` (not used here), verifies that the referenced content item belongs to the current user, inserts a `ContentSchedule` with `is_demo=False`, and returns `201`.
4. The browser navigates to the calendar, which loads and shows the entry if it is within the selected horizon.

**Implementation map.**
- Frontend: `LibraryPage.tsx`, `CalendarPage.tsx`.
- API: `POST /calendar`; table `content_schedules`.
- No external service is called; this does **not** publish to any social platform.

**Data in / data out.** Input: `{content_item_id, title, platform, scheduled_for, lifecycle_status, notes}`. Output: `ScheduleResponse` with ID, status, `is_demo`, timestamps.

**Success / failure.** Success: `201`, toast, navigation to calendar. Failure: `404` if the content item is missing/not owned; `400` if an external status is sent; `422` validation; `401`. Scheduling the same item twice creates two entries.

**Example.** Priya clicks **Schedule** on an Instagram Reel at 10:00. The calendar gets an entry for tomorrow at about 10:00 with status `scheduled_internal`; no Instagram account is contacted.

## 4.16 F16 — Smart Calendar management

**Purpose.** Provides an internal editorial calendar for planning when content will be posted. It deliberately does not claim that anything was published to a social network.

**Users and location.** Signed-in creators at `/calendar` (sidebar **Smart Calendar**). The page shows the recommended cadence from the creator's preferences.

**User steps.**
1. Toggle **Weekly View** (next 7 days) or **Monthly View** (next 30 days).
2. Fill Content Title, Platform, Date & Time, and status (`Planned` or `Scheduled Internal`), then click **Add**.
3. Use **-1d** or **+1d** on a card to move an entry by one day.
4. Click the trash icon to delete an entry. There is no confirmation dialog.

**Behind the scenes.**
1. `GET /calendar?start=&end=` returns the user's entries ordered by `scheduled_for` ascending, plus `recommended_posting_frequency` from `CreatorPreference`, `external_publishing_connected: false`, and an explanatory note. The frontend requests all entries without date parameters and keeps entries with `scheduled_for <= now + 7 days` (weekly view) or `<= now + 30 days` (monthly view). It applies **no lower bound**, so past entries are displayed too; entries scheduled beyond the selected horizon are hidden.
2. `POST /calendar` rejects `submitted_external` and `published_verified` with `400`. If `content_item_id` is supplied, it must belong to the user (`404` otherwise). It inserts a `ContentSchedule` with `is_demo=False`.
3. `PATCH /calendar/{schedule_id}` checks ownership (404 for other users), rejects external-publication statuses with `400`, and updates only provided fields (`title`, `platform`, `scheduled_for`, `lifecycle_status`, `notes`). The page uses this only for day shifts.
4. `DELETE /calendar/{schedule_id}` deletes the owned entry.

**Implementation map.**
- Frontend: `src/pages/CalendarPage.tsx`.
- API: `GET /calendar`, `POST /calendar`, `PATCH /calendar/{schedule_id}`, `DELETE /calendar/{schedule_id}`.
- Tables: `content_schedules`, `content_items` (ownership check), `creator_preferences` (cadence). No external service.

**Data in / data out.** Create input: `{content_item_id?, title, platform, scheduled_for, lifecycle_status, notes?}`. Response: `id`, `content_item_id`, title, platform, `scheduled_for`, `lifecycle_status`, notes, `external_post_id` (always empty in practice), `is_demo`, timestamps. Update accepts the same fields optionally except `content_item_id`.

**Success / failure.** Success: `201` create, `200` update/delete, toast, list reload. Failure: `400` for external-publication status; `404` for missing or another user's entry; `422` invalid date/status/title; `401`. Even a direct API caller cannot move an entry to `published_verified` through these routes.

**Example.** Priya adds "Telugu-English AI Viva Reel" on Instagram for tomorrow at 18:00 with status `scheduled_internal`. The card shows in Weekly View. She shifts it by `+1d`; the backend stores the new date. The platform banner still states that external publishing is not connected.

## 4.17 F17 — Agent Control Center and manual orchestration

**Purpose.** Lets a user run any allowed multi-agent workflow manually and inspect how it executed: selected agents, step order, status, timing, tokens, memory references, warnings, recommendations, and final JSON outputs.

**Users and location.** Signed-in creators at `/agents` (sidebar **Agent Control Center**); traces also appear in Studio after generation. The page lists 8 specialized agents and the workflow pipelines returned by the backend.

**User steps.**
1. Review the **Specialized Agent Roster** and **Recent Runs**.
2. Select a workflow (the UI hides `video_repurposing`), type a prompt, optionally tick **Offline preview fallback**, and click **Execute Autonomous Workflow**.
3. Inspect the **Agent Pipeline Graph** and expand handoff cards to see input summary, output summary, warnings, and next recommended action.
4. Click any run in Recent Runs to view its trace; use **Refresh Traces** to reload.

**Behind the scenes.**
1. `GET /agents/catalog` returns agent names/roles and the six-pipeline `WORKFLOW_PIPELINES` map. `GET /agents/runs?limit=20` (limit 1–100) and `GET /agents/runs/{id}` return runs with messages; ownership is enforced (`404` for another user's run).
2. `POST /agents/orchestrate` (rate-limited) accepts `workflow_type` in `idea_discovery|script_generation|cross_platform_campaign|full_autonomous_pipeline|performance_learning`, `request_text` (3–2,000 characters), `target_platforms`, `content_format`, optional `language_override`, `tone_override`, and `allow_preview_fallback`.
3. The orchestrator creates a `pending` `AgentRun`, checks the missing-information gate, sets `running`, performs Hindsight recall, performs reflect for `idea_discovery`, `performance_learning`, and `full_autonomous_pipeline`, runs the selected agents in order, and persists one `AgentMessage` per agent.
4. A failed agent stops the loop; the route raises an HTTP error using `error_status_code` (or `503` when the message mentions `GEMINI_API_KEY`, otherwise `502`) with `{message, agent_run_id, status}`. The failed run remains in history.
5. A `needs_review` agent result or BrandVoice `approved=false` marks the run `needs_review`; otherwise it is `completed`.
6. On success, a lesson/summary is retained in Hindsight: a PerformanceLearning durable lesson, else a ScriptWriter work summary, else top ResearchTrend titles. Usage rows are inserted: `agent_run` (1 unit) and `llm_tokens` (total tokens when above zero).

**Implementation map.**
- Frontend: `AgentsPage.tsx`, `AgentPipelineGraph.tsx`.
- API: `/agents/catalog`, `/agents/runs`, `/agents/runs/{run_id}`, `/agents/orchestrate`.
- Orchestrator: `workflows/orchestrator.py`; tables `agent_runs`, `agent_messages`, `usage_records`, `memory_events`; external: Gemini, Hindsight.

**Data in / data out.** Orchestrate input as listed above. Output `AgentRunResponse`: run ID, workflow, request, status, selected agents, summaries, memory operations, memory-used summary, duration, error message and `error_status_code`, final output JSON keyed by agent name, timestamps, and ordered messages.

**Success / failure.** Success: `200` with completed or needs-review trace. Failure: `503` missing Gemini key, `401` bad key, `404` bad model, `429` rate limit, `504` timeout, `502` malformed output, plus `422` validation and `429` own limiter. With preview fallback enabled, an agent error becomes a completed message using `offline_structural_preview` and the run can still succeed.

**Example.** Priya selects `script_generation`, enters "Write a Reel script on Git workflows", and runs it. The trace shows Step 1 CreatorIntelligenceAgent, Step 2 ScriptWriterAgent, Step 3 BrandVoiceAgent with timings and token counts; recall uses local DB fallback if Hindsight is down; the run is saved with final JSON for all three agents.

## 4.18 F18 — Video upload, audio extraction, and Whisper transcription

**Purpose.** Accepts a video or audio file, stores it safely, extracts audio when needed, and optionally transcribes it into timestamped segments so the video can be analyzed for clips.

**Users and location.** Signed-in creators on `/video` in the **Repurpose Video** tab (the page defaults to the newer **AI Video Producer** tab, so the user switches tabs) and its **Upload Video / Audio File** panel. The capability banner shows whether FFmpeg and Groq Whisper are ready, the maximum upload size, and the page-level offline fallback checkbox.

**User steps.**
1. Optionally enter a video title.
2. Choose an `.mp4`, `.mov`, `.mkv`, `.webm`, `.mp3`, `.wav`, or `.m4a` file.
3. Click **Upload & Process**; a progress bar shows upload progress.
4. Read the status and pipeline note on the new video card. If FFmpeg or Groq is missing, use transcript import instead.

**Behind the scenes.**
1. `POST /video/upload` is **not** rate-limited. It reads the upload in 1 MB chunks into memory and raises `413` as soon as `MAX_UPLOAD_MB` is exceeded. Accepted bytes are still held in memory until written. The form `title` field is required by the API; the UI sends the chosen filename when the title box is blank.
2. `validate_and_store_upload()` reduces the original name with `Path(...).name`, checks the extension allowlist (`400`), checks MIME is `application/octet-stream` or starts with `video/`/`audio/` (`400`), rejects empty files (`400`), generates a UUID filename with the original extension, verifies the resolved destination stays inside `UPLOAD_DIR`, and writes the bytes.
3. `probe_duration_seconds()` runs `ffprobe` if FFmpeg is available; otherwise duration is `0.0`.
4. An `UploadedVideo` row is created with status `uploaded`. `extract_audio_mp3()` returns `None` if FFmpeg is missing (`processing_status="unavailable_ffmpeg"`); for `.mp3`, `.wav`, `.m4a` it reuses the uploaded file; otherwise it runs FFmpeg to create an MP3.
5. If audio exists but `GROQ_API_KEY` is empty, status stays `uploaded` with a note to configure the key or import a transcript.
6. Otherwise `groq_service.transcribe_audio()` calls Whisper (`verbose_json`, segment timestamps). Segments are saved in `video_transcripts` with `transcription_source="groq_whisper"` and status `transcript_ready`. If Whisper returns text but no segments, one segment from `0` to `max(1, duration or 10)` is created. A `GroqServiceError` sets status `failed` and stores the message in `pipeline_notes` (the upload response is still `201`).
7. A `UsageRecord(action_type="video_process", units=1)` is always inserted.

**Implementation map.**
- Frontend: `VideoPage.tsx`; API: `GET /video/capabilities`, `POST /video/upload`.
- Service: `services/video_service.py`; external: FFmpeg/ffprobe and Groq Whisper.
- Tables: `uploaded_videos`, `video_transcripts`, `usage_records`.

**Data in / data out.** Multipart input: `title`, `language` (default `en`), `file`. Output: `UploadedVideoResponse` (ID, title, original filename, MIME, size, duration, status, notes, optional transcript with segments, clips).

**Success / failure.** Success: `201`; status reflects real capability (`transcript_ready`, `uploaded`, `unavailable_ffmpeg`, or `failed`). Failure: `400` unsupported extension/MIME/empty file; `413` size over limit; `422` missing title/file; `401`. A valid upload is never reported as transcribed when Groq is missing or failed.

**Example.** Priya uploads a 12 MB `lecture.mp4` on a machine with FFmpeg and a Groq key. CreatorOS stores it under a UUID name, extracts `audio.mp3`, receives segments such as `0–12s` and `12–35s`, saves the transcript, and returns `processing_status="transcript_ready"`. On a host without FFmpeg, the same upload returns `unavailable_ffmpeg` and advises transcript import.

## 4.19 F19 — Timestamped transcript import

**Purpose.** Provides a working Video Intelligence path when FFmpeg or Groq is unavailable, or when the creator already has an accurate transcript with timestamps. It does not fabricate timestamps.

**Users and location.** Signed-in creators in the **Import Timestamped Transcript (start|end|text)** panel on `/video`.

**User steps.**
1. Enter a session title.
2. Enter one segment per line as `start|end|text`, for example `0|15|Most students reread slides instead of practicing recall.`
3. Click **Create Timestamped Session**.
4. The new session appears in the list with a transcript and the **Identify Clip Opportunities** button.

**Behind the scenes.**
1. The page parses each non-empty line, splits on `|`, converts start/end to numbers, keeps only lines where both are numbers and `end > start` and text is non-empty. If none remain, it shows a toast and makes no request.
2. `POST /video/transcript-import` validates `title` (2–255), `language` (default `en`), and `segments` (at least 1; `start >= 0`, `end > 0`, `text` non-empty).
3. The route checks every segment has `end > start` (`400` otherwise), computes `max_end` as duration and joins segment texts as `full_text`.
4. It inserts an `UploadedVideo` with filename `transcript_import.json`, MIME `application/json`, empty `file_path`, `processing_status="transcript_ready"`, and the computed size and duration.
5. It inserts one `VideoTranscript` with `transcription_source="user_provided_transcript"` and the provided segments, then returns the serialized video.

**Implementation map.**
- Frontend: `VideoPage.tsx`; API: `POST /video/transcript-import`.
- Tables: `uploaded_videos`, `video_transcripts`. No external service.

**Data in / data out.** Input: `{title, language, segments: [{start, end, text}]}`. Output: `201 UploadedVideoResponse` with transcript and empty clips. No file is written to disk.

**Success / failure.** Success: `201`, session selected, transcript shown with timestamps. Failure: `400` if any segment has `end <= start`; `422` validation; `401`. Invalid lines typed in the UI are silently dropped before sending, so the UI may send fewer segments than typed; if all lines are invalid it stops locally.

**Example.** A creator pastes three segments: `0|18.5|...`, `18.5|44|...`, `44|72|...`. CreatorOS creates a transcript-ready video of 72 seconds with no media file. Clip analysis works; FFmpeg export later fails with a clear "source video file is not available" message because there is no source file.

## 4.20 F20 — Transcript-grounded clip analysis

**Purpose.** Uses the Video Intelligence Agent to select short, high-value clip moments whose start and end times are anchored to real transcript segments, never invented by the model.

**Users and location.** Signed-in creators on `/video` → **Repurpose Video** tab, with a transcript-bearing session selected, using **Identify Clip Opportunities**. The offline fallback checkbox is in that tab's header.

**User steps.** Select a video/transcript session, optionally toggle **Offline preview fallback**, click **Identify Clip Opportunities**, and review the generated clip cards (title, hook, excerpt, timeline).

**Behind the scenes.**
1. `POST /video/{video_id}/analyze` (rate-limited) checks ownership and requires a transcript with non-empty segments (`400` if absent).
2. It runs orchestrator workflow `video_repurposing` with `extra_inputs={"segments": transcript.segments_json}`. Agents: CreatorIntelligenceAgent → VideoIntelligenceAgent → BrandVoiceAgent. Hindsight recall runs; no reflect (workflow not in the reflect list).
3. The VideoIntelligence prompt wraps transcript lines in `<untrusted_transcript_data>` tags, instructs the model to treat contents as spoken text only, and requires times between the minimum start and maximum end of real segments. The fallback builder groups transcript segments into up to three grounded clips.
4. The **VideoIntelligenceAgent** clamps every clip before returning its structured output: `start` between min and max transcript time; `end` between `start + 0.5` and max time; if `start >= max`, it is moved back so the clip still fits; values are rounded to two decimals. The route itself does not re-clamp; it uses the agent's start/end values as returned.
5. The route deletes all previous clips for that video, then inserts a new `VideoClip` for each suggested clip with `export_status="suggested"`. `transcript_excerpt` is built from segments whose `[start, end]` overlaps the clip interval. The video status becomes `analyzed` and notes record the number of clips. (Clamping lives in `agents/video_intelligence.py`, not in `api/routes/video.py`.)
6. If the orchestrator fails, the route raises its upstream status; old clips are not deleted in that case.

**Implementation map.**
- Frontend: `VideoPage.tsx`; API: `POST /video/{video_id}/analyze`.
- Agents: `agents/video_intelligence.py`, `creator_intelligence.py`, `brand_voice.py`; orchestrator; tables `video_clips`, `uploaded_videos`, `agent_runs`, `agent_messages`, `usage_records`; external: Gemini, Hindsight.

**Data in / data out.** Input: `{allow_preview_fallback}`. Output: `UploadedVideoResponse` with the transcript and the new clips, each with `id`, `video_id`, `title`, `start_seconds`, `end_seconds`, `transcript_excerpt`, `reason_selected`, `hook`, `caption`, `platform`, `export_status`, `download_ready`, `created_at`.

**Success / failure.** Success: `200` with grounded clip suggestions. Failure: `400` no transcript; `404` video not owned/missing; `503/4xx/5xx` Gemini errors when fallback is off; `429`. A re-analysis replaces earlier clips, including any previously exported clip references (the exported file on disk is not deleted by this route).

**Example.** Transcript segments end at 58.0s. The model proposes `start=12.0, end=999.0`; the agent clamps the end to `58.0`. The clip opens at 12.0s and ends at 58.0s, with an excerpt formed from the overlapping segments. The test suite checks this exact 999 → 58 clamp.

## 4.21 F21 — Clip boundary editing, FFmpeg export, and download

**Purpose.** Lets the creator adjust clip start/end times, export a real trimmed MP4 when a source file and FFmpeg exist, and download only a clip file that is actually ready.

**Users and location.** Signed-in creators on `/video` → **Repurpose Video** tab, in each **Repurposing Clips & Editable Timeline** card: Start (sec), End (sec), **Save Bounds**, **Trim Clip**, and (when ready) **Download**.

**User steps.**
1. Enter a new start/end (0.5-second steps in the UI) and click **Save Bounds**.
2. Click **Trim Clip** to request export. A toast reports success or that export is unavailable.
3. When `download_ready` becomes true, click **Download**.

**Behind the scenes — edit bounds.** `PATCH /video/clips/{clip_id}` checks ownership, computes new start/end, rejects `end <= start` (`400`), and rejects `end > video.duration_seconds + 0.5` when duration is known (`400`). It rounds both values to two decimals, applies optional `title`, `hook`, `caption`, and `platform`, recomputes the transcript excerpt from overlapping segments, and — if start or end was supplied — resets `export_status="suggested"` and clears `clip_file_path`. The response's `download_ready` is true only when status is `ready_for_download`, a file path exists, and that file exists on disk.

**Behind the scenes — export.** `POST /video/clips/{clip_id}/export` checks ownership and calls `export_video_clip()`:
1. If FFmpeg is unavailable → fail message; if the source file path is empty or missing (transcript-only sessions) → fail message.
2. It ensures `CLIP_EXPORT_DIR` exists and targets `clip_{clip_id}_{8hex}.mp4` inside it.
3. FFmpeg runs with an argument list and timeout of 120s: `-y -ss {start} -to {end} -i {source} -c:v libx264 -c:a aac -movflags +faststart {output}`.
4. Success requires return code 0 and a non-empty output. On failure the route sets `export_status` to `ffmpeg_unavailable` or `failed`, commits, and returns `422 {detail: message}`. On success it stores the path, sets `ready_for_download`, commits, and returns the clip.

**Behind the scenes — download.** `GET /video/clips/{clip_id}/download` checks ownership; if the clip is not exported or has no path it returns `409`; if the file is missing on disk it returns `404`; otherwise it streams `FileResponse` as `video/mp4` with filename `creatoros_clip_{clip_id}.mp4`. The page uses `fetch()` with the Bearer header, converts the response to a Blob, and clicks a temporary download link. It shows a generic toast if the response is not OK.

**Implementation map.**
- Frontend: `VideoPage.tsx` (`ClipEditorCard`, `handleUpdateClip`, `handleExportClip`, `handleDownloadClip`).
- API: `PATCH /video/clips/{clip_id}`, `POST /video/clips/{clip_id}/export`, `GET /video/clips/{clip_id}/download`.
- Service: `services/video_service.py`; table: `video_clips`; external: FFmpeg.

**Data in / data out.** Edit input: `{title?, start_seconds?, end_seconds?, hook?, caption?, platform?}`. Export input: none. Download output: binary MP4 file or JSON error.

**Success / failure.** Success: updated bounds save and force re-export; export returns `ready_for_download`; download returns the MP4. Failure: `400` invalid bounds; `404` clip not owned/missing or exported file missing; `409` download before export; `422` export failed (no FFmpeg, no source file, or FFmpeg error); `401`. Clip analysis tests cover the `409` gate and the `422` path when export is unavailable; a successful real FFmpeg export was **not** run in this documentation session because FFmpeg is absent from this host.

**Example.** A creator uploads `lecture.mp4` (duration 95s), analyzes clips, sets one clip to 18.5–72.0s, saves bounds, and clicks **Trim Clip**. FFmpeg writes `processed_clips/clip_7_ab12cd34.mp4`; the Download button appears. For a transcript-only session with the same bounds, export returns `422` because no source video exists.

## 4.22 F22 — Growth analytics overview and real metric logging

**Purpose.** Shows output volume, engagement totals, platform/format distribution, trend charts, and feedback history while clearly separating real creator records from seeded sample demo records.

**Users and location.** Signed-in creators at `/analytics` (sidebar **Growth & Learning**).

**User steps.**
1. Read the data-integrity banner and four KPI cards.
2. Review the **Views & Saves Trend** area chart (titled with a sample-data warning when applicable) and **Platform Content Distribution** bar chart.
3. Use **Log Real Post Performance (Non-Demo)** to enter Platform, Format, Views, Likes, and Saves, then click **Save Real Metric**.
4. Review **Creator Learning History** at the bottom right.

**Behind the scenes.**
1. `GET /analytics/overview` loads all content items, schedules, analytics records (ascending by date), and feedback rows for the user.
2. It splits records into `real_records` (`is_sample_demo=false`) and `sample_records`. Counts derive from content items and schedules: created, approved, scheduled, and `published_verified` (no normal API route sets the last status, so it is normally 0).
3. Engagement totals (views, likes, saves, shares) are the sum of **all** records, including sample demo records. Platform and format distributions come from content items.
4. The data label is one of: `Real Creator Metrics (DB)`, `Mixed: Real Creator Metrics + Labeled Sample Demo Data`, `Sample Demo Analytics (For Presentation Only — Not Live Social API Data)`, or `No Performance Metrics Logged Yet`.
5. `POST /analytics/records` validates non-negative counts and `0–100` CTR, checks ownership if `content_item_id` is supplied, and inserts an `AnalyticsRecord` with `is_sample_demo=False`.

**Implementation map.**
- Frontend: `AnalyticsPage.tsx` (Recharts AreaChart and BarChart).
- API: `GET /analytics/overview`, `POST /analytics/records`.
- Tables: `analytics_records`, `content_items`, `content_schedules`, `content_feedback`. No external analytics API is connected.

**Data in / data out.** Log input: `{content_item_id?, platform, content_format, views, likes, comments, shares, saves, watch_time_seconds, ctr_percent, notes}`. Overview output: `counts`, `engagement_totals`, `data_integrity`, `platform_distribution`, `format_distribution`, `performance_trends`, `feedback_patterns`, `records`. The UI form sends only platform, format, views, likes, saves, and a fixed note; other fields default to zero.

**Success / failure.** Overview succeeds for any signed-in user even with no data. Logging returns `201`; `404` if `content_item_id` is missing/not owned; `422` invalid numbers; `401`. There is no edit/delete endpoint for analytics records in current code.

**Example.** Demo user Priya's account shows `Sample Demo Analytics` with 4 records (total views 22,000) and banner text saying it is for presentation only. She logs a real Instagram Reel with 1,500 views, 120 likes, and 85 saves. The label becomes Mixed; real records count is 1, sample count is 4; totals now include both. The page labels the source honestly.

## 4.23 F23 — Performance Learning Agent

**Purpose.** Synthesizes recent feedback and analytics into practical lessons, suggested experiments, and revised strategy guidance, then retains the durable lesson in memory.

**Users and location.** Signed-in creators on `/analytics` using **Run Performance Learning Agent** (with the **Offline preview fallback** checkbox beside it).

**User steps.** Click **Run Performance Learning Agent**; wait for the call; review the **Performance Learning Agent Recommendations** panel (What Appears to Work, Needs Improvement, Suggested Experiments, Durable Lesson Retained with data caveat).

**Behind the scenes.**
1. `POST /analytics/learn` (rate-limited) accepts `question` (5–500 characters) and `allow_preview_fallback`; the page sends a fixed question.
2. It runs orchestrator workflow `performance_learning`: recall → reflect → PerformanceLearningAgent → ContentStrategyAgent.
3. The orchestrator attaches the latest 10 feedback rows and latest 15 analytics rows as `extra_inputs`; the analytics items include their `is_sample_demo` flag, and the agent prompt requires a `data_caveat` and forbids overclaiming causation.
4. On success, the orchestrator retains `durable_memory_lesson` in Hindsight as `feedback_lesson`. Usage rows are created as for other workflows.
5. If the run fails, the route raises its upstream status; otherwise it returns `{learning_insights, updated_strategy, agent_run}`.

**Implementation map.**
- Frontend: `AnalyticsPage.tsx` (displays `learning_insights` only; `updated_strategy` and `agent_run` are returned but not shown).
- API: `POST /analytics/learn`; agents `performance_learning.py`, `content_strategy.py`; orchestrator.
- Tables: `agent_runs`, `agent_messages`, `content_feedback`, `analytics_records`, `content_ideas`, `content_items`, `usage_records`, `memory_events`; external: Gemini, Hindsight.

**Data in / data out.** Input: `{question, allow_preview_fallback}`. `learning_insights` fields: `what_works[]`, `needs_improvement[]`, `possible_explanations[]`, `suggested_experiments[]`, `future_strategy_changes[]`, `durable_memory_lesson`, `data_caveat`. `updated_strategy` is a ContentStrategyOutput object.

**Success / failure.** Success: recommendations panel renders and memory receives the lesson when Hindsight is available. Failure: `503` missing Gemini key (fallback off), `401/404/429/502/504` Gemini errors, `429` own limiter, `422` validation. With fallback on, the offline builder produces a caveated lesson from feedback directives and demo analytics status.

**Example.** After several 4–5 ratings praising short exam hooks plus one low rating for a long intro, Priya clicks the button. The agent returns "what works: practical exam hooks", "needs improvement: shorten the intro", an A/B experiment, and the durable lesson "Lead with a student example in the first three seconds"; the lesson is retained for later content generation.

## 4.24 F24 — Demo workspace reset

**Purpose.** Restores the demo creator to a clean seeded state before a presentation or evaluation by clearing the demo memory bank, deleting and recreating the demo account, and issuing a fresh token.

**Users and location.** Only the signed-in demo account (`is_demo=true`). The **Reset Demo** button appears on `/dashboard` only when `data.is_demo` is true.

**User steps.** Sign in through the demo button, open the dashboard, and click **Reset Demo**. The dashboard reloads with the original seeded content.

**Behind the scenes.**
1. `POST /demo/reset` is rate-limited and requires `get_current_user`. A non-demo user gets `403`; no token gets `401`.
2. `seed_or_reset_demo_user(reset_existing=True)`: if the demo user exists, calls `hindsight_service.clear_user_memories()` for that existing user (attempting to clear the remote bank and logging a `delete` event), then deletes the user row. Dependent rows cascade-delete; `revoked_tokens` are not linked to users and remain.
3. It recreates the demo user and all seeded rows described in F03, then attempts to retain the initial demo fact in the new bank.
4. It returns a new `TokenResponse` with a new JWT. The frontend calls `setSessionFromToken` and reloads the dashboard.

**Implementation map.**
- Frontend: `DashboardPage.tsx`; API: `POST /demo/reset`; service: `demo_service.py`.
- Tables: all demo-owned tables; external: Hindsight clear and retain.

**Data in / data out.** Input: none (Bearer token of demo user). Output: new `TokenResponse` with `user.is_demo=true`.

**Success / failure.** Success: `200`, old demo data gone, seeded data back. Failure: `401` unauthenticated; `403` normal creator; `429` own limiter; `500` database error. If the remote Hindsight clear fails, the local reset still continues, and the old remote bank may remain under the old user ID. The new user receives a new ID, so the new bank ID is different.

**Example.** During a demo, the judge rejects several ideas and changes the profile. Before the next session, the presenter clicks **Reset Demo**. CreatorOS clears `creatoros_user_1` (best effort), deletes user 1, creates user 13 with the original TechWithKiran sample data, and returns a new token for `creatoros_user_13`.

## 4.25 F25 — Offline structural preview mode

**Purpose.** Lets evaluators see the complete interface and workflow structure when Gemini is missing or temporarily unavailable, without falsely presenting fallback text as real AI output.

**Users and location.** Checkboxes on `/studio`, `/agents`, `/memory` (Before/After panel), `/video`, and `/analytics`. The checkbox defaults: Studio off, Agents off, Before/After on, Video on, Analytics on.

**User steps.** Tick **Offline preview fallback** before running an action. Results show an **Offline preview** label in the memory badge, and warnings in agent messages. Untick it to require real Gemini generation.

**Behind the scenes.**
1. Each affected request sends `allow_preview_fallback=true`.
2. `BaseAgent.run_structured()` raises `GeminiUnavailableError` when no key exists, or catches any `GeminiServiceError` from a real call. If fallback is allowed and the agent defines a `fallback_builder`, it returns a completed handoff built locally with `model_used="offline_structural_preview"`, zero tokens, and a validation warning explaining why.
3. Content generation marks such items `generation_source="offline_structural_preview"`. The badge shows `Offline preview`. When no agent used preview, the source is `gemini_llm`.
4. Direct calls follow their own rules: section regeneration writes a bracketed placeholder only when `GEMINI_API_KEY` is missing (a configured-but-failing Gemini call raises an error and does not fall back); Before/After uses fixed Session 1 and Session 2 examples (and may skip Gemini entirely if no key); Video Intelligence groups real transcript segments into up to three clips; Performance Learning builds a caveated lesson from feedback.
5. With fallback **off**, the same missing key returns `503`, and upstream auth/model/quota/timeout errors keep their mapped status.

**Implementation map.**
- Frontend: checkboxes and request fields in `StudioPage.tsx`, `AgentsPage.tsx`, `MemoryPage.tsx`, `VideoPage.tsx`, `AnalyticsPage.tsx`.
- Backend: `agents/base.py`, route fallback branches, `GenerateContentRequest.allow_preview_fallback`, and related schemas.
- No extra tables; preview runs still create normal run/message/content records with preview labels.

**Data in / data out.** Input: the normal request plus a boolean. Output: normal response shape, with preview labels, zero token usage, and warnings instead of an error.

**Success / failure.** Success: preview workflow completes and is clearly labelled. Failure: with fallback off, `503` for missing key or the real upstream status. For agent workflows and Before/After, a configured-but-failing Gemini call can also switch to preview when fallback is on; check the badge and warnings to notice this. Section regeneration is the exception: it falls back only when the key is missing, not when a configured call fails.

**Example.** On a laptop with no `GEMINI_API_KEY`, a reviewer ticks the box in Studio and generates a package. Three draft items appear with `generation_source=offline_structural_preview`; the agent messages record the preview warning; no tokens are reported. This is structural preview, not real AI reasoning.

## 4.26 F26 — Workspace usage and integration/health diagnostics

**Purpose.** Reports whether the database and external integrations are available, shows plan and usage counts, and helps developers diagnose configuration problems without reading server logs first.

**Users and location.**
- Dashboard cards: Hindsight Memory, Gemini Inference Engine, Workspace Usage, Creator Voice Profile.
- Memory page banner: Hindsight connected or offline.
- API diagnostics: `GET /health` (public), `GET /memory/status`, `GET /memory/gemini-status`, `GET /memory/groq-status` (signed in). `GET /docs` exposes interactive OpenAPI documentation.

**User steps.** Open the dashboard to see integration and usage cards; open `/memory` and click **Refresh Status**; developers can call `/api/v1/health` or open `/docs`. A creator cannot edit plans or upgrade through the UI.

**Behind the scenes.**
1. `GET /health` runs `SELECT 1`, calls Hindsight health (3-second timeout), checks Gemini/Groq key presence, and checks `shutil.which(FFMPEG_PATH)`. It returns `status="ok"` only if the database check passes; otherwise `degraded`.
2. `GET /memory/status` returns bank ID plus Hindsight configured/connected/API URL/message.
3. `GET /memory/gemini-status` calls Gemini `models.list()` (cached five minutes in the client instance) and reports whether the configured model is listed; it returns `configured=false` with a clear message when no key exists. `GET /memory/groq-status` validates `GROQ_MODEL` against Groq's model list similarly.
4. Dashboard usage: plan name from `users.plan` (fallback `Creator Free`), count of all `AgentRun` rows, limit from `plan.monthly_ai_runs_limit` (fallback 150), sum of `llm_tokens`/`groq_tokens` units, and count of `UploadedVideo` rows. Default plans `free`, `creator_pro`, and `studio` are seeded at startup with limits 150/1500/5000 and prices 0/29/79 USD.

**Implementation map.**
- Frontend: `DashboardPage.tsx`, `MemoryPage.tsx`; API: `api/routes/health.py`, memory status endpoints; services: `dashboard_service.py`, `plan_seed.py`, `gemini_client.py`, `groq_client.py`.
- Tables: `subscription_plans`, `agent_runs`, `usage_records`, `uploaded_videos`, `memory_events`. External: Hindsight health, Gemini/Groq model listing.

**Data in / data out.** `/health` output includes `status`, `app_name`, `database_connected`, `database_dialect`, Gemini/Groq flags and model names, Hindsight flags/URL/message, and `ffmpeg_available`. Model-status outputs include `configured`, `configured_model`, `model_available`, up to 25 `available_models`, and `message`.

**Success / failure.** Healthy: database connected and flags reflect reality. Hindsight offline: health still returns `200` with `hindsight_connected=false` and a message (health may wait up to 3 seconds). Failure: database check fails → `status="degraded"`; model listing errors are returned in `message`; status endpoints require auth (`401` without token); health is public and exposes configuration metadata. Plan limits are informational only; no route blocks usage when a limit is exceeded, and the "monthly" counters are all-time.

**Example.** On the current documentation host, `/health` would report `ffmpeg_available: false` and `hindsight_connected: false` unless a server is running; the dashboard would show `Hindsight Server Offline (Local DB Active)` and `Gemini Inference Engine: Not configured` if no key is set. The app still opens, and fallback mode can be used explicitly.

## 4.27 F27 — Edge TTS audio narration and voiceover studio

**Purpose.** Turns a content script or free text into a real MP3 narration with a selectable Microsoft Edge neural voice and adjustable speech rate. The audio can be previewed, downloaded, reused, and attached to an AI Video Producer project.

**Users and location.** Signed-in creators in two places: the compact **Edge TTS Voiceover Studio** panel attached to the active draft in `/studio`, and the narration section of `/video` → **AI Video Producer**. The Studio also has a **Produce Video with Stock Footage** button that navigates to `/video?contentId={item.id}&tab=producer`.

**User steps.**
1. Keep or edit the narration script (Studio prefills hook, body, and CTA from the active content item and always uses the content title for the audio label; the compact Studio panel hides the **Audio Track Label** field and saved-narration selector, which appear only in the non-compact Producer panel).
2. Choose a locale and neural voice, and adjust the **Speech Speed** slider (UI range `-30%` to `+40%`, step 5%; Studio also preselects a locale from the content language hint when Telugu, Hindi, or Spanish is detected).
3. Click **Generate Audio (MP3)** (or **Generate New Audio**).
4. After an MP3 is ready, use the inline audio player, click **Download MP3**, or change the text/voice/rate and click **Regenerate Current**.
5. In the AI Video Producer, generating audio or selecting a saved narration calls `persistProject({audioId})`, which creates or updates the project with that `audio_id`.

**Behind the scenes.**
1. The panel loads `GET /audio/voices` (Edge TTS voice list cached for one hour; stale cached voices are used if a refresh fails). The Producer workspace also loads `GET /audio` for up to 50 saved narrations and shows a **Previously Generated Narrations** selector.
2. **Generate** calls `POST /audio/generate` (rate-limited bucket `media_tts`, 60/min default). If text is blank and a content item is selected, the API composes hook + body + CTA. It rejects empty text and validates text length (15,000 characters), voice name pattern then catalog membership when the voice catalog is available, rate (`-50%` to `+100%`), and pitch (`-50Hz` to `+50Hz`).
3. `EdgeTTSService` streams audio chunks from Microsoft Edge TTS to a temporary file, tracks word/sentence boundaries for a duration estimate, requires non-empty output, and atomically moves the MP3 into `AUDIO_EXPORT_DIR`. FFprobe duration replaces the estimate when FFprobe is available.
4. The API stores a `GeneratedAudio` row with status `ready`, a `tts_audio` usage record (units 1, voice as `model_name`, character count metadata), and returns `audio_ready` derived from row status and file existence.
5. **Regenerate** calls `POST /audio/{audio_id}/regenerate`, updates the same row, writes a `tts_audio_regen` usage record, and deletes the old MP3 if the path changed. **Download/preview** uses `GET /audio/{audio_id}/file` (`download=true` for attachment); the browser fetches a blob with the Bearer token. The stored language label comes from Edge TTS voice metadata (or a locale fragment if metadata is unavailable), and duration uses ffprobe when available, otherwise Edge TTS boundary timing.

**Implementation map.**
- Frontend: `src/components/AudioNarrationPanel.tsx` (used by `StudioPage.tsx` and `VideoProducerStudio.tsx`); `fetchAuthorizedBlobUrl` / `downloadAuthorizedFile` in `services/api.ts`.
- API: `/audio/voices`, `/audio/generate`, `/audio/{id}/regenerate`, `/audio`, `/audio/{id}`, `/audio/{id}/file`, `DELETE /audio/{id}`.
- Services: `services/tts_service.py`, `services/video_service.py` (duration probe). Tables: `generated_audio`, `usage_records`; external: Microsoft Edge TTS online service; optional FFprobe.

**Data in / data out.** Generate input: `{title?, content_item_id?, text?, voice, rate, pitch}`. Output `GeneratedAudioResponse`: id, content_item_id, title, source_text, voice, language label, rate, pitch, mime_type, size_bytes, duration_seconds, status, error_message, audio_ready, timestamps. No `file_path` is returned.

**Success / failure.** Success: `201` with ready record and MP3; Studio/Producer can play and download it. Failure: `404` content item not owned; `400` empty text, invalid voice/rate/pitch, or voice not in the supported list; `422` schema pattern validation or Edge TTS returning no audio; `502` upstream synthesis/empty audio failure; `504` timeout (voice list `503` when unavailable with no cache); `429` own limiter. Edge TTS requires outbound network access; no API key is used. The UI currently exposes rate only (range `-30%` to `+40%`) and always sends `pitch: "+0Hz"`. There is no delete button in the panel, and `GET /audio/{id}` and `DELETE /audio/{id}` are API-only.

**Example.** Priya opens her approved Reel, edits the prefilled script to under 500 characters, selects `en-US-AriaNeural` at `+10%`, and clicks **Generate Audio (MP3)**. CreatorOS writes a unique MP3, records the narration linked to the content item, shows an audio player, and the Producer can later attach that same audio to a video project.

## 4.28 F28 — Coverr stock video search and script scene extraction

**Purpose.** Helps a creator turn a script into visual scene ideas and find real, licensed stock footage for each scene, with attribution built in.

**Users and location.** Signed-in creators on `/video` → **AI Video Producer**, in the **Stock Footage Search (Coverr)** and scene-step sections of `VideoProducerStudio`.

**User steps.**
1. Load or type a script (optional; the project can use a saved content item).
2. Click **Suggest Scenes from Script** to get up to five short visual search queries.
3. Edit or accept the search query, choose an orientation (default **All Orientations**), and click **Search Footage**; clicking a scene suggestion runs that query immediately.
4. Preview clips, use page buttons to see more results, and click **Select Clip** (clicking an already-selected result removes it; **Replace** swaps an existing selected clip).
5. Reorder or remove clips in the selected list.

**Behind the scenes.**
1. **Extract scenes** calls `POST /stock-videos/extract-scenes` (rate-limited bucket `media_stock`, 60/min). If `script_text` is absent it reads the owned content item and composes hook/body/CTA. It splits lines or sentences into at most `max_scenes` (UI sends 5). If `use_ai` is true and Gemini is configured, Gemini returns scene text, 2–4 word search query, and a visual note; any Gemini error is silently caught and the local keyword extractor is used. `extraction_source` states `gemini_llm` or `keyword_extractor`.
2. **Search** calls `GET /stock-videos/search` (rate-limited `media_stock`). Without `COVERR_API_KEY` it returns `503`. It calls the Coverr Stock Videos API (`https://api.coverr.co/videos`) with the key in the `x-api-key` header, `urls=true`, a zero-based page (`page - 1`), `page_size` (raised up to 3× and capped at 100 when local square/duration filtering is active), `sort` (`popular` default; UI sends none), and filter `is_premium:false` (plus `is_vertical:true` for portrait or `is_vertical:false` for landscape). It caches normalized responses in memory for `COVERR_CACHE_TTL_SECONDS` (1 hour default, up to 200 entries), truncates the query to 120 characters for Coverr, filters square/duration results locally, picks the preview URL (`mp4_preview` fallback `mp4`/`mp4_download`) and download URL (`mp4` fallback `mp4_download`/`mp4_preview`), derives effective resolution (default source bound 1920×1080, adjusted to the HD rendition label), computes aspect ratio and available-resolution labels, uses the Coverr title or first tags, and sets `Videos by Coverr` attribution plus a Coverr source URL (`https://coverr.co/videos/{slug}?...utm...`).
3. The browser plays Coverr/CDN-hosted preview media; the backend does not proxy preview bytes. nginx CSP allows `coverr.co`, `*.coverr.co`, `storage.googleapis.com`, and `storage.cloud.google.com` for images/media.
4. Selecting clips stores their metadata (including provider, available resolutions, download URL, attribution, optional scene label) in frontend state; the UI deduplicates by `provider:external_id` and builds its Video Credits list. If a project is already active, changes save immediately via `PATCH /video-studio/projects/{id}`; otherwise the selection is saved when the creator clicks **Save Project**/**Create Project Draft**, generates/selects audio, or starts a render (which creates the project). Up to 15 clips are allowed.

**Implementation map.**
- Frontend: `components/VideoProducerStudio.tsx`; calls `/stock-videos/extract-scenes`, `/stock-videos/search`.
- API: `GET /stock-videos/capabilities`, `GET /stock-videos/search`, `POST /stock-videos/extract-scenes`.
- Services: `services/stock_video_service.py` (Coverr client, URL/host validation, SSRF helpers, safe download used later by assembly), Gemini direct call for scene extraction. No new table for search results.
- External: Coverr API (`COVERR_API_KEY`), optional Gemini.

**Data in / data out.** Search query params: `query` required; `orientation`, `sort` (popular|trending|date), `page`, `per_page`, `min_duration`, `max_duration`, `provider` optional. The UI sends `query`, `orientation` only when not `all`, `page`, and `per_page=9` (it does not send `sort`). Search result item fields: provider (`coverr`), external_id, title, thumbnail_url, preview_url, download_url, duration, width, height, aspect_ratio, available_resolutions[], author_name (`Coverr`), author_url, source_url, attribution_text (`Videos by Coverr`), scene_label. Search response also includes total_results, attribution_credit, attribution_url, and optional rate_limit_remaining/rate_limit_reset parsed from `X-RateLimit-*` headers. Extract input: `{content_item_id?, script_text?, max_scenes, use_ai}`; output includes `scenes[]` and `extraction_source`.

**Success / failure.** Success: normalized results and scene suggestions render. Failure: `503` missing Coverr key or connection error; `504` Coverr timeout; `502` Coverr auth/upstream/invalid payload failure; `429` Coverr rate limit or own limiter; `400` disallowed provider, empty script, or Coverr parameter validation; `404` content item not owned; `422` request validation. Gemini scene extraction failure does not raise; it returns local keyword scenes and says so. The backend does not download clips during search.

**Example.** A script about exam preparation yields scenes such as "student typing laptop". Searching returns several portrait clips with author credits and durations. Priya selects two clips; their metadata and attribution are saved to the project draft.

## 4.29 F29 — AI Video Producer projects, background assembly, and final MP4 download

**Purpose.** Combines narration audio and selected stock clips into a finished vertical, horizontal, or square MP4, synchronized to the narration duration, with progress tracking, preview, download, and preserved attribution.

**Users and location.** Signed-in creators on `/video` → **AI Video Producer** (the default tab on `/video`), or via the Studio button **Produce Video with Stock Footage**.

**User steps.**
1. Select an existing project or start a new one; choose a saved script/content item or type script text.
2. Set the project title, aspect ratio (`9:16`, `16:9`, `1:1`), and transition (`crossfade` or `none`).
3. Generate narration or attach saved narration audio in the panel; selecting audio saves it to the project.
4. Add stock clips and arrange their order.
5. Click **Generate Final Video**. The page shows progress and polls every 1.2 seconds.
6. When status becomes completed, preview the final video and click **Download Final MP4**. A collapsible **Video Credits** panel shows per-source credits and a `Videos by Coverr` attribution link next to the player.

**Behind the scenes — project save.** `POST /video-studio/projects` creates a draft; `PATCH /video-studio/projects/{id}` updates it. Both verify owned content/audio links and validate each clip's provider is enabled (`coverr`) and `download_url` is HTTPS on the provider's initial host allowlist (`coverr.co`, `cdn.coverr.co`, `storage.coverr.co`) with no embedded credentials or non-443 port. Coverr search clips already carry `Videos by Coverr`; if a clip arrives without attribution text, the backend adds `Video by {author} on Coverr`. `attribution_summary` joins deduplicated `attribution (source URL)` entries with ` | `. Edits are rejected with `409` while a render is active. When Studio navigates with `contentId`, the Producer loads an existing project for that content item or prefills the title `{title} (Video)`, script from hook/body/CTA, aspect `16:9` for YouTube or `9:16` otherwise, and selects the newest saved narration linked to that item.

**Behind the scenes — render.**
1. `POST /video-studio/projects/{id}/render` (rate-limited bucket `media_render`, uses the AI limit 30/min) requires an owned project, not already rendering, FFmpeg available, a ready attached audio file, and at least one selected clip. It sets status `queued` at 5% and returns `202`.
2. An **in-process asyncio background task** (with its own DB session factory and a per-project `asyncio.Lock`) downloads clips safely: HTTPS, initial host allowlist `coverr.co`, `cdn.coverr.co`, `storage.coverr.co`; redirect hops (up to four) allow those suffixes plus `storage.googleapis.com` and `storage.cloud.google.com`; every hop checks DNS results against private/loopback/link-local/multicast/reserved/unspecified IPs; content type must be `video/*` or `application/octet-stream`; and the stream is capped at `MAX_STOCK_CLIP_MB` (80 MB). After each successful download the provider sends a non-fatal download telemetry PATCH to `/videos/{external_id}/stats/downloads` (5 s timeout; errors ignored). Duplicate URLs are downloaded once.
3. Each downloaded clip is probed for duration/resolution and must contain a valid video stream; missing probe duration falls back to the saved clip duration (or 5 s). `compute_timeline_plan()` trims clips proportionally with water-filling when total footage covers narration, reduces or disables the 0.5-second crossfade when segments are too short, or loops clips in order when footage is shorter than narration. FFmpeg uses xfade (fade) only when fade duration is above zero; otherwise it concatenates segments.
4. FFmpeg scales/crops every segment to the target dimensions (1080×1920, 1920×1080, or 1080×1080), sets 30 fps, encodes libx264 veryfast CRF 22 with AAC 192k 44.1 kHz, and writes a temporary dot-prefixed MP4 with a 240-second timeout. The output is named `project_{uuid4hex}.mp4`, moved atomically into `VIDEO_EXPORT_DIR`, and probed for final duration; downloaded stock clips live in a temporary directory that is cleaned up.
5. Progress statuses update the row (`queued` 5% → `downloading_clips` 15–<50% → `rendering` 60% → `completed` 100%). On success the task stores output metadata and a `usage_records` row (`video_assembly`, units 1, metadata project_id, clips_count, duration_seconds). Failures mark `failed`, reset progress to 0, keep selections, and store `error_message` (or a generic unexpected-render message). A prior output file is deleted after a successful re-render.
6. **File access** uses `GET /video-studio/projects/{id}/file` (`download=true` for attachment); the page fetches a blob URL with Bearer auth. `DELETE /video-studio/projects/{id}` is API-only and removes the final MP4.

**Implementation map.**
- Frontend: `components/VideoProducerStudio.tsx` (default export not used); embedded by `pages/VideoPage.tsx`; types in `types/api.ts`.
- API: `/video-studio/capabilities`, `/video-studio/projects` (GET/POST), `/video-studio/projects/{id}` (GET/PATCH/DELETE), `/video-studio/projects/{id}/render`, `/video-studio/projects/{id}/file`.
- Services: `services/video_assembly_service.py`, `services/stock_video_service.py` (rules for URL validation and safe download); tables: `video_projects`, `generated_audio`, `usage_records`, optional `content_items`; external: Coverr CDN downloads and FFmpeg/ffprobe.

**Data in / data out.** Project response includes id, links, title, script_text, aspect_ratio, transition_style, selected_clips[], status, progress_percent/message, output_ready, output_duration_seconds, output_size_bytes, attribution_summary, error_message, optional audio object, timestamps. The server output path is not returned.

**Success / failure.** Success: project created/updated; render returns `202`, background task completes, final MP4 preview/download works. Failure: `409` edit/render/delete during active render; `422` FFmpeg unavailable at render start; `400` missing/unready audio, no clips, or invalid clip URL; `404` project/reference missing; render task failures become `status="failed"` with `error_message` (for example Coverr download failure, SSRF/DNS block, size cap, invalid stream, or FFmpeg error). Because tasks are in-process, a backend restart loses an active render (the row can remain in an active status); there is no durable queue, cancel endpoint, or automatic retry.

**Example.** Priya selects a saved Reel, sets 9:16 with crossfade, attaches a 42-second narration, selects three portrait Coverr clips, and clicks **Generate Final Video**. The backend queues the job, downloads clips, trims them proportionally to 42 seconds, renders a 1080×1920 MP4 with the narration track, records `video_assembly` usage, and the UI shows the finished player and **Download Final MP4** with preserved Coverr credits.

## 4.30 Feature summary matrix

| ID | Feature | Primary endpoints | Main tables | Works without external services? |
|---|---|---|---|---|
| F01 | Creator registration | `POST /auth/register` | `users`, `subscription_plans` | Yes (no external call) |
| F02 | Sign-in / session restore | `POST /auth/login`, `GET /auth/me` | `users`, `revoked_tokens` | Yes |
| F03 | Demo login and seed | `POST /demo/login` | Demo-owned tables | Yes; Hindsight best effort |
| F04 | Logout revocation | `POST /auth/logout` | `revoked_tokens` | Yes |
| F05 | Onboarding / profile | `GET/PUT /onboarding` | `creator_*`, `social_accounts`, `users`, `memory_events` | Yes; Hindsight best effort |
| F06 | Dashboard | `GET /dashboard` | Multiple read-only tables | Yes; Hindsight flag false |
| F07 | Memory inspection | `GET /memory/inspect` | `memory_events` | Audit only; live list needs Hindsight |
| F08 | Before/After proof | `POST /memory/before-after-demo` | `content_feedback`, `creator_preferences`, `memory_events` | Preview only; real adaptation needs Gemini/Hindsight |
| F09 | Manual memory tools | `/memory/*` | `memory_events` + fallback reads | Audit/fallback; remote operations need Hindsight |
| F10 | Idea discovery | `/content/ideas*` | `content_ideas`, runs/messages | Preview only |
| F11 | Content generation | `POST /content/generate` | `content_items`, `content_versions`, runs | Preview only |
| F12 | Editing / versions | `/content/{id}*` | `content_items`, `content_versions` | Edit/versions yes; regenerate needs Gemini or preview |
| F13 | Feedback loop | `POST /content/{id}/feedback` | `content_feedback`, `memory_events` | Yes; sync needs Hindsight |
| F14 | Content Library | `/content*` | `content_items`, `content_versions`, `content_feedback` | Yes |
| F15 | Schedule from Library | `POST /calendar` | `content_schedules` | Yes |
| F16 | Smart Calendar | `/calendar*` | `content_schedules` | Yes |
| F17 | Agent Control Center | `/agents*` | runs, messages, usage | Preview only |
| F18 | Video upload/transcribe | `POST /video/upload` | `uploaded_videos`, `video_transcripts`, `usage_records` | Save yes; transcribe needs FFmpeg + Groq |
| F19 | Transcript import | `POST /video/transcript-import` | `uploaded_videos`, `video_transcripts` | Yes |
| F20 | Clip analysis | `POST /video/{id}/analyze` | `video_clips`, runs/messages | Preview only, grounded in real segments |
| F21 | Clip edit/export/download | `/video/clips/*` | `video_clips` | Edit yes; export needs FFmpeg + source file |
| F22 | Growth analytics | `/analytics/overview`, `/analytics/records` | `analytics_records`, content, schedules | Yes |
| F23 | Performance learning | `POST /analytics/learn` | runs/messages, feedback, analytics | Preview only |
| F24 | Demo reset | `POST /demo/reset` | Demo-owned tables | Yes; Hindsight clear best effort |
| F25 | Offline preview mode | Cross-cutting flag | Same as affected feature | Yes, with explicit labels |
| F26 | Usage and health diagnostics | `/health`, `/memory/*status` | Plans, usage, videos, events | Yes; external checks report unavailable |
| F27 | Edge TTS audio narration | `/audio/*` | `generated_audio`, `usage_records` | Partially; synthesis needs Edge TTS network service |
| F28 | Coverr stock search and scene extraction | `/stock-videos/*` | Project clip JSON (no search table) | Search needs Coverr key; scene extraction falls back to keywords |
| F29 | AI Video Producer project and render | `/video-studio/*` | `video_projects`, `generated_audio`, usage | Draft needs no external call; render needs audio, Coverr clip URLs, FFmpeg |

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

# 6. System Architecture

## 6.1 Architectural style

CreatorOS AI is a **modular monolith REST application** with a separate single-page frontend and external services for memory, AI, stock footage, narration, and media processing. There are no microservices or external message queues. Final video assembly runs as an **in-process asyncio background task** inside the backend process.

| Characteristic | Current implementation |
|---|---|
| Backend | Python 3.11+ (Docker image `python:3.11-slim`), FastAPI, Pydantic v2, SQLAlchemy 2, Uvicorn |
| Frontend | React 19, TypeScript, Vite, React Router 7, Tailwind CSS 4, Recharts, Axios |
| Primary database | SQLite file by default for local development; PostgreSQL 18 (`pgvector/pgvector:pg18`) in Docker Compose |
| Persistent memory | Hindsight HTTP service; per-user bank `{prefix}_user_{id}`; best-effort with local DB fallback |
| Text generation | Google Gemini via `google-genai` SDK; configured model validated with `models.list()` at runtime |
| Audio transcription | Optional Groq Whisper (`whisper-large-v3-turbo`) |
| Audio narration | Microsoft Edge TTS online neural speech via `edge-tts` SDK; no API key |
| Stock video | Coverr Stock Videos API via `httpx` with `x-api-key` header; CC0-style free clips with attribution `Videos by Coverr` |
| Media processing | Local FFmpeg/ffprobe executables invoked as subprocess argument lists (audio extraction, clip trim, duration probe, final video assembly) |
| Background work | In-process asyncio task for AI Video Producer renders, plus client polling every 1.2 s; no external job queue |
| API style | REST under `/api/v1`; OpenAPI docs at `/docs`; 71 operations across 14 route modules |
| Authentication | Stateless JWT Bearer tokens with server-side revocation for logout |
| Tenancy | Row-level ownership by `user_id`; every user-facing query filters by the authenticated user |
| Schema creation | SQLAlchemy `Base.metadata.create_all()` at FastAPI startup; Alembic migrations exist for migration-managed changes |

**Design consequences.**
- A single backend process handles HTTP, database writes, agent orchestration, Edge TTS, Coverr API calls, FFmpeg subprocesses, and render background tasks. A long multi-agent request occupies a worker for its whole duration, while final video assembly continues in an in-process task after the render request returns `202`.
- The frontend never talks directly to Gemini, Groq, Hindsight, PostgreSQL, Edge TTS, or FFmpeg. The backend calls Coverr for search and downloads; the browser may load Coverr/CDN-hosted preview images and video under the nginx CSP allowlist.
- Memory is an enhancement, not a hard dependency, for most routes. When Hindsight is unavailable, the app continues with local fallback facts and explicitly marks operations as unsynced.
- There is no durable job queue. Multi-agent work is synchronous within HTTP requests; video assembly is an in-process background task that is lost if the backend restarts. A client timeout can leave a run saved while the user sees an error.

## 6.2 High-level architecture

![CreatorOS AI high-level architecture](diagrams/d01_system_architecture.png)

*Figure 6-1. Browser, FastAPI backend, data stores, and external services. Diagram source: Appendix A, D01.*

The browser serves the React single-page app and calls the relative API base `/api/v1`. In development, Vite runs on port 5173 and proxies `/api` to `http://localhost:8000`. In Docker Compose, nginx serves the built static files on port 80 (published as `127.0.0.1:3000`) and proxies `/api/` to the `backend` container. The backend reaches PostgreSQL, upload/clip/audio/assembled volumes, Hindsight, Gemini, Groq, Microsoft Edge TTS, Coverr, and FFmpeg.

## 6.3 Layer responsibilities

| Layer | Components | Responsibilities | Must not do |
|---|---|---|---|
| Presentation | `frontend/src/pages`, `layouts`, `components`, `contexts` | Render pages, hold form state, call the REST API, display loading/error/empty states, store the JWT | Talk to databases or AI providers directly |
| API boundary | `backend/app/api/routes/*.py`, `schemas/*.py`, `api/deps.py`, `core/security.py` | Route paths, request validation, authentication, authorization/ownership checks, rate limiting, response serialization, HTTP status mapping | Contain long prompts or media subprocess logic |
| Orchestration and agents | `workflows/orchestrator.py`, `agents/*.py` | Select pipelines, manage run state, recall/reflect/retain memory, call agents in order, enforce schema validation, handle preview fallback | Return HTTP responses directly |
| Domain services | `services/*.py`, `memory/hindsight_service.py` | Registration/login/onboarding, demo seeding, dashboard aggregation, content/calendar helpers, video pipeline, Edge TTS narration, Coverr stock search/scene extraction, final video assembly, plan seeding, rate limiting, logging | Render HTML or manage React state |
| LLM clients | `llm/gemini_client.py`, `llm/groq_client.py` | HTTP/SDK calls, retries, timeouts, model validation, JSON extraction and schema validation, safe error classes | Decide product workflows or authorization |
| Persistence | `core/database.py`, `models/*.py`, `alembic/versions/` | SQLAlchemy sessions, 21 mapped tables (22 SQLite tables with `alembic_version`), relationships, indexes, FK rules | Enforce ownership; routes/services must add `user_id` filters |
| Platform/runtime | `main.py`, `core/config.py`, `core/logging_utils.py`, Dockerfiles, nginx, compose | App startup, CORS, safe 500 handler, logging with secret redaction, container wiring, proxy and static serving | Provide high availability, queues, or autoscaling |

### 6.3.1 Backend module map

```text
backend/app/
  main.py                  FastAPI app, lifespan, CORS, routers, global 500 handler
  core/
    config.py              Pydantic Settings; reads backend/.env and root .env
    database.py            Engine, SessionLocal, Base
    security.py            bcrypt hashing, JWT create/decode, get_current_user, revocation check
    logging_utils.py       Logging configuration and secret redaction
    rate_limit.py          In-memory per-process sliding-window limiter
  api/
    deps.py                get_db dependency
    routes/                auth, onboarding, dashboard, memory, agents, content, video,
                           audio, stock_video, video_studio, calendar, analytics, demo,
                           health (14 modules, 71 endpoints)
  models/                  21 SQLAlchemy tables across model modules (user, creator, content,
                           agent_memory, video, analytics, media_production)
  schemas/                 Pydantic request/response models (incl. media_production.py)
  services/                auth, onboarding, dashboard, video, demo, plan_seed,
                           tts_service, stock_video_service, video_assembly_service
  memory/                  Hindsight service wrapper and local fallback builders
  llm/                     Gemini and Groq clients
  agents/                  base agent contract plus 8 specialized agents
  workflows/               orchestrator.py (state machine and pipeline registry)
  tests/                   29 pytest tests with mocked external services
```

### 6.3.2 Frontend module map

| Area | Files | Purpose |
|---|---|---|
| Entry | `main.tsx`, `App.tsx`, `index.css` | Mount React, set routes, lazy-load pages |
| Routing guard | `components/ProtectedRoute.tsx` | Show restore spinner; redirect unauthenticated users to `/auth` |
| Shell | `layouts/AppShell.tsx`, `components/Sidebar.tsx` | Persistent navigation, profile summary, sign out, mobile header |
| Contexts | `contexts/AuthContext.tsx`, `contexts/ToastContext.tsx` | JWT/user session and transient toast messages |
| API layer | `services/api.ts`, `types/api.ts` | Axios instance with base URL, 45-second timeout, Bearer interceptor; `fetchAuthorizedBlobUrl` and `downloadAuthorizedFile` for JSON-unfriendly authenticated files; shared TypeScript types |
| Pages | 10 page components under `pages/` | Auth, Onboarding, Dashboard, Studio, Memory, Agents, Video, Library, Calendar, Analytics |
| Specialized components | `AgentPipelineGraph.tsx`, `MemoryUsedBadge.tsx`, `AudioNarrationPanel.tsx`, `VideoProducerStudio.tsx` | Execution graph, memory-source badge, Edge TTS narration panel (compact Studio and full Producer modes), stock-search/video-project/render workspace |

All routes except `/auth` are wrapped in `ProtectedLayout` (auth guard, shell, Suspense). Unknown paths redirect to `/dashboard`. The eight feature pages after Dashboard are lazy-loaded; Auth and Dashboard are eagerly imported. There is **no `ErrorBoundary.tsx`** in the current source tree; render errors are not caught by a component boundary.

## 6.4 Configuration and runtime wiring

- Settings are loaded by `pydantic-settings` from `backend/.env` first, then `backend/../.env`, with process environment variables taking precedence. Unknown keys are ignored. Real credential values are never printed in this document.
- Default values include `APP_NAME="CreatorOS AI"`, `ENVIRONMENT="development"`, `BACKEND_HOST="0.0.0.0"`, `BACKEND_PORT=8000`, `ACCESS_TOKEN_EXPIRE_MINUTES=1440`, `DATABASE_URL` pointing to `backend/creatoros_local.db`, and `CORS_ORIGINS` for `localhost:5173` and `127.0.0.1:5173`.
- In production (`ENVIRONMENT=production`), a validator rejects a JWT secret shorter than 32 characters or one of the known weak defaults. The error is raised at settings construction time, so the backend refuses to start with an unsafe secret in production mode.
- `GEMINI_MODEL` defaults to `gemini-3.1-flash-lite`; `GEMINI_TIMEOUT_SECONDS=45`; `GEMINI_MAX_RETRIES=2`.
- `GROQ_MODEL` defaults to `openai/gpt-oss-120b` (used only for model-status checks in the current code); `GROQ_WHISPER_MODEL` defaults to `whisper-large-v3-turbo`.
- `HINDSIGHT_API_URL` defaults to `http://localhost:8888`; `HINDSIGHT_BANK_ID_PREFIX="creatoros"`; `HINDSIGHT_TIMEOUT_SECONDS=20`.
- `MAX_UPLOAD_MB=100`; `UPLOAD_DIR` defaults to `backend/uploads`; `CLIP_EXPORT_DIR` defaults to `backend/processed_clips`; `AUDIO_EXPORT_DIR` defaults to `backend/processed_clips/audio`; `VIDEO_EXPORT_DIR` defaults to `backend/processed_clips/assembled`; `FFMPEG_PATH="ffmpeg"`; `FFPROBE_PATH="ffprobe"` (FFmpeg resolution also searches WinGet on Windows; ffprobe falls back to the sibling beside resolved FFmpeg).
- `EDGE_TTS_DEFAULT_VOICE="en-US-AriaNeural"` (declared but not read by runtime code), `EDGE_TTS_MAX_CHARS=15000`, `EDGE_TTS_TIMEOUT_SECONDS=45`.
- `COVERR_API_KEY=""`; `COVERR_API_BASE_URL="https://api.coverr.co"`; `COVERR_TIMEOUT_SECONDS=20`; `COVERR_CACHE_TTL_SECONDS=3600`; `MAX_STOCK_CLIP_MB=80`.
- `RATE_LIMIT_AUTH_PER_MINUTE=30`, `RATE_LIMIT_AI_PER_MINUTE=30`, and `RATE_LIMIT_MEDIA_PER_MINUTE=60` configure the in-memory limiter.

**CORS.** The app uses `CORSMiddleware` with the parsed `CORS_ORIGINS` list, credentials allowed, all methods, and all headers. Compose sets origins for `localhost:5173`, `localhost:3000`, and `127.0.0.1:3000`.

**Startup.** At FastAPI lifespan start, the app creates `UPLOAD_DIR`, `CLIP_EXPORT_DIR`, `AUDIO_EXPORT_DIR`, and `VIDEO_EXPORT_DIR`, runs `Base.metadata.create_all(bind=engine)`, seeds the three default subscription plans, and logs initialization. Local Uvicorn startup does not run Alembic automatically; the backend Docker command runs `alembic upgrade head` before Uvicorn. See Chapter 10 for execution order.

## 6.5 Frontend architecture and request handling

1. `main.tsx` mounts `<App />`. `ToastProvider` wraps `AuthProvider`, which wraps `BrowserRouter`.
2. On mount, `AuthProvider` reads `localStorage["creatoros_access_token"]`. If present, it calls `GET /auth/me`; on failure it removes the token. `loading` gates route rendering.
3. Login, register, and demo login all call `setSessionFromToken()`, which saves the token and sets the user object.
4. `apiClient` is an Axios instance with `baseURL` from `VITE_API_BASE_URL` (default `/api/v1`) and a **45-second timeout**. A request interceptor adds `Authorization: Bearer <token>` when present. There is no automatic token refresh and no global 401 redirect interceptor. `fetchAuthorizedBlobUrl(path)` and `downloadAuthorizedFile(path, filename)` use `fetch()` with the same base URL and explicit Bearer header for audio previews/downloads, clip download, and final video preview/download; object URLs are revoked on cleanup.
5. Pages fetch their own data in `useEffect` hooks and hold data in local component state. There is no global data cache such as React Query. After mutations, pages usually reload the full list or dashboard.
6. The UI uses a dark “glass panel” Tailwind style, icons from `lucide-react`, route icons in the sidebar, and Recharts for analytics. There is no top-level `ErrorBoundary` component in the codebase.
7. By default the SPA uses the relative base `/api/v1`: Vite proxies `/api` in development (`vite.config.ts`), and nginx proxies `/api/` to `backend:8000` in Compose (`frontend/nginx.conf`). `VITE_API_BASE_URL` can override the base at build time. If a deployment serves the SPA and API on separate origins, that API origin must be added to `CORS_ORIGINS` and allowed by the CSP `connect-src`.

**Frontend limitations that follow from this design.**
- A 45-second Axios timeout is shorter than some multi-agent or FFmpeg workflows can take. The backend may finish later; the saved run appears after a refresh. Video assembly avoids this by returning `202` and polling, but polling has no timeout or backoff and ignores transient poll errors.
- Search in Library fires a request on every keystroke with no debounce.
- Some API capabilities have no UI controls: editing a memory text, custom idea rejection reason, setting `published_verified`, viewing `updated_strategy`, analytics record editing/deletion, content section regeneration instruction input, audio pitch and deletion, project deletion, and video project cancel/retry controls.
- `VideoPage` has two tabs: **AI Video Producer** (the default unless `?tab=repurpose` is present) and **Repurpose Video** (upload/transcript/clip workflow).

## 6.6 Multi-agent orchestration



### 6.6.1 Agent contract

Every specialized agent extends `BaseAgent` in `backend/app/agents/base.py` and receives an `AgentExecutionContext` containing the user and run IDs, step order, request text, workflow type, creator profile, preferences, recalled memories, reflection summary, prior handoffs, platforms, format, optional language/tone overrides, extra inputs, and the preview-fallback flag.

Each agent declares a name, a role summary, a Pydantic output model, a prompt builder, and optionally a `fallback_builder`. `execute()` builds the prompt, calls Gemini structured generation, validates the result with the output schema, and returns an `AgentHandoff` with agent name, task ID, status (`completed`, `failed`, or `needs_review`), structured output, evidence/memory references, validation warnings, next recommended action, model used, tokens used, duration, error message, and error status code. If Gemini is unavailable or fails, the base agent either uses the fallback builder when allowed or returns a failed handoff with the mapped status.

### 6.6.2 Workflow pipelines

| Workflow type | Ordered agents in current code | Triggered by |
|---|---|---|
| `idea_discovery` | CreatorIntelligenceAgent → ResearchTrendAgent → ContentStrategyAgent | `POST /content/ideas/generate` |
| `script_generation` | CreatorIntelligenceAgent → ScriptWriterAgent → BrandVoiceAgent | `POST /content/generate` with one platform or adaptation off; Agent Control Center |
| `cross_platform_campaign` | CreatorIntelligenceAgent → ScriptWriterAgent → PlatformAdaptationAgent → BrandVoiceAgent | `POST /content/generate` with adaptation on and more than one platform; Agent Control Center |
| `full_autonomous_pipeline` | CreatorIntelligenceAgent → ResearchTrendAgent → ContentStrategyAgent → ScriptWriterAgent → PlatformAdaptationAgent → BrandVoiceAgent | Agent Control Center only |
| `video_repurposing` | CreatorIntelligenceAgent → VideoIntelligenceAgent → BrandVoiceAgent | `POST /video/{video_id}/analyze` (the Control Center UI hides this option) |
| `performance_learning` | PerformanceLearningAgent → ContentStrategyAgent | `POST /analytics/learn`; Agent Control Center |

An unknown workflow falls back to `full_autonomous_pipeline`. The Control Center schema accepts the five non-video workflows; `video_repurposing` is accepted by the internal orchestrator and is triggered by the video route.

### 6.6.3 Run state and persistence

![Orchestrator state diagram](diagrams/d06_orchestrator_states.png)

*Figure 6-2. Agent-run states and side effects. Diagram source: Appendix A, D06.*

1. The orchestrator inserts an `AgentRun` with status `pending` and commits, so the run has an ID even if the process stops immediately afterward.
2. **Missing-information gate:** if the user has no `CreatorProfile` and the trimmed request is shorter than 10 characters, the run becomes `needs_review` with a message asking for onboarding or a topic/audience description. No agents run and no usage tokens are recorded (the early return happens before usage recording).
3. Otherwise it sets status `running`. It loads the profile/preferences (using defaults if absent), calls Hindsight recall with a query containing the workflow and request, and records a `recall` entry in `memory_operations`. Recall may return Hindsight memories or relational fallback facts.
4. For `idea_discovery`, `performance_learning`, and `full_autonomous_pipeline`, it also calls Hindsight reflect with a style/hook/topic question and records the operation. Reflection text is passed to the agents only when the call actually synced.
5. It gathers up to 12 recent content titles plus up to 10 rejected idea titles into `extra_inputs.existing_titles`. For `performance_learning`, it adds the latest 10 feedback rows and latest 15 analytics records with their sample flags.
6. Agents run sequentially. Each handoff is stored immediately as an `AgentMessage` and committed. `handoffs` gives later agents access to earlier structured outputs. A failed handoff stops the loop; `needs_review` or BrandVoice `approved=false` marks the run for review.
7. If no agent failed, a lesson is retained in Hindsight: a PerformanceLearning `durable_memory_lesson` (kind `feedback_lesson`); otherwise a summary of the ScriptWriter title and platforms; otherwise the top two ResearchTrend titles. A retain result is appended to `memory_operations`.
8. The orchestrator always records a `UsageRecord(action_type="agent_run", units=1)` after the loop (including failed runs), and a second `llm_tokens` record when total tokens exceed zero. Token usage is the sum of agent handoff tokens.
9. It saves duration, memory operations, memory summary, final outputs keyed by agent name, completion time, and the final status (`completed`, `failed`, or `needs_review`) plus summary/error text. The serialized run includes `error_status_code` for the route to map when failed.

**Important behavior.** Memory is retained only after a fully successful pipeline, not after a failed run. Failed runs still consume the run usage unit, and partial token usage is included in the token record because the usage block runs after the loop regardless of failure. Agent messages are committed one by one, so a later agent failure does not erase earlier steps.

## 6.7 Request and data lifecycle

![Request data flow](diagrams/d10_request_data_flow.png)

*Figure 6-3. Typical authenticated request flow through middleware, routes, services, database, and external systems. Diagram source: Appendix A, D10.*

1. A browser request leaves Axios with the JSON body (if any) and `Authorization: Bearer <JWT>`.
2. CORS middleware handles browser preflight where needed. FastAPI matches the route under `/api/v1`. For public routes (`/health`, `/auth/register`, `/auth/login`, `/demo/info`, `/demo/login`) no token is required.
3. For protected routes, `get_current_user` reads the Bearer token, decodes and validates signature and expiry, rejects missing/invalid/inactive users, loads the `User`, and (for tokens with a `jti`) checks `revoked_tokens`. The dependency yields a live SQLAlchemy session via `get_db` and closes it when the request ends.
4. Pydantic validates path, query, and body inputs before the route body runs. Selected routes call the in-memory rate limiter keyed by client identity and bucket (`auth`, `demo`, `ai_*`, `media_tts`, `media_stock`, `media_render`).
5. The route enforces ownership for resource IDs before reading or mutation. Services and the orchestrator run inside the request (with async Gemini/Hindsight/Edge TTS/Coverr calls awaited), using the request's database session. The video render route commits `queued` state, starts an in-process asyncio task with its own session factory, and returns `202`; the task later updates `video_projects` progress and status.
6. Database writes commit at defined points. For content generation, the agent run is committed step by step and then the created content rows are committed; for video export, the clip status is committed before an error is raised. This matters for retries: inspect state after any error.
7. The route returns a JSON response. Unhandled exceptions are caught by the global handler, logged without secret values, and returned as `500 {"detail": "An internal server error occurred. Check server logs for details."}` without a stack trace.

**Authorization model.** CreatorOS uses ownership checks, not role-based teams. There is no admin role, organization, or sharing. A resource belonging to another user is returned as `404` (not `403`) where ownership is checked through a user-scoped query. The `/demo/reset` route uses an explicit `403` for a non-demo caller.

**Error model.** Planned errors use `HTTPException` or the custom LLM exception hierarchy (`GeminiServiceError` subclasses carry HTTP status codes such as `401`, `404`, `429`, `502`, `503`, `504`). Some routes map a failed orchestrator run to that code; others pre-check configuration and raise `503`. Validation errors use FastAPI's `422` structure. A `200` response can still carry truthful failure flags for Hindsight operations, invalidate, and demo fallback notes.

## 6.8 Authentication and security architecture

![Authentication lifecycle](diagrams/d03_auth_lifecycle.png)

*Figure 6-4. Registration, sign-in, token use, restore, and logout revocation. Diagram source: Appendix A, D03.*

- Passwords are hashed with bcrypt using 12 rounds, which is intentionally slow against guessing. The plain password is never stored or logged.
- JWTs use HS256 and the configured secret. Claims are `sub` (user ID), `email`, `jti` (UUID), `iat`, and `exp` (default 24 hours). The frontend stores the token in `localStorage`, so any XSS would expose it; this is a documented residual risk in Chapter 12.
- `get_current_user` checks `token_type == "access"`, verifies the signature and expiry, loads the user, rejects inactive users, and checks revocation for tokens that contain `jti`. Tokens issued before the revocation feature lack `jti` and remain valid until expiry.
- Logout inserts `(jti, expires_at)` into `revoked_tokens` if not already present and prunes expired rows. It is not rate-limited. A database failure during revocation is rolled back and swallowed, so logout can report success while the token stays valid until expiry.
- The frontend guards routes in the browser and shows login errors, but the API is the security boundary. Any API caller must present a valid, unrevoked token for protected routes.
- The backend validates the production JWT secret at settings load. The Compose file sets `ENVIRONMENT=production`, so startup fails unless a strong `JWT_SECRET_KEY` is supplied.

Security layers, controls, and gaps are detailed in Chapter 12.

## 6.9 Data architecture overview

CreatorOS has 21 mapped SQLAlchemy tables plus Alembic's `alembic_version` table in SQLite. The entities form four groups:

| Group | Tables | Purpose |
|---|---|---|
| Identity and workspace | `users`, `revoked_tokens`, `subscription_plans`, `creator_profiles`, `creator_preferences`, `social_accounts` | Account, authentication state, plan, creator identity/voice, platform handles |
| Content and planning | `content_ideas`, `content_items`, `content_versions`, `content_feedback`, `content_schedules` | Idea backlog, drafts/posts, version history, learning signals, editorial calendar |
| Operations and analytics | `uploaded_videos`, `video_transcripts`, `video_clips`, `analytics_records`, `agent_runs`, `agent_messages`, `usage_records`, `memory_events` | Video pipeline, CSV-free manual metrics, agent traces, token/run usage, memory audit |
| Audio narration and video production | `generated_audio`, `video_projects` | Edge TTS narration records and MP3 metadata; AI Video Producer draft/render projects, selected clip JSON, progress, and final MP4 metadata |

Every domain row (except shared plans) carries `user_id` with `ON DELETE CASCADE` from `users`, and demo-owned data is deleted with the demo user on reset. JSON lists and objects are stored in SQLAlchemy `JSON` columns for flexible structures such as niches, platforms, transcript segments, agent output, and memory operations. Ownership is enforced in code; the database does not use row-level security. Full columns, constraints, and indexes are in Chapter 8, and entity-relationship diagrams are D08 and D09.

## 6.10 Deployment architecture

CreatorOS supports two execution topologies that were inspected in the repository. The Compose topology could not be started during this documentation session because Docker was unavailable on the host.

### 6.10.1 Local development topology

1. Developer runs the backend with Uvicorn (`uvicorn app.main:app --reload --port 8000`) from `backend/` using a Python virtual environment, usually with SQLite.
2. Developer runs Vite (`npm run dev`) from `frontend/`, served on `http://localhost:5173`. Vite proxies `/api` to `http://localhost:8000`; Axios uses the relative default base `/api/v1`.
3. External services are optional: Gemini key enables real agents and AI scene queries; Groq key and local FFmpeg enable automatic transcription; Hindsight at `http://localhost:8888` enables remote persistent memory; outbound internet enables Edge TTS narration (no key); a Coverr API key enables stock search; local FFmpeg/ffprobe enable clip export, narration duration probing, and final assembly. Without them, the app registers/logs in, manages local workspaces, uses local fallback memory, and offers labelled preview generation and keyword scene fallback.

### 6.10.2 Docker Compose topology

| Compose service | Image or build | Published ports | Persistent storage | Key environment |
|---|---|---|---|---|
| `postgres` | `pgvector/pgvector:pg18` | `5432:5432` (all host interfaces) | Named volume `pg_data` at `/var/lib/postgresql/18/docker` | `POSTGRES_USER`, `POSTGRES_PASSWORD` (fallback `creatoros_pass`), `POSTGRES_DB`; healthcheck `pg_isready` |
| `hindsight` | `ghcr.io/vectorize-io/hindsight:latest` | `127.0.0.1:8888`, `127.0.0.1:9999` | Uses Postgres database with schema `hindsight` | Gemini provider/model/key; depends on healthy Postgres |
| `backend` | Build `./backend` | `8000:8000` (all host interfaces) | Volumes `upload_data` at `/app/uploads`, `clip_data` at `/app/processed_clips` (also holds `audio/` and `assembled/`) | `ENVIRONMENT=production`; Postgres URL via `psycopg`; JWT secret and AI keys from env; `HINDSIGHT_API_URL=http://hindsight:8888`; `COVERR_API_KEY`; `AUDIO_EXPORT_DIR=/app/processed_clips/audio`; `VIDEO_EXPORT_DIR=/app/processed_clips/assembled`; `EDGE_TTS_DEFAULT_VOICE`; CORS includes ports 5173 and 3000 |
| `frontend` | Build `./frontend`; nginx serves static build | `127.0.0.1:3000:80` | None | Depends on backend; nginx proxies `/api/` and serves SPA routes with fallback |

All services restart unless stopped. Backend startup waits for PostgreSQL health. The backend Dockerfile command runs `alembic upgrade head` **before** starting Uvicorn, so Compose applies all three migrations automatically inside the backend container; there is no separate migration service. FastAPI's lifespan then calls `Base.metadata.create_all()` for any missing tables. For local runs outside Docker, run `alembic upgrade head` manually when migrations are needed. The backend image installs FFmpeg (which includes ffprobe) and runs as root by default (no `USER` instruction in `backend/Dockerfile`); see Chapter 12 for the verified controls and gaps. Compose starts in production mode, so `JWT_SECRET_KEY` must be set to a strong value in `.env` or backend startup fails by design.

### 6.10.3 Startup sequence

![Startup sequence](diagrams/d11_startup_sequence.png)

*Figure 6-5. Configuration, database creation, plan seeding, and external readiness checks at startup. Diagram source: Appendix A, D11.*

## 6.11 Cross-cutting concerns

| Concern | Implementation | Architectural limitation |
|---|---|---|
| Logging | `core/logging_utils.py` configures logging and redacts configured secret values from log records; LLM clients log request latency and token counts | Logs go to process output; there is no centralized log shipping or request ID tracing across services |
| Rate limiting | `core/rate_limit.py` in-memory sliding-window limiter (60-second window, timestamp deque per `scope:client_host`) keyed per process/client and bucket. 16 limited routes: `POST /auth/register`, `POST /auth/login`, `POST /demo/login`, `POST /demo/reset`, `POST /content/ideas/generate`, `POST /content/generate`, `POST /content/{id}/regenerate-section`, `POST /memory/before-after-demo`, `POST /video/{id}/analyze`, `POST /analytics/learn`, `POST /agents/orchestrate`, `POST /audio/generate`, `POST /audio/{id}/regenerate` (`media_tts`, 60/min), `GET /stock-videos/search`, `POST /stock-videos/extract-scenes` (`media_stock`, 60/min), and `POST /video-studio/projects/{id}/render` (`media_render`, uses AI limit 30/min) | Not shared across workers/processes; resets on restart; behind nginx all users may share the proxy address bucket. Upload, logout, file streaming, project/audio CRUD, memory tools, feedback, and most CRUD routes are not limited |
| Upload and media safety | Upload extension allowlist, MIME prefix check, UUID stored filenames, resolved-path containment, size limit enforced during chunked read. Narration input bounded by `EDGE_TTS_MAX_CHARS`; Coverr downloads enforce HTTPS host/DNS/redirect/content-type checks and `MAX_STOCK_CLIP_MB` streaming limit. Output paths stay inside export directories | Upload request body is buffered in memory up to the limit before writing; no antivirus/content scanning; external stock clips are trusted only after validation, not content-scanned |
| Prompt safety | All prompts include creator data, untrusted feedback/transcript/topic content, and delimiters; Video transcript is explicitly marked untrusted with time-range constraints | Prompt injection cannot be fully eliminated; output validation/schema checks reduce but do not remove risk; model output can still be wrong or biased |
| Timeouts and retries | Gemini and Groq clients have bounded retries and timeouts (45s defaults); Hindsight client 20s; Edge TTS 45s; Coverr 20s; FFmpeg clip trim 120s; FFmpeg assembly 240s; Axios 45s; nginx proxy 180s | Multi-agent requests can exceed the browser timeout; video assembly is background but not durable across restarts; no resumable job exists |
| Data integrity | Pydantic schemas, DB constraints, ownership filters, source-labelled preview output, data-integrity labels for sample analytics | Plan quotas are not enforced; "monthly" counters are all-time; `published_verified` is not reachable through normal routes |
| Internationalization | Creator language preferences flow into prompts (for example Telugu-English) | UI strings are English only; no locale framework |
| Accessibility | Semantic buttons/labels and keyboard-focusable controls in most pages; no render error boundary | No automated accessibility audit was run; custom toggles and small text sizes need manual review |

<!-- END-ARCH -->

# 7. Data Flow Diagrams and Data Movement

This chapter explains how data moves through CreatorOS AI from entry to storage and reuse. It covers the end-to-end data lifecycle, memory movement, the content learning loop, the uploaded-video pipeline, the narration/stock-footage/video-production pipeline, analytics flow, and data retention. It distinguishes clearly between data that is authoritative in the CreatorOS relational database and data that is held by external services.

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
| Uploaded video repurposing | Uploaded media or typed transcript | File in `uploads/` plus `uploaded_videos`, `video_transcripts`, `video_clips`, `usage_records` | Audio goes to Groq Whisper when configured; transcript segments go to Gemini; a work summary may be retained in Hindsight; exported clip MP4 stays in `processed_clips/` |
| Narration and AI Video Producer | Script text, voice/rate, Coverr search/scene queries, selected clips, aspect/transition | `generated_audio` + MP3 in `processed_clips/audio`; `video_projects` (clip JSON, attribution, status, output metadata) + final MP4 in `processed_clips/assembled`; `usage_records` (`tts_audio`, `tts_audio_regen`, `video_assembly`) | Script text goes to Microsoft Edge TTS; search queries go to Coverr; optional Gemini scene queries; stock clips download temporarily from Coverr/CDN with SSRF checks; browser loads Coverr previews under CSP |
| Analytics | Manually logged post counts or demo sample rows | `analytics_records` | Latest rows and feedback are included in Performance Learning prompts; durable lesson is retained in Hindsight |
| Memory | Profile facts, feedback, decisions, summaries, manual entries | `memory_events` local audit only | The memory content itself lives in Hindsight under per-user banks; local fallback reads relational data |

## 7.2 Request data flow pattern

The standard request path is shown in Figure 6-3 (D10). Data movement follows this pattern:

1. **Browser state → JSON request.** React form state is collected into a JSON body or `FormData`; Axios adds the Bearer token.
2. **Transport boundary.** nginx (Compose) or direct CORS (development) forwards to FastAPI. FastAPI/Pydantic validates and coerces types; invalid data becomes `422` before any database or AI call.
3. **Identity and ownership.** The JWT resolves the `User`; the route uses `user.id` in every create/filter call. Resource IDs owned by another user yield `404`.
4. **Service/orchestrator computation.** Data is combined from the database (profile, preferences, recent feedback, analytics, prior content titles), Hindsight recall/reflect, and user input.
5. **External call boundary.** Gemini receives prompt text built by an agent or direct route helper; Groq receives an audio file path/stream; Hindsight receives retained text; Edge TTS receives narration text/voice/rate/pitch; Coverr receives search queries and clip downloads; FFmpeg receives validated local paths and argument lists. Inputs are sanitized where the memory service scrubs credentials; Coverr connection errors do not print request URLs containing secrets.
6. **Persistence boundary.** Validated outputs are stored in relational rows; a failed run message is stored with error status; external calls that fail do not erase earlier committed steps. Files (MP3, clips, assembled MP4, uploaded media) are stored on disk, with only metadata and paths in the database.
7. **Response.** The route serializes Pydantic response models. The browser replaces or merges local component state and may trigger a refresh request. Video assembly returns `202`; the page then polls project status every 1.2 s while active.

There is no hidden browser-to-database, browser-to-Gemini, browser-to-Groq, browser-to-Hindsight, browser-to-Edge TTS, or browser-to-FFmpeg path. The browser does load Coverr-hosted preview media directly, allowed by nginx CSP. There is no server push (WebSocket/SSE); the only polling loop is the AI Video Producer render-status check.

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

## 7.6 Narration, stock search, and AI Video Producer data flow

![Audio, stock video, and video assembly pipeline](diagrams/d13_media_production.png)

*Figure 7-4. Edge TTS narration, Coverr stock search, and AI Video Producer assembly. Diagram source: Appendix A, D13. The step-by-step walkthrough is Flow M in Chapter 5.*

**Narration path.**
1. `AudioNarrationPanel` calls `GET /audio/voices` (Edge TTS voice catalog cached in memory for one hour; stale cache used if refresh fails) and optionally loads saved narrations from `GET /audio` (latest 50, optional `content_item_id` filter).
2. **Generate** posts text/content item, voice, rate, and pitch to `POST /audio/generate`. The route composes hook/body/CTA when text is blank, validates length/voice/rate/pitch, streams MP3 chunks from Microsoft Edge TTS to a temporary file, tracks word/sentence boundaries, probes duration with ffprobe when available, stores a `generated_audio` row with status `ready`, adds a `tts_audio` usage row, and returns metadata without the server file path.
3. **Regenerate** uses the same flow on an existing row, updates it in place, records `tts_audio_regen`, and deletes the old MP3 if the path changed. **Preview/download** streams `GET /audio/{id}/file` with `inline` or `attachment` disposition; the browser fetches a blob with its Bearer token. The API-only `DELETE /audio/{id}` removes the row and its MP3.

**Stock search and scene path.**
1. `POST /stock-videos/extract-scenes` splits a script/content item into up to `max_scenes` texts and asks Gemini for 2–4 word Coverr queries when configured. Any Gemini error falls back to local keyword extraction and reports `extraction_source="keyword_extractor"`; no LLM usage row is written for this direct call.
2. `GET /stock-videos/search` requires `COVERR_API_KEY`, sends `query` (truncated to 120 chars), `urls=true`, zero-based `page`, `page_size`, `sort`, and `filter=is_premium:false` (plus vertical filters) to `https://api.coverr.co/videos` with `x-api-key`. It normalizes hits (preview/download/preview URLs, duration, dimensions, effective resolution, available-resolutions labels, aspect ratio, title, Coverr attribution), filters square/duration locally, caches the response for 1 hour (up to 200 entries), and returns metadata.
3. The frontend shows previews and a **Video Credits** panel; selected clips hold metadata only, not downloaded bytes.

**Project and render path.**
1. `POST/PATCH /video-studio/projects` saves draft fields, owned content/audio references, validated selected clips (HTTPS on Coverr initial hosts), and the deduplicated attribution summary.
2. `POST /video-studio/projects/{id}/render` returns `202` and starts an in-process asyncio task after checking FFmpeg, ready audio, and clips. A fresh DB session factory is used inside the task.
3. The task downloads selected clips into a temporary directory (HTTPS host/DNS/SSRF checks, redirect limit, MIME check, 80 MB cap, download telemetry ping), probes each with ffprobe, computes a duration-matched timeline plan (trim or loop, optional crossfade), runs FFmpeg to scale/crop and encode the MP4, atomically writes `project_{uuid}.mp4` into `VIDEO_EXPORT_DIR`, and removes temporary clips. It updates status/progress in `video_projects`, records a `video_assembly` usage row on success, and deletes an older output file if replaced. Failures mark status `failed` at 0% with selections preserved and an error message.
4. `GET /video-studio/projects/{id}/file` streams or downloads the finished MP4 with ownership checks. `DELETE /video-studio/projects/{id}` (API-only) blocks while active and deletes the output file.

**Background-task boundary.** Render tasks are not durable. A backend restart during `queued`, `downloading_clips`, or `rendering` loses the task and can leave the row in an active status, which blocks edit/render/delete with `409`. There is no cancel endpoint, retry queue, or external worker.

## 7.7 Analytics, feedback, and performance learning data flow

1. **Sources.** Real metrics come from manual `POST /analytics/records`. Demo metrics come only from demo seeding with `is_sample_demo=true`. Content-derived counts come from `content_items` and `content_schedules`.
2. **Overview aggregation.** The overview query loads all records for the user (no pagination), all content and schedules, and feedback ordered by creation. It computes totals over all records and splits counts by sample flag; the data label states which mix exists.
3. **Chart inputs.** `performance_trends` supplies per-record date, platform, views, and saves to the Recharts area chart; `platform_distribution` sums content item counts by platform for the bar chart.
4. **Learning trigger.** `POST /analytics/learn` runs a workflow with the last 10 feedback rows and last 15 analytics rows. Each analytics row includes `is_sample_demo`, so the agent can state the caveat honestly. The workflow's durable lesson is retained in Hindsight.
5. **No automatic sync.** CreatorOS does not call any social platform analytics API. Counts exist only when a user, test, or demo seeder writes them.
6. **UI behavior.** The Analytics page displays the integrity banner, totals, charts, insight panel, and feedback history. It does not display `updated_strategy` or run trace from the performance-learning response.

## 7.8 Data classification and retention summary

| Data class | Examples | Where stored | Retention and deletion in current code |
|---|---|---|---|
| Account identifiers and credentials | Email, full name, bcrypt hash, plan | `users` | No self-service account deletion endpoint; deletion exists only for demo reset |
| Authentication session state | JWT in browser; revoked `jti` rows | Browser storage; `revoked_tokens` | Token expires after configured minutes; expired revoked rows pruned during logout; browser token removed on logout |
| Creator profile data | Niche, audience, tone, goals, avoided topics, handles | `creator_profiles`, `creator_preferences`, `social_accounts` | Updated by onboarding; no separate delete; removed with user cascade only on demo reset |
| Creative work | Ideas, content items, versions, feedback | `content_ideas`, `content_items`, `content_versions`, `content_feedback` | Content items can be deleted by owner; versions and feedback cascade; ideas have no delete endpoint |
| Planning data | Internal schedule entries | `content_schedules` | Owner can delete entries; content FK becomes null on content deletion |
| Uploaded media and derivatives | Uploads, extracted audio, transcripts, clips, exported clip MP4s | `uploads/` and `processed_clips/` on disk; metadata/segments in database | No delete/retention endpoint for uploaded videos; old export files persist after re-analysis |
| Generated narration and stock-video projects | Edge TTS MP3s, narration text/voice metadata, project script/selected clip JSON/credits, assembled MP4s, temporary downloaded stock clips | `processed_clips/audio` + `generated_audio`; `processed_clips/assembled` + `video_projects`; temporary stock clips in OS temp dir | Audio delete (API-only) removes row and MP3; project delete (API-only) removes row and final MP4 while not rendering; temporary clips are removed after each render; deleting content/audio nulls project links (`SET NULL`); no retention or automatic cleanup for abandoned failed renders |
| Performance data | Views, likes, saves, shares, CTR, sample flag | `analytics_records` | No update/delete endpoint; no automatic sync |
| Operational traces and usage | Agent runs, messages, token/run usage, memory audit | `agent_runs`, `agent_messages`, `usage_records`, `memory_events` | No delete or pruning endpoint; grow with use |
| Persistent memory | Profile facts, decisions, lessons, summaries, manual entries | Hindsight bank plus local audit rows | Clear bank removes remote valid memories only; local relational fallback data remains; re-analysis/deletion of content does not remove memory |
| Configuration secrets | Database URL password, JWT secret, Gemini/Groq/Hindsight/Coverr API keys | Environment/`.env`, process memory | Not stored in database; excluded from logs by redaction where configured (except unredacted environment access by operators). Edge TTS needs outbound network but no project key |

**Backup and portability.** The repository defines named Docker volumes for PostgreSQL, uploads, and exported clips. It defines no scheduled backup, export, or restore procedure. A deployment must add database/volume backup and test restore separately. SQLite development data is a local file (`backend/creatoros_local.db`) and requires file-level backup if used for important data.

## 7.9 Data consistency and failure boundaries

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
| Edge TTS synthesis fails | No `generated_audio` row is created (generate) or the old row/MP3 stays unchanged (regenerate); failure usage is not recorded | New MP3 | Retry with valid text/voice/rate and check backend outbound connectivity |
| Coverr search returns 503/502/429/504 | No project or clip rows change; search cache unchanged | Search results | Add/fix `COVERR_API_KEY`, wait for limits, or retry; scene/keyword fallback still works |
| Background video render fails after `202` | Project row set to `failed` at 0% with error message; selections preserved; temporary clips cleaned | Final MP4 and `video_assembly` usage row | Fix the cause (clip URL/host, disk, FFmpeg) and start render again |
| Backend restarts during render | Task is lost; row may stay `queued`/`downloading_clips`/`rendering`; project edit/render/delete returns `409` | Final MP4; no automatic retry | Operator must correct the row manually; there is no recovery job |
| Audio deleted during active render (API) | Audio row deleted and MP3 file removed; video project audio FK becomes null; running render may fail if it has not read/finished the audio | Final MP4 | Do not delete narration during a render; re-generate/attach audio and retry |
| Project delete while rendering | Rejected with `409`; project and output unchanged | — | Wait for render to finish or fail before deleting |

This table is the practical rule for support: a browser error does not always mean nothing happened on the server. Check the run trace, Library, calendar, and video lists before repeating an action.

<!-- END-FLOW -->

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

# 9. Complete API Reference

This chapter documents all **71 API operations** exposed by the FastAPI application. The method, path, authentication flag, parameter list, request schema name, and response schema names come from the generated OpenAPI metadata in `facts.json`. The purpose, validation summary, behavior, error mapping, frontend usage, and implementation notes come from reading the route, schema, service, and orchestrator code. All endpoints are mounted under the `/api/v1` prefix.

## 9.1 Conventions used by every endpoint

- **Base URL:** `/api/v1` on the backend host (default `http://localhost:8000`; in development the Vite server proxies `/api` to port 8000, and in Compose nginx proxies `/api/` to the backend container).
- **Authentication:** Protected routes require `Authorization: Bearer <JWT>`. The token comes from register, login, or demo login. Tokens are HS256, expire after 1,440 minutes by default, and are rejected if their `jti` appears in `revoked_tokens`. Public routes are `GET /health`, `POST /auth/register`, `POST /auth/login`, `GET /demo/info`, and `POST /demo/login`.
- **Body format:** JSON (`application/json`) unless the request schema is `multipart/form-data` (only `POST /video/upload`). Dates/times are ISO 8601 strings.
- **Validation errors:** FastAPI returns `422` with `{"detail": [...]}`. Required-field, enum, range, and length constraints are enforced by Pydantic before route logic runs.
- **Authentication errors:** missing/invalid/expired/revoked token → `401`. The only `403` in current routes is `/demo/reset` for a non-demo caller (login also returns `403` for an inactive account).
- **Ownership:** Resource lookups include `user_id == current_user.id`. Other users' IDs normally produce `404`, not `403`.
- **Rate limiting:** 16 routes use the in-memory sliding-window limiter (60-second window). The bucket name and client host form the key. Auth, demo, and AI buckets default to 30 requests/minute; media buckets default to 60/minute for TTS and stock search, while video render uses the AI limit (30/minute). Reaching the limit returns `429`. Counters are per backend process and reset on restart.
- **Response schemas:** generated OpenAPI label `Successful Response` is used for several endpoints whose actual dictionary shape is described in each entry. Exact field lists for shared schemas are in Appendix D (Schema Reference).
- **Frontend coverage:** all pages and media components call only a subset of the 71 operations. Entries marked "not called by the frontend" are still live API endpoints. Known API-only operations include `/demo/info`, `/memory/status`, `/memory/gemini-status`, `/memory/groq-status`, `/content/learning/history`, `POST /content` (manual create), `/agents/runs/{id}`, `/health`, `GET /video/{id}`, `GET /audio/{id}`, `DELETE /audio/{id}`, and `DELETE /video-studio/projects/{id}`.

## 9.2 Endpoint index (71 operations)

| ID | Group | Method | Path | Auth | Rate-limited | Request schema/params | Response |
|---|---|---|---|---|---|---|---|
| API-01 | Authentication | `POST` | `/api/v1/auth/register` | Public | Yes (auth) | `UserRegisterRequest` | 201: TokenResponse; 422: HTTPValidationError |
| API-02 | Authentication | `POST` | `/api/v1/auth/login` | Public | Yes (auth) | `UserLoginRequest` | 200: TokenResponse; 422: HTTPValidationError |
| API-03 | Authentication | `GET` | `/api/v1/auth/me` | JWT | No | — | 200: UserResponse |
| API-04 | Authentication | `POST` | `/api/v1/auth/logout` | JWT | No | — | 200: LogoutResponse |
| API-05 | Onboarding | `GET` | `/api/v1/onboarding` | JWT | No | — | 200: OnboardingResponse |
| API-06 | Onboarding | `PUT` | `/api/v1/onboarding` | JWT | No | `OnboardingUpsertRequest` | 200: OnboardingResponse; 422: HTTPValidationError |
| API-07 | Dashboard | `GET` | `/api/v1/dashboard` | JWT | No | — | 200: DashboardOverviewResponse |
| API-08 | Demo | `GET` | `/api/v1/demo/info` | Public | No | — | 200: Successful Response |
| API-09 | Demo | `POST` | `/api/v1/demo/login` | Public | Yes (demo) | — | 200: TokenResponse |
| API-10 | Demo | `POST` | `/api/v1/demo/reset` | JWT | Yes (demo) | — | 200: TokenResponse |
| API-11 | Health | `GET` | `/api/v1/health` | Public | No | — | 200: Successful Response |
| API-12 | Memory | `GET` | `/api/v1/memory/status` | JWT | No | — | 200: Successful Response |
| API-13 | Memory | `GET` | `/api/v1/memory/gemini-status` | JWT | No | — | 200: Successful Response |
| API-14 | Memory | `GET` | `/api/v1/memory/groq-status` | JWT | No | — | 200: Successful Response |
| API-15 | Memory | `GET` | `/api/v1/memory/inspect` | JWT | No | limit | 200: Successful Response; 422: HTTPValidationError |
| API-16 | Memory | `POST` | `/api/v1/memory/retain` | JWT | No | `MemoryRetainRequest` | 200: Successful Response; 422: HTTPValidationError |
| API-17 | Memory | `POST` | `/api/v1/memory/recall` | JWT | No | `MemoryRecallRequest` | 200: Successful Response; 422: HTTPValidationError |
| API-18 | Memory | `POST` | `/api/v1/memory/reflect` | JWT | No | `MemoryReflectRequest` | 200: Successful Response; 422: HTTPValidationError |
| API-19 | Memory | `PATCH` | `/api/v1/memory/{memory_id}` | JWT | No | `MemoryCurateRequest` | 200: Successful Response; 422: HTTPValidationError |
| API-20 | Memory | `DELETE` | `/api/v1/memory/bank` | JWT | No | — | 200: Successful Response |
| API-21 | Memory | `POST` | `/api/v1/memory/before-after-demo` | JWT | Yes (ai_memory) | `BeforeAfterDemoRequest` | 200: BeforeAfterDemoResponse; 422: HTTPValidationError |
| API-22 | Content Studio and Library | `POST` | `/api/v1/content/ideas/generate` | JWT | Yes (ai_content) | `GenerateIdeasRequest` | 200: Successful Response; 422: HTTPValidationError |
| API-23 | Content Studio and Library | `GET` | `/api/v1/content/ideas` | JWT | No | — | 200: array[ContentIdeaResponse] |
| API-24 | Content Studio and Library | `PATCH` | `/api/v1/content/ideas/{idea_id}` | JWT | No | `UpdateIdeaRequest` | 200: ContentIdeaResponse; 422: HTTPValidationError |
| API-25 | Content Studio and Library | `POST` | `/api/v1/content/generate` | JWT | Yes (ai_content) | `GenerateContentRequest` | 200: Successful Response; 422: HTTPValidationError |
| API-26 | Content Studio and Library | `POST` | `/api/v1/content/{item_id}/regenerate-section` | JWT | Yes (ai_content) | `RegenerateSectionRequest` | 200: ContentItemResponse; 422: HTTPValidationError |
| API-27 | Content Studio and Library | `GET` | `/api/v1/content` | JWT | No | q, platform, status | 200: array[ContentItemResponse]; 422: HTTPValidationError |
| API-28 | Content Studio and Library | `GET` | `/api/v1/content/learning/history` | JWT | No | — | 200: array[ContentFeedbackResponse] |
| API-29 | Content Studio and Library | `GET` | `/api/v1/content/{item_id}` | JWT | No | item_id* | 200: ContentDetailResponse; 422: HTTPValidationError |
| API-30 | Content Studio and Library | `POST` | `/api/v1/content` | JWT | No | `CreateContentRequest` | 201: ContentItemResponse; 422: HTTPValidationError |
| API-31 | Content Studio and Library | `PATCH` | `/api/v1/content/{item_id}` | JWT | No | `UpdateContentRequest` | 200: ContentItemResponse; 422: HTTPValidationError |
| API-32 | Content Studio and Library | `DELETE` | `/api/v1/content/{item_id}` | JWT | No | item_id* | 200: Successful Response; 422: HTTPValidationError |
| API-33 | Content Studio and Library | `POST` | `/api/v1/content/{item_id}/feedback` | JWT | No | `ContentFeedbackRequest` | 200: ContentFeedbackResponse; 422: HTTPValidationError |
| API-34 | Agents | `GET` | `/api/v1/agents/catalog` | JWT | No | — | 200: Successful Response |
| API-35 | Agents | `POST` | `/api/v1/agents/orchestrate` | JWT | Yes (ai_agents) | `OrchestratorRunRequest` | 200: AgentRunResponse; 422: HTTPValidationError |
| API-36 | Agents | `GET` | `/api/v1/agents/runs` | JWT | No | limit | 200: array[AgentRunResponse]; 422: HTTPValidationError |
| API-37 | Agents | `GET` | `/api/v1/agents/runs/{run_id}` | JWT | No | run_id* | 200: AgentRunResponse; 422: HTTPValidationError |
| API-38 | Analytics and Learning | `GET` | `/api/v1/analytics/overview` | JWT | No | — | 200: Successful Response |
| API-39 | Analytics and Learning | `POST` | `/api/v1/analytics/records` | JWT | No | `CreateAnalyticsRecordRequest` | 201: AnalyticsRecordResponse; 422: HTTPValidationError |
| API-40 | Analytics and Learning | `POST` | `/api/v1/analytics/learn` | JWT | Yes (ai_analytics) | `LearningTriggerRequest` | 200: Successful Response; 422: HTTPValidationError |
| API-41 | Smart Calendar | `GET` | `/api/v1/calendar` | JWT | No | start, end | 200: Successful Response; 422: HTTPValidationError |
| API-42 | Smart Calendar | `POST` | `/api/v1/calendar` | JWT | No | `CreateScheduleRequest` | 201: ScheduleResponse; 422: HTTPValidationError |
| API-43 | Smart Calendar | `PATCH` | `/api/v1/calendar/{schedule_id}` | JWT | No | `UpdateScheduleRequest` | 200: ScheduleResponse; 422: HTTPValidationError |
| API-44 | Smart Calendar | `DELETE` | `/api/v1/calendar/{schedule_id}` | JWT | No | schedule_id* | 200: Successful Response; 422: HTTPValidationError |
| API-45 | Video Intelligence | `GET` | `/api/v1/video/capabilities` | JWT | No | — | 200: Successful Response |
| API-46 | Video Intelligence | `POST` | `/api/v1/video/upload` | JWT | No | `Body_upload_video_api_v1_video_upload_post` | 201: UploadedVideoResponse; 422: HTTPValidationError |
| API-47 | Video Intelligence | `POST` | `/api/v1/video/transcript-import` | JWT | No | `TranscriptImportRequest` | 201: UploadedVideoResponse; 422: HTTPValidationError |
| API-48 | Video Intelligence | `GET` | `/api/v1/video` | JWT | No | — | 200: array[UploadedVideoResponse] |
| API-49 | Video Intelligence | `GET` | `/api/v1/video/{video_id}` | JWT | No | video_id* | 200: UploadedVideoResponse; 422: HTTPValidationError |
| API-50 | Video Intelligence | `POST` | `/api/v1/video/{video_id}/analyze` | JWT | Yes (ai_video) | `AnalyzeVideoRequest` | 200: UploadedVideoResponse; 422: HTTPValidationError |
| API-51 | Video Intelligence | `PATCH` | `/api/v1/video/clips/{clip_id}` | JWT | No | `UpdateClipRequest` | 200: VideoClipResponse; 422: HTTPValidationError |
| API-52 | Video Intelligence | `POST` | `/api/v1/video/clips/{clip_id}/export` | JWT | No | clip_id* | 200: VideoClipResponse; 422: HTTPValidationError |
| API-53 | Video Intelligence | `GET` | `/api/v1/video/clips/{clip_id}/download` | JWT | No | clip_id* | 200: Successful Response; 422: HTTPValidationError |
| API-54 | Audio Narration (Edge TTS) | `GET` | `/api/v1/audio/voices` | JWT | No | locale, q | 200: array[TTSVoiceInfo]; 422: HTTPValidationError |
| API-55 | Audio Narration (Edge TTS) | `POST` | `/api/v1/audio/generate` | JWT | Yes (media_tts) | `GenerateAudioRequest` | 201: GeneratedAudioResponse; 422: HTTPValidationError |
| API-56 | Audio Narration (Edge TTS) | `POST` | `/api/v1/audio/{audio_id}/regenerate` | JWT | Yes (media_tts) | `RegenerateAudioRequest` | 200: GeneratedAudioResponse; 422: HTTPValidationError |
| API-57 | Audio Narration (Edge TTS) | `GET` | `/api/v1/audio` | JWT | No | content_item_id | 200: array[GeneratedAudioResponse]; 422: HTTPValidationError |
| API-58 | Audio Narration (Edge TTS) | `GET` | `/api/v1/audio/{audio_id}` | JWT | No | audio_id* | 200: GeneratedAudioResponse; 422: HTTPValidationError |
| API-59 | Audio Narration (Edge TTS) | `GET` | `/api/v1/audio/{audio_id}/file` | JWT | No | audio_id*, download | 200: Successful Response; 422: HTTPValidationError |
| API-60 | Audio Narration (Edge TTS) | `DELETE` | `/api/v1/audio/{audio_id}` | JWT | No | audio_id* | 200: Successful Response; 422: HTTPValidationError |
| API-61 | Stock Video Search (Coverr) | `GET` | `/api/v1/stock-videos/capabilities` | JWT | No | — | 200: Successful Response |
| API-62 | Stock Video Search (Coverr) | `GET` | `/api/v1/stock-videos/search` | JWT | Yes (media_stock) | query*, orientation, sort, page, per_page, min_duration, max_duration, provider | 200: StockVideoSearchResponse; 422: HTTPValidationError |
| API-63 | Stock Video Search (Coverr) | `POST` | `/api/v1/stock-videos/extract-scenes` | JWT | Yes (media_stock) | `ExtractScenesRequest` | 200: ExtractScenesResponse; 422: HTTPValidationError |
| API-64 | AI Video Production | `GET` | `/api/v1/video-studio/capabilities` | JWT | No | — | 200: Successful Response |
| API-65 | AI Video Production | `GET` | `/api/v1/video-studio/projects` | JWT | No | — | 200: array[VideoProjectResponse] |
| API-66 | AI Video Production | `POST` | `/api/v1/video-studio/projects` | JWT | No | `CreateVideoProjectRequest` | 201: VideoProjectResponse; 422: HTTPValidationError |
| API-67 | AI Video Production | `GET` | `/api/v1/video-studio/projects/{project_id}` | JWT | No | project_id* | 200: VideoProjectResponse; 422: HTTPValidationError |
| API-68 | AI Video Production | `PATCH` | `/api/v1/video-studio/projects/{project_id}` | JWT | No | `UpdateVideoProjectRequest` | 200: VideoProjectResponse; 422: HTTPValidationError |
| API-69 | AI Video Production | `POST` | `/api/v1/video-studio/projects/{project_id}/render` | JWT | Yes (media_render) | project_id* | 202: VideoProjectResponse; 422: HTTPValidationError |
| API-70 | AI Video Production | `GET` | `/api/v1/video-studio/projects/{project_id}/file` | JWT | No | project_id*, download | 200: Successful Response; 422: HTTPValidationError |
| API-71 | AI Video Production | `DELETE` | `/api/v1/video-studio/projects/{project_id}` | JWT | No | project_id* | 200: Successful Response; 422: HTTPValidationError |

`*` in the request column marks a required path or query parameter. Path parameters are always required.

## 9.3 Authentication

### 9.3.1 API-01 — POST `/api/v1/auth/register`

**Auth:** Public. **Rate limit:** Rate-limited (bucket `auth`, 30/min default).

**Request schema:** `UserRegisterRequest` (`application/json`).

**Purpose.** Create a creator account, assign the Free plan, and return a JWT.

**Request.** JSON body `UserRegisterRequest`: normalized email, full name, password (8–128 characters).

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `email` | `string` | Yes | min len 5; max len 255 |
| `full_name` | `string` | Yes | min len 2; max len 150 |
| `password` | `string` | Yes | min len 8; max len 128 |

**Behavior and side effects.** Checks duplicate email, ensures default plans, hashes password with bcrypt (12 rounds), inserts the user with `onboarding_completed=false`, signs a JWT with `sub`, `email`, `jti`, `iat`, `exp`.

**Response.** OpenAPI responses: `201` TokenResponse; `422` HTTPValidationError. `201 TokenResponse`: `access_token`, `token_type="bearer"`, `user` (id, email, full_name, is_active, is_demo, onboarding_completed, plan_slug, created_at).

**Errors.** `409` duplicate email; `422` validation (email must contain `@` and a dot in the domain, full name 2–150, password 8–128); `429` rate limit (30/min bucket `auth`); `500` database error.

**Frontend mapping.** `AuthPage` Register form → `AuthContext.register()`; on success saves token and navigates to `/onboarding`.

**Notes.** Public route. Email is trimmed and lowercased by the schema validator. The response never includes the password hash.

### 9.3.2 API-02 — POST `/api/v1/auth/login`

**Auth:** Public. **Rate limit:** Rate-limited (bucket `auth`, 30/min default).

**Request schema:** `UserLoginRequest` (`application/json`).

**Purpose.** Authenticate an existing creator and issue a new JWT.

**Request.** JSON body `UserLoginRequest`: email (normalized), password.

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `email` | `string` | Yes | min len 3; max len 255 |
| `password` | `string` | Yes | min len 1; max len 128 |

**Behavior and side effects.** Looks up email, verifies bcrypt hash, rejects inactive accounts, then creates a fresh JWT with new `jti`.

**Response.** OpenAPI responses: `200` TokenResponse; `422` HTTPValidationError. `200 TokenResponse` (same shape as register).

**Errors.** `401` invalid email or password (same message for both); `403` inactive account; `422` validation; `429` rate limit (bucket `auth`).

**Frontend mapping.** `AuthPage` Sign In form → `AuthContext.login()`; navigates to `/onboarding` when `onboarding_completed` is false, else `/dashboard`.

**Notes.** Public route. No refresh token; expiry uses `ACCESS_TOKEN_EXPIRE_MINUTES` (default 1,440).

### 9.3.3 API-03 — GET `/api/v1/auth/me`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Return the authenticated user so the browser can restore a saved session.

**Request.** No body or parameters; Bearer token required.

**Behavior and side effects.** `get_current_user` validates token signature/expiry, rejects revoked `jti` and inactive/missing users, then returns the user response.

**Response.** OpenAPI responses: `200` UserResponse. `200 UserResponse`: id, email, full_name, is_active, is_demo, onboarding_completed, plan_slug, created_at.

**Errors.** `401` missing, invalid, expired, revoked token, or inactive user.

**Frontend mapping.** `AuthContext.refreshUser()` on app load; on any error the token is removed and the user is cleared.

**Notes.** Called both on reload and after onboarding completes. No rate limit.

### 9.3.4 API-04 — POST `/api/v1/auth/logout`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Revoke the presented JWT for its remaining lifetime and report success.

**Request.** No body; Bearer token required.

**Behavior and side effects.** Decodes the token, inserts `(jti, expires_at)` into `revoked_tokens` if not already present, and prunes expired revocation rows. A database exception is rolled back and swallowed.

**Response.** OpenAPI responses: `200` LogoutResponse. `200 LogoutResponse`: `{message: "Logged out successfully."}`.

**Errors.** `401` missing/invalid/expired/revoked token from the auth dependency. Revocation write failures still return `200` because of the catch block.

**Frontend mapping.** `AuthContext.logout()` from the sidebar Sign Out button; the browser clears localStorage in `finally` regardless of network result.

**Notes.** Not rate-limited. Tokens without a `jti` claim are not revoked by this route. Expired rows are only pruned when a logout revocation write occurs.

## 9.4 Onboarding

### 9.4.1 API-05 — GET `/api/v1/onboarding`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Load the saved creator profile, preferences, and social handles to prefill the onboarding/profile form.

**Request.** No body or parameters.

**Behavior and side effects.** Looks up the user's profile and preferences; returns `OnboardingResponse` if both exist.

**Response.** OpenAPI responses: `200` OnboardingResponse. `200 OnboardingResponse`: onboarding_completed, all profile/preference fields, `social_accounts[]`, `memory_sync_status`, timestamps.

**Errors.** `404` when onboarding has not been completed (no profile/preferences); `401` unauthenticated.

**Frontend mapping.** `OnboardingPage` on mount; it ignores the expected `404` and shows defaults. Used for both onboarding and Creator Profile editing.

**Notes.** Returns every `social_accounts` row for the user, including any stale rows for platforms removed from `main_platforms`.

### 9.4.2 API-06 — PUT `/api/v1/onboarding`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `OnboardingUpsertRequest` (`application/json`).

**Purpose.** Create or update the creator profile, voice preferences, social handles, onboarding flag, and initial memory fact.

**Request.** JSON body `OnboardingUpsertRequest`: 18 fields; requires `creator_name`, `niche`, `target_audience`, and at least one `main_platforms` entry.

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `creator_name` | `string` | Yes | min len 1; max len 150 |
| `niche` | `string` | Yes | min len 2; max len 150 |
| `sub_niches` | `array<string>` | No | — |
| `target_audience` | `string` | Yes | min len 2; max len 1000 |
| `audience_age_range` | `string` | No | max len 64; default `18-30` |
| `preferred_language` | `string` | No | max len 80; default `English` |
| `secondary_languages` | `array<string>` | No | — |
| `content_tone` | `string` | No | max len 120; default `Practical & engaging` |
| `preferred_formats` | `array<string>` | No | — |
| `main_platforms` | `array<string>` | Yes | min items 1 |
| `posting_frequency` | `string` | No | max len 80; default `3x per week` |
| `growth_goals` | `array<string>` | No | — |
| `experience_level` | `string` | No | max len 64; default `intermediate` |
| `topics_to_avoid` | `array<string>` | No | — |
| `inspiration_accounts` | `array<string>` | No | — |
| `preferred_video_length` | `string` | No | max len 80; default `45-90 seconds` |
| `bio_summary` | `string` | No | max len 2000; default empty |
| `social_handles` | `array<SocialAccountInput>` | No | — |

**Behavior and side effects.** Builds a profile fact and calls Hindsight retain first (best effort), then upserts profile and preferences, marks the user onboarded, and syncs social accounts by platform (first platform primary, new rows `planned_only`).

**Response.** OpenAPI responses: `200` OnboardingResponse; `422` HTTPValidationError. `200 OnboardingResponse` with `memory_sync_status` such as `Synced to Hindsight bank ...` or `Saved in DB (Hindsight ...)`.

**Errors.** `422` validation; `401`; `500` database error. Hindsight failure does not fail the request.

**Frontend mapping.** `OnboardingPage` final step **Save & Activate Creator Memory**; profile editing uses the same form.

**Notes.** Existing social accounts for platforms omitted from `main_platforms` are not deleted. `memory_sync_status` is a response note, not a stored column.

## 9.5 Dashboard

### 9.5.1 API-07 — GET `/api/v1/dashboard`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Return the aggregated landing-page summary for the signed-in creator.

**Request.** No body or parameters.

**Behavior and side effects.** Checks Hindsight health, reads profile/preferences, latest ideas, upcoming schedules, recent runs/content, memory event counts, usage sums, video count, and integration flags.

**Response.** OpenAPI responses: `200` DashboardOverviewResponse. `200 DashboardOverviewResponse`: user_full_name, is_demo, profile_summary, recommended_ideas, upcoming_schedule, recent_agent_activity, recent_content, memory_status, usage_summary, integrations.

**Errors.** `401`; `500` database or unexpected error.

**Frontend mapping.** `DashboardPage` on load; cards and lists render from this single request.

**Notes.** Usage labels say monthly but count all-time `AgentRun` rows and all-time token units. Limits come from the plan but are not enforced. If no future schedule exists, the response returns the latest five schedules instead.

## 9.6 Demo

### 9.6.1 API-08 — GET `/api/v1/demo/info`

**Auth:** Public. **Rate limit:** Not rate-limited.

**Purpose.** Expose public demo metadata (demo email and description) without a password.

**Request.** None.

**Behavior and side effects.** Returns constants from the demo service.

**Response.** OpenAPI responses: `200` Successful Response. `200 {demo_email, description}`.

**Errors.** None expected (public, no external calls).

**Frontend mapping.** Not called by any frontend page in current code; the login button calls `/demo/login` directly.

**Notes.** Public route. The demo password is documented separately in the README and demo account source.

### 9.6.2 API-09 — POST `/api/v1/demo/login`

**Auth:** Public. **Rate limit:** Rate-limited (bucket `demo`, 30/min default).

**Purpose.** Sign in to the seeded demo creator workspace, creating it on first use.

**Request.** No body.

**Behavior and side effects.** `seed_or_reset_demo_user(reset_existing=False)` returns the existing demo user as-is or creates the full demo dataset (profile, preferences, handles, ideas, content, versions, feedback, schedules, 4 sample analytics, transcript video + clip, agent run/message) and attempts Hindsight retention; returns a JWT.

**Response.** OpenAPI responses: `200` TokenResponse. `200 TokenResponse` with `is_demo=true` user.

**Errors.** `429` rate limit (bucket `demo`); database errors `500`. Hindsight failure does not block login.

**Frontend mapping.** `AuthPage` **Launch Live Hackathon Demo Account**; stores session and navigates to `/dashboard`.

**Notes.** Public route. Repeated calls reuse existing demo data until `/demo/reset`. Demo password is intentionally public.

### 9.6.3 API-10 — POST `/api/v1/demo/reset`

**Auth:** JWT required. **Rate limit:** Rate-limited (bucket `demo`, 30/min default).

**Purpose.** Reset the demo workspace to its initial seeded state and issue a new token.

**Request.** No body; Bearer token of the demo user required.

**Behavior and side effects.** Verifies `is_demo`, attempts to clear the existing user's Hindsight bank, deletes the demo user (cascades), recreates the seeded account and rows, retains the demo fact, and signs a fresh JWT.

**Response.** OpenAPI responses: `200` TokenResponse. `200 TokenResponse` for the recreated demo user.

**Errors.** `401` unauthenticated; `403` caller is not the demo user; `429` rate limit (bucket `demo`); `500` database error.

**Frontend mapping.** Dashboard **Reset Demo** button shown only when `data.is_demo`; `setSessionFromToken` replaces the saved session.

**Notes.** The recreated user gets a new ID and a new Hindsight bank ID. If remote clear fails, local reset still proceeds; the old remote bank may remain.

## 9.7 Health

### 9.7.1 API-11 — GET `/api/v1/health`

**Auth:** Public. **Rate limit:** Not rate-limited.

**Purpose.** Public liveness/readiness summary of the database and integrations.

**Request.** None.

**Behavior and side effects.** Runs `SELECT 1`; calls Hindsight health (3-second timeout); checks Gemini/Groq key presence; checks FFmpeg availability via `shutil.which`.

**Response.** OpenAPI responses: `200` Successful Response. `200`: status (`ok` or `degraded`), app_name, database_connected, database_dialect, Gemini flags/model, Groq flags/model, Hindsight configured/connected/url/message, ffmpeg_available.

**Errors.** Returns `200` with `degraded` when the database check fails; external failures are reported as false flags/messages rather than HTTP errors.

**Frontend mapping.** Not called by the frontend; developers may call it directly or from monitoring. `/docs` is also public.

**Notes.** Public route. Exposes configuration metadata (model names, URLs) and can take up to about 3 seconds when Hindsight is offline. No authentication or rate limit.

## 9.8 Memory

### 9.8.1 API-12 — GET `/api/v1/memory/status`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Report the user's bank ID and Hindsight configuration/connection status.

**Request.** None.

**Behavior and side effects.** Calls Hindsight health and derives the user's bank ID from the configured prefix and user ID.

**Response.** OpenAPI responses: `200` Successful Response. `200 {bank_id, configured, connected, api_url, message}`.

**Errors.** `401` unauthenticated; Hindsight failures are returned as `connected=false` with a message.

**Frontend mapping.** Not called directly; the Memory page uses `/memory/inspect`, which includes similar connection fields.

**Notes.** No rate limit.

### 9.8.2 API-13 — GET `/api/v1/memory/gemini-status`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Report whether Gemini is configured and whether the configured model appears in the available model list.

**Request.** None.

**Behavior and side effects.** Calls `gemini_service.validate_configured_model()`, which uses a cached `models.list()` result in the client instance (five-minute TTL).

**Response.** OpenAPI responses: `200` Successful Response. `200 {configured, configured_model, model_available, available_models (up to 25), message}`.

**Errors.** `401` unauthenticated; API/key errors are returned inside the payload with `model_available=false` and a message.

**Frontend mapping.** Not called by the frontend in current code.

**Notes.** No rate limit; the SDK call happens only when a key is configured and cache is stale.

### 9.8.3 API-14 — GET `/api/v1/memory/groq-status`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Report whether Groq is configured and whether the configured Groq model is listed.

**Request.** None.

**Behavior and side effects.** Calls `groq_service.validate_configured_model()`, checking models through the Groq SDK.

**Response.** OpenAPI responses: `200` Successful Response. `200 {configured, configured_model, model_available, available_models, message}` (same shape as Gemini status).

**Errors.** `401` unauthenticated; upstream failures are carried in the payload.

**Frontend mapping.** Not called by the frontend; video capability reads only configure flags.

**Notes.** The configured text model (`GROQ_MODEL`) is checked here; actual transcription uses `GROQ_WHISPER_MODEL`.

### 9.8.4 API-15 — GET `/api/v1/memory/inspect`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Show valid Hindsight memories and the local memory audit trail for the Memory page.

**Request.** Optional query `limit` (integer, default 50, allowed 1–200).

| Parameter | In | Required | Type |
|---|---|---|---|
| `limit` | query | No | `integer` |

**Behavior and side effects.** If Hindsight is configured, ensures the bank and lists valid memories (`state="valid"`), classifying observation items as `ai_inference` and others as `stored_fact`. Always loads the latest `MemoryEvent` rows for the user.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200 {bank_id, hindsight_configured, hindsight_connected, error_message, hindsight_memories[], audit_events[]}`.

**Errors.** `401`; `422` invalid limit; Hindsight errors are reported inside a `200` response with `hindsight_connected=false`.

**Frontend mapping.** `MemoryPage` header, connection banner, **Live Hindsight Bank Records**, and **Memory Operations Audit Trail**; Refresh Status reloads it.

**Notes.** Only `state="valid"` memories are listed, so invalidated items disappear from the live list. Audit events are local rows, not a full remote mirror.

### 9.8.5 API-16 — POST `/api/v1/memory/retain`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `MemoryRetainRequest` (`application/json`).

**Purpose.** Manually store a creator fact or preference in persistent memory.

**Request.** JSON body `MemoryRetainRequest`: `content` (3–2,000 characters), `context` (default `creator_preference`), optional `tags[]`, `memory_kind` (default `stored_fact`).

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `content` | `string` | Yes | min len 3; max len 2000 |
| `context` | `string` | No | max len 120; default `creator_preference` |
| `tags` | `array<string>` | No | — |
| `memory_kind` | `string` | No | max len 40; default `stored_fact` |

**Behavior and side effects.** Sanitizes text, derives the bank ID, tries to create the bank and retain the memory with tags, and always writes a `MemoryEvent` audit row with the sync result.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200 {bank_id, hindsight_synced, status, items_count, operation_id, error_message, event_id}`.

**Errors.** `401`; `422` validation. When Hindsight is unavailable, returns `200` with `hindsight_synced=false`, `status="unavailable"` (or failure status), and an error message.

**Frontend mapping.** `MemoryPage` **Retain New Preference** card → **Retain to Hindsight**; toast reports synced or unavailable.

**Notes.** Not rate-limited. Local database tables are not changed by this call; only Hindsight and the audit table.

### 9.8.6 API-17 — POST `/api/v1/memory/recall`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `MemoryRecallRequest` (`application/json`).

**Purpose.** Query persistent memory for facts relevant to a prompt, with local database fallback.

**Request.** JSON body `MemoryRecallRequest`: `query` (2–500 characters), `budget` (default `mid`), optional `tags[]`.

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `query` | `string` | Yes | min len 2; max len 500 |
| `budget` | `string` | No | default `mid` |
| `tags` | `array<string> | null` | No | — |

**Behavior and side effects.** Calls Hindsight recall when configured; also builds relational fallback facts from profile, avoided topics, and the latest four feedback rows. Logs a `recall` audit event.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200 {bank_id, hindsight_connected, memory_used_summary, error_message, hindsight_memories[], relational_fallback_facts[]}`.

**Errors.** `401`; `422` validation. Hindsight failures return fallback facts with `hindsight_connected=false`.

**Frontend mapping.** `MemoryPage` **Recall Memories** card → **Query Recall**; results are tagged `[Hindsight]` or `[Local DB Fallback]`.

**Notes.** The fallback list is independent of remote memory and may still return data after **Clear Bank**.

### 9.8.7 API-18 — POST `/api/v1/memory/reflect`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `MemoryReflectRequest` (`application/json`).

**Purpose.** Ask Hindsight to synthesize patterns from stored memories into a reflective answer.

**Request.** JSON body `MemoryReflectRequest`: `query` (3–500 characters), `budget` (default `mid`), optional `context`.

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `query` | `string` | Yes | min len 3; max len 500 |
| `budget` | `string` | No | default `mid` |
| `context` | `string | null` | No | — |

**Behavior and side effects.** If Hindsight is configured, calls reflect with `include_facts=True`, returns synthesis text and the facts used, and logs a `reflect` audit event. If unconfigured, returns an unavailable result without an audit event.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200 {bank_id, hindsight_synced, synthesis_text, based_on_facts[], error_message}`.

**Errors.** `401`; `422` validation. Hindsight unavailability is reported in the payload, not as an HTTP failure.

**Frontend mapping.** `MemoryPage` synthesis question and **Run Hindsight Reflect** button.

**Notes.** CreatorOS itself does not call Gemini for this endpoint; synthesis is performed by Hindsight.

### 9.8.8 API-19 — PATCH `/api/v1/memory/{memory_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `MemoryCurateRequest` (`application/json`).

**Purpose.** Curate one Hindsight memory: invalidate/restore it or update its text.

**Request.** Path `memory_id` (string); JSON body `MemoryCurateRequest`: optional `new_text`, `invalidate` (default false), `reason` (max 255, default `Creator correction`).

| Parameter | In | Required | Type |
|---|---|---|---|
| `memory_id` | path | Yes | `string` |

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `new_text` | `string | null` | No | — |
| `invalidate` | `boolean` | No | default `false` |
| `reason` | `string` | No | max len 255; default `Creator correction` |

**Behavior and side effects.** Delegates to Hindsight update_memory with state (`invalidated` when true, otherwise `valid`) and optional sanitized text. Returns the service result object.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200` service result with success/message plus memory details; exact keys vary by success/failure branch.

**Errors.** `401`; `422`; Hindsight failure returns a `200` body with `success=false` and a message.

**Frontend mapping.** `MemoryPage` **Invalidate** button on live records sends `invalidate=true`; no UI for editing text.

**Notes.** Not rate-limited. Curate does not write a `MemoryEvent` row through this route; the local audit trail is unchanged.

### 9.8.9 API-20 — DELETE `/api/v1/memory/bank`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Clear valid memories in the user's Hindsight bank.

**Request.** No body.

**Behavior and side effects.** When Hindsight is configured, calls `clear_bank_memories(bank_id)` and logs a `delete` audit event; when unconfigured, reports not cleared.

**Response.** OpenAPI responses: `200` Successful Response. `200 {bank_id, hindsight_cleared, message}` (from `clear_user_memories`).

**Errors.** `401`; Hindsight failure is reported in the response fields.

**Frontend mapping.** `MemoryPage` **Clear Bank** button in the banner; there is no confirmation dialog.

**Notes.** Not rate-limited. Remote clear does not delete local profile, preferences, or feedback; local fallback recall can still return them.

### 9.8.10 API-21 — POST `/api/v1/memory/before-after-demo`

**Auth:** JWT required. **Rate limit:** Rate-limited (bucket `ai_memory`, 30/min default).

**Request schema:** `BeforeAfterDemoRequest` (`application/json`).

**Purpose.** Run the two-session memory proof: generic Session 1, store feedback, recall, adapted Session 2.

**Request.** JSON body `BeforeAfterDemoRequest`: `topic_prompt` (default Reel idea request, 5–400 characters), `feedback_text` (default Telugu-English directive, 5–1,000 characters), `allow_preview_fallback` (default false).

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `topic_prompt` | `string` | No | min len 5; max len 400; default `Create an Instagram Reel idea about using AI tools effectively` |
| `feedback_text` | `string` | No | min len 5; max len 600; default `I prefer Telugu-English explanations. Avoid overly technical introductions. Give practical examples for college students.` |
| `allow_preview_fallback` | `boolean` | No | default `false` |

**Behavior and side effects.** If Gemini is missing and fallback false → `503`. Session 1 calls Gemini without memory (or offline baseline). Stores a rating-2 rejected `ContentFeedback` (no content item) and sets `preferred_language="Telugu-English"` when feedback contains `telugu`. Retains feedback in Hindsight, recalls memories, forces feedback into the prompt list if missing, then runs Session 2 with memory (or offline example).

**Response.** OpenAPI responses: `200` BeforeAfterDemoResponse; `422` HTTPValidationError. `200 BeforeAfterDemoResponse`: session_1_baseline, feedback_stored, hindsight_retain_synced, hindsight_recall_synced, recalled_memories[], memory_used_summary, session_2_adapted, what_changed_and_why, hindsight_status_note.

**Errors.** `503` missing Gemini key (fallback off); mapped Gemini `401/404/429/502/504`; `429` own AI rate limit; `422` validation; `401`.

**Frontend mapping.** `MemoryPage` first panel **Run Live Before & After Proof**; fallback checkbox defaults to checked on this page.

**Notes.** Rate-limited (`ai_memory`). This demonstration writes real feedback and can overwrite the saved preferred language. Gemini failure with fallback on switches to preview examples, including Session 2.

## 9.9 Content Studio and Library

### 9.9.1 API-22 — POST `/api/v1/content/ideas/generate`

**Auth:** JWT required. **Rate limit:** Rate-limited (bucket `ai_content`, 30/min default).

**Request schema:** `GenerateIdeasRequest` (`application/json`).

**Purpose.** Run memory-aware idea discovery and save the resulting topic opportunities.

**Request.** JSON body `GenerateIdeasRequest`: `topic_focus` (default `Weekly high-retention creator ideas`, 3–400 chars), optional `platforms[]`, `allow_preview_fallback` (default false).

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `topic_focus` | `string` | No | min len 3; max len 400; default `Weekly high-retention creator ideas` |
| `platforms` | `array<string>` | No | — |
| `allow_preview_fallback` | `boolean` | No | default `false` |

**Behavior and side effects.** Rate-limited (`ai_content`). Runs orchestrator workflow `idea_discovery` (CreatorIntelligence → ResearchTrend → ContentStrategy) with recall and reflect. Maps each `topic_opportunities` item to a `ContentIdea` with status `suggested`; no opportunities yields an empty list.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200 {ideas: ContentIdeaResponse[], agent_run: AgentRunResponse}`.

**Errors.** `503` missing Gemini key (fallback off); mapped Gemini `401/404/429/502/504`; `429` own limiter; `422` validation; `401`.

**Frontend mapping.** `StudioPage` **Discover Memory-Aware Ideas**; prepends returned ideas to the list and shows the run graph.

**Notes.** Failed runs remain in history. With preview fallback on, returned ideas are structural previews even though `source_label` is still the generic generated label; inspect the run trace.

### 9.9.2 API-23 — GET `/api/v1/content/ideas`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** List the creator's ideas for the Studio idea pipeline and Dashboard recommendations.

**Request.** No parameters.

**Behavior and side effects.** Returns the latest 40 ideas for the user ordered by creation time descending.

**Response.** OpenAPI responses: `200` array[ContentIdeaResponse]. `200 ContentIdeaResponse[]`: id, title, angle, platform, suggested_format, relevance_explanation, source_label, memory_used_summary, status, is_demo, created_at.

**Errors.** `401`.

**Frontend mapping.** `StudioPage` load and `DashboardPage` recommended ideas (dashboard uses `/dashboard` summary, not this endpoint directly).

**Notes.** No pagination beyond the fixed limit of 40.

### 9.9.3 API-24 — PATCH `/api/v1/content/ideas/{idea_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `UpdateIdeaRequest` (`application/json`).

**Purpose.** Update an idea's decision status and record accepted/rejected decisions in memory.

**Request.** Path `idea_id` (integer); JSON body `UpdateIdeaRequest`: `status` in `suggested|accepted|rejected|converted`, optional `rejection_reason`.

| Parameter | In | Required | Type |
|---|---|---|---|
| `idea_id` | path | Yes | `integer` |

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `status` | `string` | Yes | enum: `suggested`, `accepted`, `rejected`, `converted` |
| `rejection_reason` | `string | null` | No | — |

**Behavior and side effects.** Checks ownership, updates status. For `accepted` or `rejected`, calls Hindsight retain with the decision; rejected uses `memory_kind="feedback_lesson"`, accepted uses `stored_fact`. Hindsight failure is non-blocking.

**Response.** OpenAPI responses: `200` ContentIdeaResponse; `422` HTTPValidationError. `200 ContentIdeaResponse` with updated status.

**Errors.** `404` idea not found/not owned; `422` invalid status; `401`.

**Frontend mapping.** `StudioPage` **Accept & Use** (status accepted, then loads title into the topic field) and **Reject** (status rejected with fixed reason); `converted` is not sent by the UI.

**Notes.** Studio does not pass `idea_id` to `/content/generate`, so accepted ideas stay `accepted` rather than becoming `converted`.

### 9.9.4 API-25 — POST `/api/v1/content/generate`

**Auth:** JWT required. **Rate limit:** Rate-limited (bucket `ai_content`, 30/min default).

**Request schema:** `GenerateContentRequest` (`application/json`).

**Purpose.** Generate a memory-aware script and optional cross-platform adaptations, save them as draft content with versions.

**Request.** JSON body `GenerateContentRequest`: `topic` (required, 3–500 chars), `platforms[]` (default Instagram, YouTube, LinkedIn, X), `content_format` (default `Reel Script`), optional `language`, `tone`, `include_platform_adaptation` (default true), `idea_id`, `allow_preview_fallback`.

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `topic` | `string` | Yes | min len 3; max len 500 |
| `platforms` | `array<string>` | No | — |
| `content_format` | `string` | No | max len 80; default `Reel Script` |
| `language` | `string | null` | No | — |
| `tone` | `string | null` | No | — |
| `include_platform_adaptation` | `boolean` | No | default `true` |
| `idea_id` | `integer | null` | No | — |
| `allow_preview_fallback` | `boolean` | No | default `false` |

**Behavior and side effects.** Rate-limited (`ai_content`). Chooses `cross_platform_campaign` if adaptation is true and more than one platform is selected, else `script_generation`. Runs the orchestrator. On success, saves the ScriptWriter item for the first platform and one item per PlatformAdaptation package, each with version 1. Sets `generation_source` to `offline_structural_preview` if any message used preview, else `gemini_llm`. Marks an owned `idea_id` as `converted`. Commits all items at the end.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200 {items: ContentItemResponse[], brand_voice: object, agent_run: AgentRunResponse}`. `duplicate_warning` and `reuse_suggestion` are null in this response.

**Errors.** `503` missing Gemini key (fallback off); mapped Gemini `401/404/429/502/504`; `429` own limiter; `422` validation; `401`. A run with status `needs_review` still returns `200` with saved items.

**Frontend mapping.** `StudioPage` **Generate Tailored Content Package**; frontend sets `include_platform_adaptation = selectedPlatforms.length > 1` and never sends `idea_id`.

**Notes.** Multi-platform runs can produce a core script for the first platform plus a package for that same platform. Failed runs stop before any content items are saved.

### 9.9.5 API-26 — POST `/api/v1/content/{item_id}/regenerate-section`

**Auth:** JWT required. **Rate limit:** Rate-limited (bucket `ai_content`, 30/min default).

**Request schema:** `RegenerateSectionRequest` (`application/json`).

**Purpose.** Regenerate one section (hook, body, CTA, hashtags) of an existing item and append a version.

**Request.** Path `item_id`; JSON body `RegenerateSectionRequest`: `section` in `hook|body|cta|hashtags`, `instruction` (max 400, default `Make it sharper and better aligned with my audience`), `allow_preview_fallback` (default false).

| Parameter | In | Required | Type |
|---|---|---|---|
| `item_id` | path | Yes | `integer` |

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `section` | `string` | Yes | enum: `hook`, `body`, `cta`, `hashtags` |
| `instruction` | `string` | No | max len 400; default `Make it sharper and better aligned with my audience` |
| `allow_preview_fallback` | `boolean` | No | default `false` |

**Behavior and side effects.** Rate-limited (`ai_content`). Recalls memory with `budget="low"` and logs a recall audit row. If Gemini is not configured and fallback off → `503`; if key is missing and fallback on, builds a bracketed placeholder (`[{language} Revised SECTION] ... tailored per: ...`). Otherwise calls Gemini with `_SectionRegenOut`. Hashtags are split on commas/whitespace. Appends `ContentVersion` (`created_by_agent="ScriptWriterAgent"`) and commits.

**Response.** OpenAPI responses: `200` ContentItemResponse; `422` HTTPValidationError. `200 ContentItemResponse` (updated fields; duplicate/reuse fields null).

**Errors.** `404` item not owned/missing; `503` missing Gemini key without fallback; mapped Gemini `401/404/429/502/504`; `429` own limiter; `422` invalid section/long instruction; `401`.

**Frontend mapping.** `StudioPage` regenerate buttons; instruction is fixed to `Make this sharper, more conversational, and aligned with my recalled creator preferences`.

**Notes.** A configured-but-failing Gemini call raises the mapped error even when fallback is on. No `AgentRun` or token `UsageRecord` is created by this direct call.

### 9.9.6 API-27 — GET `/api/v1/content`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** List and filter the creator's Content Library with duplicate warnings and reuse tips.

**Request.** Optional query `q` (title/body/topic search), `platform` (case-insensitive partial), `status` (exact).

| Parameter | In | Required | Type |
|---|---|---|---|
| `q` | query | No | `string | null` |
| `platform` | query | No | `string | null` |
| `status` | query | No | `string | null` |

**Behavior and side effects.** Filters by `user_id`; orders by `updated_at` descending; limits to 100 items. For each returned item, compares lowercase title with other returned titles (`SequenceMatcher` ratio ≥ 0.78 adds `duplicate_warning`) and adds a `reuse_suggestion` for YouTube/Instagram draft or approved items.

**Response.** OpenAPI responses: `200` array[ContentItemResponse]; `422` HTTPValidationError. `200 ContentItemResponse[]` with all content fields plus `duplicate_warning` and `reuse_suggestion`.

**Errors.** `401`; database errors `500`.

**Frontend mapping.** `LibraryPage` search/filter list; a request fires on every filter or query change.

**Notes.** Duplicate checks only compare items present in the current filtered response, not the entire library. Search is case-insensitive via `ILIKE`/`ilike` in SQLAlchemy and has no debounce in the UI.

### 9.9.7 API-28 — GET `/api/v1/content/learning/history`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Return recent creator feedback and learned lessons.

**Request.** None.

**Behavior and side effects.** Returns the latest 50 `ContentFeedback` rows for the authenticated user, newest first.

**Response.** OpenAPI responses: `200` array[ContentFeedbackResponse]. `200 ContentFeedbackResponse[]` with item link, rating, verdict, text fields, lesson, retention flag/note, created_at.

**Errors.** `401`.

**Frontend mapping.** Not called directly by a page; Analytics overview includes feedback patterns, and Library detail embeds feedback for one item.

**Notes.** Useful for API clients and debugging the learning loop.

### 9.9.8 API-29 — GET `/api/v1/content/{item_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Return one content item with its full version history and feedback entries.

**Request.** Path `item_id` (integer).

| Parameter | In | Required | Type |
|---|---|---|---|
| `item_id` | path | Yes | `integer` |

**Behavior and side effects.** Loads the owned item with versions sorted by version number descending and feedback entries.

**Response.** OpenAPI responses: `200` ContentDetailResponse; `422` HTTPValidationError. `200 ContentDetailResponse` = item fields + `versions[]` + `feedback_entries[]`.

**Errors.** `404` not found/not owned; `401`.

**Frontend mapping.** `LibraryPage` **Versions & Detail** and title click; detail panel shows title, memory badge, body, version list.

**Notes.** Duplicate warning/reuse suggestion are not computed by this detail route (they remain null).

### 9.9.9 API-30 — POST `/api/v1/content`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `CreateContentRequest` (`application/json`).

**Purpose.** Manually create a content item and initial version without AI.

**Request.** JSON body `CreateContentRequest`: required `title` (2–255) and `body` (min 3); optional `topic`, `platform`, `content_type`, `language`, `tone`, `hook`, `cta`, `hashtags[]`.

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `title` | `string` | Yes | min len 2; max len 255 |
| `topic` | `string` | No | max len 255; default empty |
| `platform` | `string` | No | max len 40; default `Instagram` |
| `content_type` | `string` | No | max len 64; default `reel_script` |
| `language` | `string` | No | max len 80; default `English` |
| `tone` | `string` | No | max len 120; default `Practical` |
| `hook` | `string` | No | default empty |
| `body` | `string` | Yes | min len 3 |
| `cta` | `string` | No | default empty |
| `hashtags` | `array<string>` | No | — |

**Behavior and side effects.** Inserts a `ContentItem` with status `draft`, `contributing_agents=["manual"]`, `memory_used_summary="Created manually in Content Studio"`, `generation_source="manual"`; topic defaults to title if omitted. Adds `ContentVersion` v1 (`change_summary="Initial manual draft"`, `created_by_agent="user"`).

**Response.** OpenAPI responses: `201` ContentItemResponse; `422` HTTPValidationError. `201 ContentItemResponse`.

**Errors.** `422` validation; `401`; `500` database error.

**Frontend mapping.** Not called by the frontend in current code; the Studio creates content through `/content/generate`.

**Notes.** API-only creation path. It does not set `idea_id` or `agent_run_id`; the caller receives no duplicate/reuse fields.

### 9.9.10 API-31 — PATCH `/api/v1/content/{item_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `UpdateContentRequest` (`application/json`).

**Purpose.** Edit content fields and/or status, always saving a new version snapshot.

**Request.** Path `item_id`; JSON body `UpdateContentRequest`: optional `title` (2–255), `hook`, `body`, `cta`, `hashtags[]`, `status` in `draft|approved|archived`; `change_summary` (default `Edited in Content Studio`, max 255).

| Parameter | In | Required | Type |
|---|---|---|---|
| `item_id` | path | Yes | `integer` |

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `title` | `string | null` | No | — |
| `hook` | `string | null` | No | — |
| `body` | `string | null` | No | — |
| `cta` | `string | null` | No | — |
| `hashtags` | `array<string> | null` | No | — |
| `status` | `string | null` | No | — |
| `change_summary` | `string` | No | max len 255; default `Edited in Content Studio` |

> Manual correction from source review: in `schemas/content.py`, `status` is `Optional[Literal["draft", "approved", "archived"]]`; the flattened schema in `facts.json` omits that Literal. The route accepts only those three values.

**Behavior and side effects.** Checks ownership, applies provided fields, computes highest existing version number + 1, and inserts a `ContentVersion` with `created_by_agent="user"`.

**Response.** OpenAPI responses: `200` ContentItemResponse; `422` HTTPValidationError. `200 ContentItemResponse`.

**Errors.** `404`; `422` invalid title/status; `401`.

**Frontend mapping.** `StudioPage` Save Draft / Approve; `LibraryPage` Approve/Archive with change summary `Status updated to {status}`.

**Notes.** A status-only change still creates a version. `published_verified` is not accepted by the schema. The response does not compute duplicate/reuse fields.

### 9.9.11 API-32 — DELETE `/api/v1/content/{item_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Delete a content item and its dependent versions/feedback.

**Request.** Path `item_id` (integer).

| Parameter | In | Required | Type |
|---|---|---|---|
| `item_id` | path | Yes | `integer` |

**Behavior and side effects.** Checks ownership, deletes the item; `content_versions` and linked `content_feedback` cascade; linked schedules and analytics have `content_item_id` set to null.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200 {deleted: true, id: item_id}`.

**Errors.** `404`; `401`.

**Frontend mapping.** `LibraryPage` **Delete** button; no confirmation dialog in current code.

**Notes.** Hindsight memories derived from the item are not deleted. Related schedule and analytics rows remain with a null item link.

### 9.9.12 API-33 — POST `/api/v1/content/{item_id}/feedback`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `ContentFeedbackRequest` (`application/json`).

**Purpose.** Record creator feedback for an item and retain the derived lesson in memory.

**Request.** Path `item_id`; JSON body `ContentFeedbackRequest`: required `rating` (1–5); optional `verdict` (default `accepted`: accepted|edited|rejected), `what_worked`, `what_to_improve`, `directive_text` (each max 1,000).

| Parameter | In | Required | Type |
|---|---|---|---|
| `item_id` | path | Yes | `integer` |

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `rating` | `integer` | Yes | min 1.0; max 5.0 |
| `verdict` | `string` | No | enum: `accepted`, `edited`, `rejected`; default `accepted` |
| `what_worked` | `string` | No | max len 1000; default empty |
| `what_to_improve` | `string` | No | max len 1000; default empty |
| `directive_text` | `string` | No | max len 1000; default empty |

**Behavior and side effects.** Checks ownership; builds `learned_lesson` from directive/improvement/keep-doing notes, or a rating fallback when all are empty; inserts and commits feedback; calls Hindsight retain as `feedback_lesson`; updates `retained_in_memory` and `memory_status_note`; commits again.

**Response.** OpenAPI responses: `200` ContentFeedbackResponse; `422` HTTPValidationError. `200 ContentFeedbackResponse`.

**Errors.** `404`; `422` rating outside 1–5 or invalid verdict; `401`. Hindsight failure does not fail the request; `retained_in_memory=false` and the error is in `memory_status_note`.

**Frontend mapping.** `StudioPage` **Teach Your Creator Agent** form → **Save Feedback & Retain in Hindsight**; clears the three text fields after success.

**Notes.** No rate limit and no AI call. Repeated submissions create duplicate feedback rows and Hindsight memories. Local fallback recall uses the latest four rows.

## 9.10 Agents

### 9.10.1 API-34 — GET `/api/v1/agents/catalog`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Return the specialized agent roster and the workflow-to-agent pipeline map.

**Request.** None.

**Behavior and side effects.** Serializes the eight agents and `WORKFLOW_PIPELINES` from the orchestrator registry.

**Response.** OpenAPI responses: `200` Successful Response. `200` object with agent catalog entries and workflow pipelines for the six workflow types.

**Errors.** `401`.

**Frontend mapping.** `AgentsPage` roster and pipeline reference.

**Notes.** The catalog includes `video_repurposing`, although the Agent Control Center dropdown excludes that option.

### 9.10.2 API-35 — POST `/api/v1/agents/orchestrate`

**Auth:** JWT required. **Rate limit:** Rate-limited (bucket `ai_agents`, 30/min default).

**Request schema:** `OrchestratorRunRequest` (`application/json`).

**Purpose.** Run a selected multi-agent workflow manually and return the full trace.

**Request.** JSON body `OrchestratorRunRequest`: `workflow_type` in `idea_discovery|script_generation|cross_platform_campaign|full_autonomous_pipeline|performance_learning` (default full pipeline); `request_text` (3–2,000 chars); `target_platforms[]`; `content_format`; optional language/tone overrides; `allow_preview_fallback`.

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `workflow_type` | `string` | No | enum: `idea_discovery`, `script_generation`, `cross_platform_campaign`, `full_autonomous_pipeline`, `performance_learning`; default `full_autonomous_pipeline` |
| `request_text` | `string` | Yes | min len 3; max len 2000 |
| `target_platforms` | `array<string>` | No | — |
| `content_format` | `string` | No | default `Reel Script` |
| `language_override` | `string | null` | No | — |
| `tone_override` | `string | null` | No | — |
| `allow_preview_fallback` | `boolean` | No | default `false` |

**Behavior and side effects.** Rate-limited (`ai_agents`). Runs the orchestrator (recall, optional reflect, agents sequentially, summary retention, usage rows). On success returns the run. On failure raises the mapped HTTP error with the failed run message.

**Response.** OpenAPI responses: `200` AgentRunResponse; `422` HTTPValidationError. `200 AgentRunResponse` with status, selected agents, summaries, memory operations/summary, duration, error fields, final outputs by agent, ordered messages.

**Errors.** `503` missing Gemini key; `401` bad key; `404` model missing; `429` Gemini or own limiter; `504` timeout; `502` malformed output; `422` validation. Failed runs are saved in history.

**Frontend mapping.** `AgentsPage` workflow select, prompt, fallback checkbox, **Execute Autonomous Workflow**; displays graph, handoffs, and recent runs.

**Notes.** `video_repurposing` is not accepted by this request schema; it runs only through the video analyze route. Usage: one `agent_run` unit per run, plus `llm_tokens` when tokens were used (including completed steps of a failed run).

### 9.10.3 API-36 — GET `/api/v1/agents/runs`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** List recent agent runs for the creator, with ordered messages.

**Request.** Optional query `limit` (integer, default 20, allowed 1–100).

| Parameter | In | Required | Type |
|---|---|---|---|
| `limit` | query | No | `integer` |

**Behavior and side effects.** Returns the user's runs newest first up to `limit`, serialized with all messages.

**Response.** OpenAPI responses: `200` array[AgentRunResponse]; `422` HTTPValidationError. `200 AgentRunResponse[]`.

**Errors.** `401`; `422` invalid limit.

**Frontend mapping.** `AgentsPage` recent runs list; after an action the page reloads it.

**Notes.** Response size grows with messages per run; there is no pagination beyond the limit.

### 9.10.4 API-37 — GET `/api/v1/agents/runs/{run_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Fetch one owned agent run trace.

**Request.** Path `run_id` (integer).

| Parameter | In | Required | Type |
|---|---|---|---|
| `run_id` | path | Yes | `integer` |

**Behavior and side effects.** Loads the run with messages by ID and `user_id`.

**Response.** OpenAPI responses: `200` AgentRunResponse; `422` HTTPValidationError. `200 AgentRunResponse`.

**Errors.** `404` not found/not owned; `401`.

**Frontend mapping.** `AgentsPage` run selection uses the list data; this endpoint is available to API clients and not required by the page.

**Notes.** Failed runs and review-needed runs are returned normally with their status and error summary.

## 9.11 Analytics and Learning

### 9.11.1 API-38 — GET `/api/v1/analytics/overview`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Return the analytics dashboard aggregates, trends, distributions, feedback patterns, and records.

**Request.** None.

**Behavior and side effects.** Loads all content items, schedules, analytics records (ascending by date), and feedback for the user. Splits records by `is_sample_demo`; computes counts (created, approved, scheduled, published_verified), engagement totals across **all** records, platform/format distributions from content items, trend points per record, feedback patterns, and a data-integrity label.

**Response.** OpenAPI responses: `200` Successful Response. `200` object with `counts`, `engagement_totals`, `data_integrity` (label, real/sample counts, explanation), `platform_distribution`, `format_distribution`, `performance_trends`, `feedback_patterns`, `records`.

**Errors.** `401`; `500` database error.

**Frontend mapping.** `AnalyticsPage` KPI cards, charts, integrity banner, and feedback history.

**Notes.** No pagination; all user records are loaded. `published_verified` count is normally zero because no route sets that status. Totals include sample demo records when present; there is no real-only total.

### 9.11.2 API-39 — POST `/api/v1/analytics/records`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `CreateAnalyticsRecordRequest` (`application/json`).

**Purpose.** Log one real, non-demo performance record manually.

**Request.** JSON body `CreateAnalyticsRecordRequest`: required `platform` (1–40 chars); optional `content_item_id`, `content_format` (default `Reel`), non-negative `views`, `likes`, `comments`, `shares`, `saves`, `watch_time_seconds`, `ctr_percent` (0–100), `notes` (max 500).

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `content_item_id` | `integer | null` | No | — |
| `platform` | `string` | Yes | min len 1; max len 40 |
| `content_format` | `string` | No | max len 64; default `Reel` |
| `views` | `integer` | No | min 0.0; default `0` |
| `likes` | `integer` | No | min 0.0; default `0` |
| `comments` | `integer` | No | min 0.0; default `0` |
| `shares` | `integer` | No | min 0.0; default `0` |
| `saves` | `integer` | No | min 0.0; default `0` |
| `watch_time_seconds` | `number` | No | min 0.0; default `0.0` |
| `ctr_percent` | `number` | No | min 0.0; max 100.0; default `0.0` |
| `notes` | `string` | No | max len 500; default empty |

**Behavior and side effects.** If `content_item_id` is provided, verifies it belongs to the caller. Inserts an `AnalyticsRecord` with `is_sample_demo=false` and commits.

**Response.** OpenAPI responses: `201` AnalyticsRecordResponse; `422` HTTPValidationError. `201 AnalyticsRecordResponse` with all record fields.

**Errors.** `404` linked content item missing/not owned; `422` validation; `401`.

**Frontend mapping.** `AnalyticsPage` **Log Real Post Performance** form → **Save Real Metric**; the form sends platform, content_format, views, likes, saves, and note `Logged manually by creator`.

**Notes.** No rate limit and no external platform call. The API's `is_sample_demo` default in the model is true, but the route explicitly sets false. No update or delete endpoint exists for records.

### 9.11.3 API-40 — POST `/api/v1/analytics/learn`

**Auth:** JWT required. **Rate limit:** Rate-limited (bucket `ai_analytics`, 30/min default).

**Request schema:** `LearningTriggerRequest` (`application/json`).

**Purpose.** Run the Performance Learning workflow over recent feedback and analytics and retain a durable lesson.

**Request.** JSON body `LearningTriggerRequest`: `question` (5–500 chars, has a default), `allow_preview_fallback` (default false).

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `question` | `string` | No | min len 5; max len 500; default `What content patterns work best and what should my strategy emphasize next week?` |
| `allow_preview_fallback` | `boolean` | No | default `false` |

**Behavior and side effects.** Rate-limited (`ai_analytics`). Runs `performance_learning`: recall → reflect → PerformanceLearningAgent → ContentStrategyAgent, with the latest 10 feedback rows and 15 analytics rows (including sample flags) attached. On success, the orchestrator retains the durable lesson as `feedback_lesson` and records usage.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200 {learning_insights: object, updated_strategy: object, agent_run: AgentRunResponse}` where `learning_insights` includes what_works, needs_improvement, possible_explanations, suggested_experiments, future_strategy_changes, durable_memory_lesson, data_caveat.

**Errors.** `503` missing Gemini key (fallback off); mapped Gemini `401/404/429/502/504`; `429` own limiter; `422` validation; `401`.

**Frontend mapping.** `AnalyticsPage` **Run Performance Learning Agent**; sends fixed question `What content patterns appear to work best and what should we adjust next week?` and displays only `learning_insights`.

**Notes.** `updated_strategy` and `agent_run` are returned but not shown on the page. Hindsight offline does not fail the run; the lesson is logged as unsynced.

## 9.12 Smart Calendar

### 9.12.1 API-41 — GET `/api/v1/calendar`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** List internal calendar entries and calendar metadata.

**Request.** Optional query `start` and `end` as date-time strings; `scheduled_for` is filtered with `>= start` and `<= end` when supplied.

| Parameter | In | Required | Type |
|---|---|---|---|
| `start` | query | No | `string | null` |
| `end` | query | No | `string | null` |

**Behavior and side effects.** Returns owned entries ordered by `scheduled_for` ascending, plus the preferred posting frequency and an external-publishing-disconnected note.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200 {items: ScheduleResponse[], recommended_posting_frequency, external_publishing_connected: false, external_publishing_note}`.

**Errors.** `422` invalid date-time; `401`.

**Frontend mapping.** `CalendarPage` loads without date parameters and filters client-side to `scheduled_for <= now + 7 days` (weekly) or `<= now + 30 days` (monthly), with no lower bound.

**Notes.** Past entries are returned and displayed; only entries beyond the selected upper horizon are hidden. Scheduling is internal only.

### 9.12.2 API-42 — POST `/api/v1/calendar`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `CreateScheduleRequest` (`application/json`).

**Purpose.** Create an internal planning entry on the calendar.

**Request.** JSON body `CreateScheduleRequest`: required `title` (2–255), `platform`, `scheduled_for` (ISO date-time); optional `content_item_id`, `lifecycle_status` (default `scheduled_internal`; allowed enum includes external values but they are rejected), `notes` (max 1,000).

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `content_item_id` | `integer | null` | No | — |
| `title` | `string` | Yes | min len 2; max len 255 |
| `platform` | `string` | Yes | min len 1; max len 40 |
| `scheduled_for` | `string` | Yes | format date-time |
| `lifecycle_status` | `string` | No | enum: `planned`, `scheduled_internal`, `submitted_external`, `published_verified`; default `scheduled_internal` |
| `notes` | `string` | No | max len 1000; default empty |

**Behavior and side effects.** Rejects `submitted_external`/`published_verified` with `400`. Verifies an optional content item belongs to the caller. Inserts a `ContentSchedule` with `is_demo=false`.

**Response.** OpenAPI responses: `201` ScheduleResponse; `422` HTTPValidationError. `201 ScheduleResponse`: id, content_item_id, title, platform, scheduled_for, lifecycle_status, notes, external_post_id, is_demo, timestamps.

**Errors.** `400` external publication status; `404` content item not owned/missing; `422` validation; `401`.

**Frontend mapping.** `CalendarPage` Add form; `LibraryPage` **Schedule** sends the item ID, title, platform, `now + 24h`, status `scheduled_internal`, and note `Scheduled from Content Library`.

**Notes.** No external social network is contacted. `external_post_id` is not set by this route.

### 9.12.3 API-43 — PATCH `/api/v1/calendar/{schedule_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `UpdateScheduleRequest` (`application/json`).

**Purpose.** Update fields on an owned calendar entry.

**Request.** Path `schedule_id`; JSON body `UpdateScheduleRequest`: optional `title`, `platform`, `scheduled_for`, `lifecycle_status`, `notes`.

| Parameter | In | Required | Type |
|---|---|---|---|
| `schedule_id` | path | Yes | `integer` |

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `title` | `string | null` | No | — |
| `platform` | `string | null` | No | — |
| `scheduled_for` | `string | null` | No | — |
| `lifecycle_status` | `string | null` | No | — |
| `notes` | `string | null` | No | — |

**Behavior and side effects.** Checks ownership, rejects external statuses with `400`, applies provided non-null fields, and commits.

**Response.** OpenAPI responses: `200` ScheduleResponse; `422` HTTPValidationError. `200 ScheduleResponse`.

**Errors.** `404` entry missing/not owned; `400` external status; `422` invalid values; `401`.

**Frontend mapping.** `CalendarPage` **-1d** / **+1d** buttons send only the new `scheduled_for`.

**Notes.** `content_item_id` cannot be changed through this schema. It does not accept external publication statuses.

### 9.12.4 API-44 — DELETE `/api/v1/calendar/{schedule_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Delete an owned calendar entry.

**Request.** Path `schedule_id` (integer).

| Parameter | In | Required | Type |
|---|---|---|---|
| `schedule_id` | path | Yes | `integer` |

**Behavior and side effects.** Checks ownership and deletes the `ContentSchedule` row.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200 {deleted: true, id: schedule_id}`.

**Errors.** `404`; `401`.

**Frontend mapping.** `CalendarPage` trash button; no confirmation dialog.

**Notes.** Deleting a calendar entry does not affect the linked content item.

## 9.13 Video Intelligence

### 9.13.1 API-45 — GET `/api/v1/video/capabilities`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Report which media and transcription paths are available on this backend instance.

**Request.** None.

**Behavior and side effects.** Checks FFmpeg availability, Groq key presence, and settings for upload and Whisper.

**Response.** OpenAPI responses: `200` Successful Response. `200 {ffmpeg_available, groq_whisper_configured, whisper_model, max_upload_mb, transcript_workflow_available: true}`.

**Errors.** `401`.

**Frontend mapping.** `VideoPage` capability banner and mode hint.

**Notes.** `transcript_workflow_available` is always true because transcript import has no FFmpeg/Groq dependency. Does not probe whether the Groq key or model is actually valid.

### 9.13.2 API-46 — POST `/api/v1/video/upload`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `Body_upload_video_api_v1_video_upload_post` (`multipart/form-data`).

**Purpose.** Store an uploaded video/audio file, extract audio when possible, and optionally transcribe it with Groq Whisper.

**Request.** `multipart/form-data` fields: required `title` (form string; the UI falls back to the filename), optional `language` (default `en`), required `file`.

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `title` | `string` | Yes | — |
| `language` | `string` | No | default `en` |
| `file` | `binary` | Yes | — |

**Behavior and side effects.** Reads 1 MB chunks into memory until the size limit (100 MB default; over → `413`), then validates extension allowlist, MIME prefix (`video/`, `audio/`, or `application/octet-stream`), non-empty file, UUID filename, and destination containment. Probes duration; extracts/reuses audio; if FFmpeg unavailable sets `unavailable_ffmpeg`; if audio present but no Groq key sets `uploaded`; otherwise transcribes with Whisper and stores a transcript (`transcript_ready`) or records `failed`. Always inserts a `video_process` usage record and commits.

**Response.** OpenAPI responses: `201` UploadedVideoResponse; `422` HTTPValidationError. `201 UploadedVideoResponse` with metadata, processing_status, pipeline_notes, optional transcript, and clips.

**Errors.** `400` invalid extension/MIME or empty file; `413` size over limit; `422` missing title/file; `401`. Groq transcription failure returns `201` with `processing_status="failed"` and the error in notes.

**Frontend mapping.** `VideoPage` upload form with progress bar; sends title or filename and `language=en`.

**Notes.** Not rate-limited. Accepted file bytes are buffered in memory before writing. Files are not deleted by any API.

### 9.13.3 API-47 — POST `/api/v1/video/transcript-import`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `TranscriptImportRequest` (`application/json`).

**Purpose.** Create a transcript-only video session from user-provided timestamped segments.

**Request.** JSON body `TranscriptImportRequest`: required `title` (2–255), `segments[]` (min 1; each `start >= 0`, `end > 0`, non-empty `text`), optional `language` (default `en`).

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `title` | `string` | Yes | min len 2; max len 255 |
| `language` | `string` | No | max len 40; default `en` |
| `segments` | `array<TranscriptSegmentSchema>` | Yes | min items 1 |

**Behavior and side effects.** Rejects any segment with `end <= start` (`400`); computes duration as max end and joins text; inserts an `UploadedVideo` with empty `file_path`, filename `transcript_import.json`, status `transcript_ready`, and a `VideoTranscript` with source `user_provided_transcript`.

**Response.** OpenAPI responses: `201` UploadedVideoResponse; `422` HTTPValidationError. `201 UploadedVideoResponse` with transcript and empty clips.

**Errors.** `400` any invalid segment order; `422` validation; `401`.

**Frontend mapping.** `VideoPage` **Import Timestamped Transcript** form; parses `start|end|text` lines and silently drops invalid lines before sending.

**Notes.** No file is written. Clip export later fails with `422` because there is no source media file; analysis works.

### 9.13.4 API-48 — GET `/api/v1/video`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** List the creator's video/transcript sessions with transcripts and clips.

**Request.** None.

**Behavior and side effects.** Returns the latest 30 owned videos ordered by creation time descending, with transcript and clips eager-loaded.

**Response.** OpenAPI responses: `200` array[UploadedVideoResponse]. `200 UploadedVideoResponse[]`.

**Errors.** `401`.

**Frontend mapping.** `VideoPage` loadAll() list of sessions.

**Notes.** No pagination beyond 30. Serialized `download_ready` checks file existence on disk for each clip.

### 9.13.5 API-49 — GET `/api/v1/video/{video_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Fetch one owned video session with transcript and clips.

**Request.** Path `video_id` (integer).

| Parameter | In | Required | Type |
|---|---|---|---|
| `video_id` | path | Yes | `integer` |

**Behavior and side effects.** Loads the video with transcript/clips by ID and `user_id`.

**Response.** OpenAPI responses: `200` UploadedVideoResponse; `422` HTTPValidationError. `200 UploadedVideoResponse`.

**Errors.** `404` not found/not owned; `401`.

**Frontend mapping.** Not called directly by `VideoPage`; list/analyze responses supply the selected video. Available to API clients.

**Notes.** Path is declared after `/capabilities`, `/clips/...`, `/transcript-import`, and `/upload`, so those static routes are not captured as IDs.

### 9.13.6 API-50 — POST `/api/v1/video/{video_id}/analyze`

**Auth:** JWT required. **Rate limit:** Rate-limited (bucket `ai_video`, 30/min default).

**Request schema:** `AnalyzeVideoRequest` (`application/json`).

**Purpose.** Suggest grounded short-form clips from a transcript using the Video Intelligence workflow.

**Request.** Path `video_id`; JSON body `AnalyzeVideoRequest`: `allow_preview_fallback` (default false).

| Parameter | In | Required | Type |
|---|---|---|---|
| `video_id` | path | Yes | `integer` |

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `allow_preview_fallback` | `boolean` | No | default `false` |

**Behavior and side effects.** Rate-limited (`ai_video`). Requires an existing transcript with non-empty segments. Runs `video_repurposing`: CreatorIntelligence → VideoIntelligence → BrandVoice with the transcript segments as `extra_inputs.segments`. The agent clamps times to transcript min/max and returns clips. After a successful run, deletes old clips, inserts new `VideoClip` rows with server-built overlapping excerpts and `export_status="suggested"`, sets video status `analyzed`, and commits.

**Response.** OpenAPI responses: `200` UploadedVideoResponse; `422` HTTPValidationError. `200 UploadedVideoResponse` with the transcript and new clips.

**Errors.** `400` no transcript/segments; `404` video not owned/missing; `503` missing Gemini key; mapped Gemini `401/404/429/502/504`; `429` own limiter; `422`; `401`.

**Frontend mapping.** `VideoPage` **Identify Clip Opportunities**; sends the page-level fallback checkbox value and replaces the selected video with the response.

**Notes.** The route does not re-clamp clip times; clamping is in `VideoIntelligenceAgent`. Existing clips are deleted only after a successful run. A new analysis replaces clip rows; old exported files remain on disk without references. Each run records a work summary in Hindsight when available.

### 9.13.7 API-51 — PATCH `/api/v1/video/clips/{clip_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `UpdateClipRequest` (`application/json`).

**Purpose.** Edit clip bounds and optional metadata, recompute the excerpt, and invalidate any previous export.

**Request.** Path `clip_id`; JSON body `UpdateClipRequest`: optional `title` (2–255), `start_seconds` (>= 0), `end_seconds` (> 0), `hook`, `caption`, `platform`.

| Parameter | In | Required | Type |
|---|---|---|---|
| `clip_id` | path | Yes | `integer` |

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `title` | `string | null` | No | — |
| `start_seconds` | `number | null` | No | — |
| `end_seconds` | `number | null` | No | — |
| `hook` | `string | null` | No | — |
| `caption` | `string | null` | No | — |
| `platform` | `string | null` | No | — |

**Behavior and side effects.** Checks ownership; computes new bounds using stored values for omitted fields; rejects `end <= start` (`400`) and `end > duration + 0.5` when duration is known (`400`); rounds bounds to two decimals; updates metadata; recomputes excerpt from overlapping segments; if start/end were supplied, resets `export_status="suggested"` and clears `clip_file_path`; commits.

**Response.** OpenAPI responses: `200` VideoClipResponse; `422` HTTPValidationError. `200 VideoClipResponse` with `download_ready` derived from status, stored path, and file existence.

**Errors.** `404` clip not owned/missing; `400` invalid bounds; `422` invalid numbers/title; `401`.

**Frontend mapping.** `VideoPage` **Save Bounds** sends only `start_seconds` and `end_seconds`; parent state replaces the clip.

**Notes.** Metadata-only updates (title/hook/caption/platform) do not reset export status because no bounds were provided. UI number inputs step by 0.5 but are not the security boundary.

### 9.13.8 API-52 — POST `/api/v1/video/clips/{clip_id}/export`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Trim the clip into a real MP4 file with FFmpeg when a source file is available.

**Request.** Path `clip_id`; no body.

| Parameter | In | Required | Type |
|---|---|---|---|
| `clip_id` | path | Yes | `integer` |

**Behavior and side effects.** Checks ownership. Calls `export_video_clip()` with the video `file_path` (or `__missing__` when empty). It requires FFmpeg, an existing source file, an output directory, runs FFmpeg with a 120-second timeout and argument list (`-ss`, `-to`, libx264/aac, faststart), and requires a non-empty output. On failure sets status `ffmpeg_unavailable` or `failed`, commits, and raises `422`. On success stores path, sets `ready_for_download`, commits.

**Response.** OpenAPI responses: `200` VideoClipResponse; `422` HTTPValidationError. `200 VideoClipResponse` with `export_status="ready_for_download"`, `download_ready=true` when file exists.

**Errors.** `404` clip not owned/missing; `422` FFmpeg missing, source file missing (including transcript-only sessions), or FFmpeg error; `401`.

**Frontend mapping.** `VideoPage` **Trim Clip**; toast reports success or the `422` error message; the Download button appears when `download_ready` is true.

**Notes.** Not rate-limited. A configured FFmpeg failure is stored as `failed`; missing FFmpeg is stored as `ffmpeg_unavailable`. Browser Axios timeout is 45 seconds while FFmpeg timeout is 120 seconds.

### 9.13.9 API-53 — GET `/api/v1/video/clips/{clip_id}/download`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Stream an exported clip MP4 to its owner.

**Request.** Path `clip_id`; Bearer token required.

| Parameter | In | Required | Type |
|---|---|---|---|
| `clip_id` | path | Yes | `integer` |

**Behavior and side effects.** Checks ownership and that `export_status == "ready_for_download"` with a stored path (`409` otherwise); checks the file exists (`404` otherwise); returns `FileResponse` as `video/mp4` with filename `creatoros_clip_{clip_id}.mp4`.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200` binary MP4 stream with Content-Disposition filename.

**Errors.** `404` clip not owned/missing or exported file missing on disk; `409` not exported/ready; `401`.

**Frontend mapping.** `VideoPage` **Download** uses `fetch()` with Bearer header, converts to Blob, and triggers a download; a non-OK response shows a generic toast.

**Notes.** The server-side file path is never returned in JSON. Not rate-limited.

## 9.14 Audio Narration (Edge TTS)

### 9.14.1 API-54 — GET `/api/v1/audio/voices`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** List Microsoft Edge TTS neural voices available for narration.

**Request.** Optional query `locale` and `q` (case-insensitive search across voice name, friendly name, locale, language, gender).

| Parameter | In | Required | Type |
|---|---|---|---|
| `locale` | query | No | `string | null` |
| `q` | query | No | `string | null` |

**Behavior and side effects.** Calls `tts_service.list_voices()`, which uses an in-memory voice cache with a one-hour TTL; filters by locale prefix or text query; sorts by locale and short name.

**Response.** OpenAPI responses: `200` array[TTSVoiceInfo]; `422` HTTPValidationError. `200 TTSVoiceInfo[]`: short_name, friendly_name, locale, language, gender, personalities[].

**Errors.** `504` timeout fetching voices without cache; `503` upstream voice service unavailable without cache; `401`; TTS errors are mapped from `TTSServiceError`.

**Frontend mapping.** `AudioNarrationPanel` loads this on mount (both the Studio compact panel and the Video Producer narration panel).

**Notes.** No rate limit. Edge TTS has no API key; it uses Microsoft's online voice service. If a refresh fails but a cached list exists, the cached list is returned.

### 9.14.2 API-55 — POST `/api/v1/audio/generate`

**Auth:** JWT required. **Rate limit:** Rate-limited (bucket `media_tts`, 60/min default (RATE_LIMIT_MEDIA_PER_MINUTE)).

**Request schema:** `GenerateAudioRequest` (`application/json`).

**Purpose.** Synthesize narration text into an MP3 with Edge TTS and save it as a reusable audio record.

**Request.** JSON body `GenerateAudioRequest`: optional `title` (max 255), `content_item_id`, `text` (max 15,000); `voice` (default `en-US-AriaNeural`, 3–120 chars), `rate` matching `^[+-]\d{1,3}%$` (default `+0%`), `pitch` matching `^[+-]\d{1,3}Hz$` (default `+0Hz`).

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `title` | `string | null` | No | — |
| `content_item_id` | `integer | null` | No | — |
| `text` | `string | null` | No | — |
| `voice` | `string` | No | min len 3; max len 120; default `en-US-AriaNeural` |
| `rate` | `string` | No | default `+0%` |
| `pitch` | `string` | No | default `+0Hz` |

**Behavior and side effects.** Rate-limited (bucket `media_tts`, 60/min default). Verifies an optional content item belongs to the caller. If `text` is empty and a content item is supplied, composes text from hook + body + CTA. Rejects empty text (`400`). Title falls back to the content item title or the first 80 characters of text. Validates text length (config `EDGE_TTS_MAX_CHARS` 15,000), voice name pattern/catalog, rate (-50% to +100%), and pitch (-50Hz to +50Hz); streams MP3 through a temporary file; probes duration with ffprobe, falling back to Edge TTS boundary timing. Inserts `GeneratedAudio` status `ready` and a `tts_audio` usage record; commits.

**Response.** OpenAPI responses: `201` GeneratedAudioResponse; `422` HTTPValidationError. `201 GeneratedAudioResponse`: id, content_item_id, title, source_text, voice, language, rate, pitch, mime_type (`audio/mpeg`), size_bytes, duration_seconds, status, error_message, audio_ready, timestamps.

**Errors.** `404` content item not owned/missing; `400` empty text or TTS parameter validation; `422` schema validation; `502` upstream synthesis error; `504` Edge TTS timeout; `429` own limiter; `401`.

**Frontend mapping.** `AudioNarrationPanel` **Generate Audio (MP3)** / **Generate New Audio**; sends title, content_item_id, text, selected voice, rate, and `pitch: '+0Hz'`.

**Notes.** MP3 is stored under `AUDIO_EXPORT_DIR`. Edge TTS has no project API key, but it requires outbound network access to Microsoft's service. Voice catalog fetch failure during synthesis is tolerated so the synthesize call can still be attempted; the result is reported honestly.

### 9.14.3 API-56 — POST `/api/v1/audio/{audio_id}/regenerate`

**Auth:** JWT required. **Rate limit:** Rate-limited (bucket `media_tts`, 60/min default (RATE_LIMIT_MEDIA_PER_MINUTE)).

**Request schema:** `RegenerateAudioRequest` (`application/json`).

**Purpose.** Re-synthesize an existing narration record with updated text, voice, rate, pitch, or title.

**Request.** Path `audio_id`; JSON body `RegenerateAudioRequest`: optional `title`, `text`, `voice`, `rate`, `pitch`.

| Parameter | In | Required | Type |
|---|---|---|---|
| `audio_id` | path | Yes | `integer` |

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `title` | `string | null` | No | — |
| `text` | `string | null` | No | — |
| `voice` | `string | null` | No | — |
| `rate` | `string | null` | No | — |
| `pitch` | `string | null` | No | — |

**Behavior and side effects.** Rate-limited (`media_tts`). Loads the owned audio record, uses existing values for omitted fields, synthesizes a new MP3, probes duration, updates the record fields in place, records a `tts_audio_regen` usage row, commits, and deletes the previous MP3 file if its path changed.

**Response.** OpenAPI responses: `200` GeneratedAudioResponse; `422` HTTPValidationError. `200 GeneratedAudioResponse` for the updated record.

**Errors.** `404` audio not owned/missing; `400` TTS validation; `502` upstream synthesis error; `504` timeout; `429` limiter; `422`; `401`.

**Frontend mapping.** `AudioNarrationPanel` **Regenerate Current** when an audio record is selected/current; also called when no current audio exists (it then creates new audio).

**Notes.** No new audio record is created; the same row ID and file link stay. Any video project linked to this audio sees the updated file and duration.

### 9.14.4 API-57 — GET `/api/v1/audio`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** List the creator's saved narration records.

**Request.** Optional query `content_item_id` to filter by linked content item.

| Parameter | In | Required | Type |
|---|---|---|---|
| `content_item_id` | query | No | `integer | null` |

**Behavior and side effects.** Returns up to 50 owned `GeneratedAudio` rows ordered by `updated_at` descending; each is serialized with `audio_ready` derived from status, stored path, and file existence.

**Response.** OpenAPI responses: `200` array[GeneratedAudioResponse]; `422` HTTPValidationError. `200 GeneratedAudioResponse[]`.

**Errors.** `401`.

**Frontend mapping.** `VideoProducerStudio` workspace load and `AudioNarrationPanel` saved-audio selector.

**Notes.** Fixed limit of 50; no pagination.

### 9.14.5 API-58 — GET `/api/v1/audio/{audio_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Fetch one generated audio record.

**Request.** Path `audio_id` (integer).

| Parameter | In | Required | Type |
|---|---|---|---|
| `audio_id` | path | Yes | `integer` |

**Behavior and side effects.** Loads the audio row by ID and `user_id` and serializes it.

**Response.** OpenAPI responses: `200` GeneratedAudioResponse; `422` HTTPValidationError. `200 GeneratedAudioResponse`.

**Errors.** `404` not found/not owned; `401`.

**Frontend mapping.** Not called directly by the frontend; list and generate responses supply the panel state.

**Notes.** Does not return the server file path.

### 9.14.6 API-59 — GET `/api/v1/audio/{audio_id}/file`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Stream an MP3 for preview or download it as an attachment.

**Request.** Path `audio_id`; optional query `download` (default false).

| Parameter | In | Required | Type |
|---|---|---|---|
| `audio_id` | path | Yes | `integer` |
| `download` | query | No | `boolean` |

**Behavior and side effects.** Checks ownership and readiness (`status == "ready"` with a path), then returns `FileResponse` with `audio/mpeg`, a sanitized filename from the title, and disposition `inline` or `attachment`.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200` MP3 binary stream.

**Errors.** `404` audio not owned/missing or file missing on disk; `409` audio status not ready or no path; `401`.

**Frontend mapping.** `AudioNarrationPanel` uses `fetchAuthorizedBlobUrl('/audio/{id}/file')` for the inline audio preview and `downloadAuthorizedFile('/audio/{id}/file?download=true', ...)` for **Download MP3**.

**Notes.** Not rate-limited; requires Bearer auth, so the browser must fetch with the header rather than use a bare `<audio src>`.

### 9.14.7 API-60 — DELETE `/api/v1/audio/{audio_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Delete a saved narration record and its MP3 file.

**Request.** Path `audio_id` (integer).

| Parameter | In | Required | Type |
|---|---|---|---|
| `audio_id` | path | Yes | `integer` |

**Behavior and side effects.** Checks ownership, deletes the row (linked `video_projects.audio_id` becomes null), commits, then removes the MP3 from disk if it is inside the audio export directory.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200 {deleted: true, id: audio_id}`.

**Errors.** `404` not owned/missing; `401`.

**Frontend mapping.** No delete button in the current narration panel or Video Producer UI; available through API clients.

**Notes.** Deleting audio does not delete video projects. A project that relied on it can no longer render until another audio is attached.

## 9.15 Stock Video Search (Coverr)

### 9.15.1 API-61 — GET `/api/v1/stock-videos/capabilities`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Report whether Coverr stock video search is configured and related limits.

**Request.** None.

**Behavior and side effects.** Reads the active provider (`stock_video_service.default_provider_name` = `coverr`), the Coverr key presence, and settings.

**Response.** OpenAPI responses: `200` Successful Response. `200 {provider: "coverr", configured, max_clip_mb, attribution_required: true, attribution_credit: "Videos by Coverr", attribution_url: "https://coverr.co/?utm_source=creatoros_ai&utm_medium=referral&utm_campaign=api"}`.

**Errors.** `401`.

**Frontend mapping.** Not called directly by the frontend; `VideoProducerStudio` uses `/video-studio/capabilities` and `GET /stock-videos/search`.

**Notes.** Does not call Coverr; `configured: true` only means the key string is non-empty, not that Coverr accepts it.

### 9.15.2 API-62 — GET `/api/v1/stock-videos/search`

**Auth:** JWT required. **Rate limit:** Rate-limited (bucket `media_stock`, 60/min default (RATE_LIMIT_MEDIA_PER_MINUTE)).

**Purpose.** Search Coverr for stock video clips and return normalized metadata and attribution fields.

**Request.** Query: required `query` (1–200 chars); optional `orientation` (portrait|landscape|square; anything else means all), `sort` (popular|trending|date; anything else defaults to `popular`), `page` (1–50, default 1), `per_page` (1–30, default 12), `min_duration` (>=1 sec), `max_duration` (>=1 sec), `provider` (optional; only `coverr` is enabled).

| Parameter | In | Required | Type |
|---|---|---|---|
| `query` | query | Yes | `string` |
| `orientation` | query | No | `string | null` |
| `sort` | query | No | `string | null` |
| `page` | query | No | `integer` |
| `per_page` | query | No | `integer` |
| `min_duration` | query | No | `integer | null` |
| `max_duration` | query | No | `integer | null` |
| `provider` | query | No | `string | null` |

**Behavior and side effects.** Rate-limited (bucket `media_stock`, 60/min default). Resolves the provider (unknown provider returns `400`) and requires `COVERR_API_KEY` (`503` if missing). Calls `COVERR_API_BASE_URL` (default `https://api.coverr.co`) + `/videos` with `httpx`, authenticating with the `x-api-key` header. Parameters: `query` (truncated to 120 chars), `urls=true`, zero-based `page` (`page - 1`), `page_size` (route/service `per_page`, raised up to 3× capped at 100 when local square/duration filtering is active), `sort`, and `filter=is_premium:false` plus `is_vertical:true` for portrait or `is_vertical:false` for landscape (square and duration filters are applied client-side; portrait/landscape are server-filtered and also re-checked locally). Responses are cached in memory per key digest/query/filters for `COVERR_CACHE_TTL_SECONDS` (1 h default, minimum 60 s, max 200 entries). For each hit it reads `urls.mp4_preview` or fallback URLs, picks preview as `mp4_preview || mp4 || mp4_download` and download as `mp4 || mp4_download || mp4_preview` (HTTPS only), reads thumbnail/poster, duration (default 5.0 s), `max_width`/`max_height` (default 1920×1080), `is_vertical`, resolution labels (`360p preview`, `720p HD`, `source`), effective output width/height scaled when the HD label is lower than source, title (fallback tags or `Coverr Clip #{id}`), and builds the Coverr source URL (`https://coverr.co/videos/{slug}?utm_source=creatoros_ai&utm_medium=referral&utm_campaign=api`) or attribution URL. It reads `X-RateLimit-*` headers if present.

**Response.** OpenAPI responses: `200` StockVideoSearchResponse; `422` HTTPValidationError. `200 StockVideoSearchResponse`: provider (`coverr`), query, page, per_page, total_results, rate_limit_remaining, rate_limit_reset, attribution_credit (`Videos by Coverr`), attribution_url, results[] (provider `coverr`, external_id, title, thumbnail_url, preview_url, download_url, duration, width, height, aspect_ratio, available_resolutions[], author_name `Coverr`, author_url, source_url, attribution_text `Videos by Coverr`, scene_label).

**Errors.** `503` Coverr key missing or connection error; `504` Coverr timeout; `502` Coverr authentication (401/403), upstream HTTP error, invalid payload, or connection-level failure; `429` Coverr rate limit or own limiter; `400` disallowed provider or Coverr rejecting parameters (400/422); `422` invalid query params; `401`.

**Frontend mapping.** `VideoProducerStudio` **Search Footage**; sends query, orientation (omitted when `all`, which is the default), page, per_page=9; it does not send a sort value (backend defaults to popular). Scene suggestion buttons run the query immediately; Previous/Next page buttons page through results.

**Notes.** Coverr search results are normalized metadata; the backend does not proxy preview bytes. The browser plays Coverr/CDN-hosted previews; nginx CSP allows `coverr.co`, `*.coverr.co`, `storage.googleapis.com`, and `storage.cloud.google.com` for images/media. The API key is sent in the `x-api-key` header, and connection errors do not expose request details.

### 9.15.3 API-63 — POST `/api/v1/stock-videos/extract-scenes`

**Auth:** JWT required. **Rate limit:** Rate-limited (bucket `media_stock`, 60/min default (RATE_LIMIT_MEDIA_PER_MINUTE)).

**Request schema:** `ExtractScenesRequest` (`application/json`).

**Purpose.** Split a script into up to eight visual scene suggestions with short stock-video search queries.

**Request.** JSON body `ExtractScenesRequest`: optional `content_item_id`, `script_text` (max 15,000); `max_scenes` (1–8, default 5); `use_ai` (default true).

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `content_item_id` | `integer | null` | No | — |
| `script_text` | `string | null` | No | — |
| `max_scenes` | `integer` | No | min 1.0; max 8.0; default `5` |
| `use_ai` | `boolean` | No | default `true` |

**Behavior and side effects.** Rate-limited (`media_stock`). If `script_text` is empty, loads the owned content item and composes hook/body/CTA; `404` if missing and `400` if neither has text. Splits lines/sentences into up to `max_scenes` scene texts. If `use_ai` is true and Gemini is configured, calls Gemini structured output for 2–4 word Coverr search queries using the first 4,000 script characters; any `GeminiServiceError` is swallowed and it falls back to local keyword extraction. Keyword fallback strips bracketed cues, removes stopwords, and uses up to four terms (or `technology workspace laptop`). Returns `extraction_source` as `gemini_llm` or `keyword_extractor`.

**Response.** OpenAPI responses: `200` ExtractScenesResponse; `422` HTTPValidationError. `200 ExtractScenesResponse`: scenes[] (scene_number, scene_text, search_query, mood_or_visual) and extraction_source.

**Errors.** `404` content item not owned/missing; `400` empty script; `422` validation; `429` own limiter; `401`.

**Frontend mapping.** `VideoProducerStudio` **Suggest Scenes from Script**; sends script_text when present, otherwise content_item_id, max_scenes=5, use_ai=true; fills the search query with the first scene if the search box is empty.

**Notes.** Gemini failure does not produce an error here; the response honestly reports the keyword fallback source. No LLM token usage is recorded for this direct Gemini call.

## 9.16 AI Video Production

### 9.16.1 API-64 — GET `/api/v1/video-studio/capabilities`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Report readiness of the AI Video Producer components.

**Request.** None.

**Behavior and side effects.** Checks FFmpeg, always reports Edge TTS available, checks Coverr key presence, and lists supported dimensions and transitions.

**Response.** OpenAPI responses: `200` Successful Response. `200 {ffmpeg_available, edge_tts_available: true, stock_video_provider: "coverr", coverr_configured, max_stock_clip_mb, attribution_credit: "Videos by Coverr", attribution_url, aspect_ratios: ["9:16","16:9","1:1"], transitions: ["crossfade","none"]}`.

**Errors.** `401`.

**Frontend mapping.** `VideoProducerStudio` workspace load and capability banner.

**Notes.** `edge_tts_available` is a static true flag; actual TTS availability is discovered on first voice/synthesis call.

### 9.16.2 API-65 — GET `/api/v1/video-studio/projects`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** List recent AI Video Producer projects for the creator.

**Request.** None.

**Behavior and side effects.** Returns up to 40 owned `VideoProject` rows ordered by `updated_at` descending, with attached audio serialized and `output_ready` derived from status and file existence.

**Response.** OpenAPI responses: `200` array[VideoProjectResponse]. `200 VideoProjectResponse[]`.

**Errors.** `401`.

**Frontend mapping.** `VideoProducerStudio` workspace load; populates the saved projects selector and restores the first project when none is active.

**Notes.** Fixed limit of 40; no pagination.

### 9.16.3 API-66 — POST `/api/v1/video-studio/projects`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `CreateVideoProjectRequest` (`application/json`).

**Purpose.** Create a draft video project with script, optional audio and content links, aspect ratio, transition, and selected stock clips.

**Request.** JSON body `CreateVideoProjectRequest`: `title` (2–255); optional `content_item_id`, `audio_id`, `script_text` (max 15,000); `aspect_ratio` in `9:16|16:9|1:1` (default 9:16); `transition_style` in `crossfade|none`; `selected_clips` up to 15 `StockVideoClipItem` objects.

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `title` | `string` | Yes | min len 2; max len 255 |
| `content_item_id` | `integer | null` | No | — |
| `audio_id` | `integer | null` | No | — |
| `script_text` | `string` | No | max len 15000; default empty |
| `aspect_ratio` | `string` | No | enum: `9:16`, `16:9`, `1:1`; default `9:16` |
| `transition_style` | `string` | No | enum: `crossfade`, `none`; default `crossfade` |
| `selected_clips` | `array<StockVideoClipItem>` | No | — |

**Behavior and side effects.** Verifies owned content item and audio. For every selected clip, requires an enabled provider (`coverr`) and validates `download_url` as HTTPS on the provider's initial host allowlist (`coverr.co`, `cdn.coverr.co`, `storage.coverr.co`; no non-443 port, no embedded credentials, no CDN-only redirect hosts at save time), adds default attribution `Video by {author} on Coverr` if empty (Coverr search clips already carry `Videos by Coverr`), stores cleaned clips as JSON, builds a deduplicated attribution summary (`attribution (source URL)` joined by ` | `), and inserts a `draft` project at 0% progress.

**Response.** OpenAPI responses: `201` VideoProjectResponse; `422` HTTPValidationError. `201 VideoProjectResponse` (id, links, title, script, aspect/transition, selected clips, draft status, progress, attribution, error, audio, timestamps).

**Errors.** `404` referenced content/audio not owned or missing; `400` invalid clip URL host/scheme/port/credentials; `422` schema validation; `401`.

**Frontend mapping.** `VideoProducerStudio` `persistProject()` creates a project on the first **Create Project Draft** click, audio generation/selection, or **Generate Final Video** action. Selecting clips alone only auto-saves when a project is already active; opening a prefill from a Studio `contentId` does not create a row.

**Notes.** No stock clip is downloaded at creation time. Clip download hosts are restricted initially to `coverr.com`.

### 9.16.4 API-67 — GET `/api/v1/video-studio/projects/{project_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Fetch one owned video project with status, progress, audio, and output metadata.

**Request.** Path `project_id` (integer).

| Parameter | In | Required | Type |
|---|---|---|---|
| `project_id` | path | Yes | `integer` |

**Behavior and side effects.** Loads the project with its audio relation and serializes it, including derived `output_ready`.

**Response.** OpenAPI responses: `200` VideoProjectResponse; `422` HTTPValidationError. `200 VideoProjectResponse`.

**Errors.** `404` not owned/missing; `401`.

**Frontend mapping.** `VideoProducerStudio` polls this endpoint every 1.2 seconds while status is queued, downloading_clips, or rendering.

**Notes.** No rate limit. Polling is cleared when the status leaves the active render states.

### 9.16.5 API-68 — PATCH `/api/v1/video-studio/projects/{project_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Request schema:** `UpdateVideoProjectRequest` (`application/json`).

**Purpose.** Update project fields, references, audio attachment, or selected clips.

**Request.** Path `project_id`; JSON body `UpdateVideoProjectRequest`: optional `title`, `content_item_id`, `audio_id`, `clear_audio` (default false), `script_text`, `aspect_ratio`, `transition_style`, `selected_clips` (up to 15).

| Parameter | In | Required | Type |
|---|---|---|---|
| `project_id` | path | Yes | `integer` |

| Body field | Type | Required | Constraints / default |
|---|---|---|---|
| `title` | `string | null` | No | — |
| `content_item_id` | `integer | null` | No | — |
| `audio_id` | `integer | null` | No | — |
| `clear_audio` | `boolean` | No | default `false` |
| `script_text` | `string | null` | No | — |
| `aspect_ratio` | `string | null` | No | — |
| `transition_style` | `string | null` | No | — |
| `selected_clips` | `array<StockVideoClipItem> | null` | No | — |

**Behavior and side effects.** Rejects edits with `409` while the project is queued/downloading/rendering. Verifies referenced content/audio ownership. If `clear_audio` is true, sets `audio_id=None`; otherwise a provided `audio_id` is applied. Selected clips are validated and attribution summary rebuilt; commits.

**Response.** OpenAPI responses: `200` VideoProjectResponse; `422` HTTPValidationError. `200 VideoProjectResponse`.

**Errors.** `404` project not owned/missing or referenced resource missing; `409` render in progress; `400` invalid clip URL; `422` validation; `401`.

**Frontend mapping.** `VideoProducerStudio` `persistProject()` on project switch/save, audio ready, clip add/remove/reorder/replace when a project is active, and before render; sends `clear_audio` based on whether audio is null.

**Notes.** Note the schema cannot set `content_item_id` or `audio_id` to null without `clear_audio` (for audio). `selected_clips` replaces the full ordered list.

### 9.16.6 API-69 — POST `/api/v1/video-studio/projects/{project_id}/render`

**Auth:** JWT required. **Rate limit:** Rate-limited (bucket `media_render`, 30/min default (RATE_LIMIT_AI_PER_MINUTE)).

**Purpose.** Start background assembly of narration + stock clips into a final MP4.

**Request.** Path `project_id`; no body.

| Parameter | In | Required | Type |
|---|---|---|---|
| `project_id` | path | Yes | `integer` |

**Behavior and side effects.** Rate-limited (bucket `media_render`, uses `RATE_LIMIT_AI_PER_MINUTE`, 30/min default). Preconditions: owned project (`404`); not already active (`409`); FFmpeg available (`422`); attached audio exists, is ready, and its file exists (`400`); at least one selected clip (`400`). Sets status `queued`, progress 5, clears prior error, rebuilds attribution, commits, creates an asyncio background task with a new DB session factory, and returns `202` with the queued project.

**Response.** OpenAPI responses: `202` VideoProjectResponse; `422` HTTPValidationError. `202 VideoProjectResponse` in `queued` state; progress is then read via GET polling.

**Errors.** `404` project not owned/missing; `409` already rendering; `422` FFmpeg missing; `400` missing/unready audio or no clips; `429` own limiter; `401`.

**Frontend mapping.** `VideoProducerStudio` **Generate Final Video**; first persists the project, then starts render and polls until completed or failed.

**Notes.** The background task downloads each Coverr clip safely: initial hosts `coverr.co`, `cdn.coverr.co`, `storage.coverr.co`; redirect hops (up to four) allow those suffixes plus `storage.googleapis.com` and `storage.cloud.google.com`; every hop checks HTTPS/port/credentials and resolves DNS, rejecting private/loopback/link-local/multicast/reserved/unspecified IPs (a DNS failure returns a 502-coded stock error); content-type must be `video/*` or `application/octet-stream`; body/Content-Length is capped at `MAX_STOCK_CLIP_MB` (80 MB). After a successful download the provider sends a non-fatal Coverr download telemetry PATCH to `/videos/{external_id}/stats/downloads` (5 s timeout; errors ignored). Duplicate URLs are downloaded once per render. Each clip is probed with ffprobe and must contain a valid video stream; missing duration falls back to saved clip duration (or 5 s). The timeline plan trims clips proportionally (water-filling) when total footage covers narration, reduces or disables 0.5-second crossfades when segments are too short, or loops clips in order when footage is shorter. FFmpeg scales/crops every segment to the target aspect, sets 30 fps, uses xfade (fade) only when fade duration > 0 else concat, encodes libx264 veryfast CRF 22 + AAC 192k 44.1 kHz, and writes `project_{uuid}.mp4` via a temporary dot-file with a 240-second timeout. Progress callbacks mark downloading 15–<50%, rendering 60%, completed 100%; success records `usage_records` (`video_assembly`, units 1) and removes any older output file. Failures mark the project `failed` at 0% with selections preserved; a background download/validation failure message is stored in `error_message`. Tasks run in the backend process with per-project asyncio locks; a restart interrupts active renders, and there is no external job queue or cancel endpoint.

### 9.16.7 API-70 — GET `/api/v1/video-studio/projects/{project_id}/file`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Stream the final assembled MP4 or download it as an attachment.

**Request.** Path `project_id`; optional query `download` (default false).

| Parameter | In | Required | Type |
|---|---|---|---|
| `project_id` | path | Yes | `integer` |
| `download` | query | No | `boolean` |

**Behavior and side effects.** Checks ownership and that status is `completed` with an output path; checks file exists; returns `FileResponse` as `video/mp4` with a sanitized title-based filename and disposition `inline`/`attachment`.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200` MP4 binary stream.

**Errors.** `404` project not owned/missing or output file missing; `409` project not completed; `401`.

**Frontend mapping.** `VideoProducerStudio` loads the final preview with `fetchAuthorizedBlobUrl(".../file")` and downloads with `downloadAuthorizedFile(".../file?download=true", safeName)`.

**Notes.** Not rate-limited. Output file path is never returned in JSON.

### 9.16.8 API-71 — DELETE `/api/v1/video-studio/projects/{project_id}`

**Auth:** JWT required. **Rate limit:** Not rate-limited.

**Purpose.** Delete a video project and its output MP4.

**Request.** Path `project_id` (integer).

| Parameter | In | Required | Type |
|---|---|---|---|
| `project_id` | path | Yes | `integer` |

**Behavior and side effects.** Rejects with `409` while a render is active; otherwise deletes the project row, commits, and removes the assembled output file if it exists inside the export directory.

**Response.** OpenAPI responses: `200` Successful Response; `422` HTTPValidationError. `200 {deleted: true, id: project_id}`.

**Errors.** `404` not owned/missing; `409` active render; `401`.

**Frontend mapping.** No delete button in the current Video Producer UI; available to API clients.

**Notes.** Deleting a project does not delete generated narration audio or source stock clips (stock clips were temporary and already removed).

## 9.17 API reference verification notes

- **Count.** 71 operations match the live FastAPI route table and `facts.json` extracted from the current working tree (post-commit `1255401`, with Coverr backend/frontend changes; the earlier 53-route snapshot predated the audio, stock-video, and video-production work). The 16 rate-limited routes match the `dependencies=[Depends(...)]` declarations in source; logout is not limited.
- **Second-pass corrections.** Source re-check found that `POST /content/{id}/regenerate-section` falls back only when the Gemini key is missing (configured failures raise), that clip time clamping occurs in `VideoIntelligenceAgent` rather than the analyze route, that `GET /calendar` entries are filtered only by an upper bound in the UI, and that Axios uses the relative base `/api/v1` with Vite/nginx proxies. This chapter and the affected chapters/diagrams reflect the corrected behavior.
- **Legacy naming.** `generation_source` still documents `groq_llm` as a default/comment, but active general text generation uses Gemini and writes `gemini_llm`, `offline_structural_preview`, or `manual`; demo seeds use `manual`.
- **Unverified live behavior.** Real Gemini, Groq, Hindsight, and FFmpeg calls were not exercised during documentation because credentials, services, or binaries were absent. Request/response shapes are verified from code and the existing mocked tests, not from live external responses.

- **Media-production additions (second pass).** 18 routes added by the media commits are documented: 7 audio narration routes, 3 Coverr stock-video routes, and 8 video-production routes. Background render uses an in-process asyncio task, not a worker queue. Edge TTS and Coverr live calls were not executed during documentation; tests mock them. Earlier docs referring to Pexels/Pixabay stock media are superseded by the current Coverr working tree.

# 10. Setup, Configuration, and Execution Order

This chapter explains how to configure and run CreatorOS AI locally and with Docker Compose. It follows the actual settings, Dockerfiles, Compose file, npm scripts, and README commands inspected in the repository. It does not include any real credential values.

## 10.1 Prerequisites

| Requirement | Needed for | Verified detail |
|---|---|---|
| Python 3.11+ | Backend | Docker image uses `python:3.11-slim`; requirements use modern typing syntax. A local venv was used for tests during documentation. |
| Node.js 22 and npm | Frontend | `frontend/Dockerfile` uses `node:22-alpine`. `package-lock.json` is present, so `npm ci` works in the image. |
| Docker Desktop / Docker Engine with Compose | Full stack with PostgreSQL and Hindsight | Docker was **not running** on the documentation host, so the Compose stack could not be started or verified here. |
| FFmpeg / ffprobe | Local audio extraction, transcription prep, duration probing, clip export, narration duration probing, and final video assembly | The backend Docker image installs `ffmpeg`. FFmpeg was **not on PATH** on the documentation host, so these media operations were not exercised live. |
| Git Bash or a POSIX shell | Commands in this chapter | Commands are shown for Bash; activate scripts for Windows and macOS/Linux are listed separately. |
| Google Chrome | Headless diagram/PDF generation used to build this document | Not required to run CreatorOS itself. |
| Gemini API key | Real AI agent output and section regeneration | Optional for the app to start; preview fallback works without it. |
| Groq API key | Automatic Whisper transcription of uploaded audio | Optional; transcript import works without it. |
| Hindsight server | Persistent semantic memory | Optional; the Compose stack includes a Hindsight service; the app degrades to local fallback facts if unavailable. |
| Outbound internet access to Microsoft Edge TTS | Audio narration (Edge TTS) | No API key is needed, but synthesis and voice listing call Microsoft's online speech service. Not exercised live here. |
| Coverr API key (`COVERR_API_KEY`) | Stock video search | Optional for the app to start; without it search returns `503` and the Video Producer cannot add Coverr clips. Not exercised live here. |

## 10.2 Environment variables

Backend settings load from `backend/.env` first and then the repository-root `.env` (process environment variables override both). The file uses `extra="ignore"`, so keys not declared in `Settings` are silently ignored. Frontend variables are read by Vite from `.env` files inside `frontend/` (or from build arguments) and must start with `VITE_`.

### 10.2.1 Backend settings read by the application

| Variable | Default in code | Purpose |
|---|---|---|
| `APP_NAME` | `CreatorOS AI` | Application title used in FastAPI docs/logs. |
| `ENVIRONMENT` | `development` | Set `production` in Compose. Enables the strong-secret check. |
| `BACKEND_HOST` / `BACKEND_PORT` | `0.0.0.0` / `8000` | Documented server binding settings; Uvicorn is started explicitly on port 8000 in the Docker command. |
| `CORS_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | Comma-separated browser origins allowed by CORS middleware. Compose overrides with ports 5173 and 3000. |
| `JWT_SECRET_KEY` | dev-only placeholder | HS256 signing secret. Production requires at least 32 characters and a non-default value. **Set this in Compose.** |
| `JWT_ALGORITHM` | `HS256` | JWT signing algorithm. |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `1440` | Token lifetime (24 hours). |
| `DATABASE_URL` | SQLite file `backend/creatoros_local.db` | SQLAlchemy URL. Compose sets `postgresql+psycopg://...@postgres:5432/...`. |
| `GEMINI_API_KEY` | empty | Google Gemini key. Missing key disables real generation unless fallback is allowed. |
| `GEMINI_MODEL` | `gemini-3.1-flash-lite` | Model name checked against `models.list()` and used for structured generation. |
| `GEMINI_TIMEOUT_SECONDS` / `GEMINI_MAX_RETRIES` | `45.0` / `2` | Gemini call timeout and retry count. |
| `GROQ_API_KEY` | empty | Groq key for Whisper transcription. |
| `GROQ_MODEL` | `openai/gpt-oss-120b` | Checked by `/memory/groq-status`; not used for Whisper. |
| `GROQ_WHISPER_MODEL` | `whisper-large-v3-turbo` | Whisper model used by video upload transcription. |
| `GROQ_TIMEOUT_SECONDS` / `GROQ_MAX_RETRIES` | `45.0` / `2` | Groq call timeout and retry count. |
| `HINDSIGHT_API_URL` | `http://localhost:8888` | Hindsight server URL. Compose sets `http://hindsight:8888`. |
| `HINDSIGHT_API_KEY` | empty | Hindsight API key, sent when configured. |
| `HINDSIGHT_BANK_ID_PREFIX` | `creatoros` | Prefix for `{prefix}_user_{id}` bank IDs. |
| `HINDSIGHT_TIMEOUT_SECONDS` | `20.0` | Timeout for Hindsight requests. |
| `MAX_UPLOAD_MB` | `100` | Maximum upload size in megabytes. nginx also allows up to 100 MB. |
| `UPLOAD_DIR` | `backend/uploads` | Directory for uploaded media. Compose mounts `/app/uploads`. |
| `CLIP_EXPORT_DIR` | `backend/processed_clips` | Directory for exported clips. Compose mounts `/app/processed_clips`. |
| `FFMPEG_PATH` | `ffmpeg` | FFmpeg executable name or path checked and invoked by the video service. On Windows, if not found, the dashboard resolver also looks in the WinGet `Gyan.FFmpeg*` package folder. |
| `FFPROBE_PATH` | `ffprobe` | ffprobe executable name or path; if not found, its sibling next to the resolved FFmpeg binary is used. |
| `AUDIO_EXPORT_DIR` | `backend/processed_clips/audio` | Directory for generated Edge TTS MP3 files; Compose sets `/app/processed_clips/audio`. |
| `VIDEO_EXPORT_DIR` | `backend/processed_clips/assembled` | Directory for assembled final MP4 files; Compose sets `/app/processed_clips/assembled`. |
| `EDGE_TTS_DEFAULT_VOICE` | `en-US-AriaNeural` | Declared in settings and passed by Compose, but current voice listing and synthesis code do not read it; the frontend defaults to `en-US-AriaNeural`. |
| `EDGE_TTS_MAX_CHARS` | `15000` | Maximum narration text length accepted by the TTS service. |
| `EDGE_TTS_TIMEOUT_SECONDS` | `45.0` | Timeout for Edge TTS voice listing and synthesis. |
| `COVERR_API_KEY` | empty | Coverr Stock Videos API key, sent in the `x-api-key` header. Missing key makes stock search return `503` with an explicit message. Compose passes it through. |
| `COVERR_API_BASE_URL` | `https://api.coverr.co` | Coverr API base URL; the client calls `/videos` and `/videos/{id}/stats/downloads`. |
| `COVERR_TIMEOUT_SECONDS` | `20.0` | Coverr API request timeout. |
| `COVERR_CACHE_TTL_SECONDS` | `3600` | Search-result cache TTL (minimum 60 seconds; up to 200 cache entries per backend process). |
| `MAX_STOCK_CLIP_MB` | `80` | Maximum size for a downloaded stock clip. |
| `RATE_LIMIT_AUTH_PER_MINUTE` / `RATE_LIMIT_AI_PER_MINUTE` / `RATE_LIMIT_MEDIA_PER_MINUTE` | `30` / `30` / `60` | Limits for auth/demo, AI/render, and media (TTS/stock) buckets (sliding 60-second window). |

### 10.2.2 Frontend setting

| Variable | Default | Purpose |
|---|---|---|
| `VITE_API_BASE_URL` | `/api/v1` when unset | Axios and video download base URL. With the default, Vite's dev proxy and nginx's `/api/` proxy forward requests to the backend. Set only when the API is served from a different base. |

### 10.2.3 Names in `.env.example` not used by current code

After commit `5ecfd74`, the media names previously listed as unused (`AUDIO_EXPORT_DIR`, `VIDEO_EXPORT_DIR`, `FFPROBE_PATH`, `EDGE_TTS_DEFAULT_VOICE`, `EDGE_TTS_MAX_CHARS`, `COVERR_API_KEY`, `MAX_STOCK_CLIP_MB`) are declared in `Settings`, and `requirements.txt` now includes `edge-tts`, which the audio routes use. `EDGE_TTS_DEFAULT_VOICE` is the only declared name that current runtime code does not actually read; it has no effect beyond the frontend's matching hard-coded default. The variables `COVERR_API_BASE_URL`, `COVERR_TIMEOUT_SECONDS`, `COVERR_CACHE_TTL_SECONDS`, `EDGE_TTS_TIMEOUT_SECONDS`, and `RATE_LIMIT_MEDIA_PER_MINUTE` exist in `Settings` with defaults but are not listed in `.env.example` or passed by Compose. `VITE_API_BASE_URL` is frontend-only and not read by backend settings.

### 10.2.4 Compose-specific variables

`docker-compose.yml` interpolates `POSTGRES_USER`, `POSTGRES_PASSWORD`, and `POSTGRES_DB` (with demo fallbacks `creatoros`, `creatoros_pass`, `creatoros`), plus `JWT_SECRET_KEY`, `GEMINI_API_KEY`, `GEMINI_MODEL`, `GROQ_API_KEY`, `GROQ_MODEL`, `GROQ_WHISPER_MODEL`, `HINDSIGHT_API_KEY`, `HINDSIGHT_BANK_ID_PREFIX`, `COVERR_API_KEY`, and `EDGE_TTS_DEFAULT_VOICE`. For the backend service it also hard-codes `AUDIO_EXPORT_DIR=/app/processed_clips/audio` and `VIDEO_EXPORT_DIR=/app/processed_clips/assembled`; it does not pass `MAX_STOCK_CLIP_MB`, `FFMPEG_PATH`, `FFPROBE_PATH`, Coverr base URL/timeout/cache, Edge TTS timeout, or media rate limit (all use code defaults). Put root values in a root `.env` file. Because the backend container runs with `ENVIRONMENT=production`, a missing or weak `JWT_SECRET_KEY` makes the backend fail at startup by design. Use a random value of at least 32 characters.

**Credential handling.** Never commit `.env` files or paste real keys into logs, screenshots, or documentation. The repository has no `.dockerignore`; `COPY . .` in the backend image can copy a `backend/.env` file into the image layer if one exists. Prefer a root `.env` and keep credentials out of the build context.

## 10.3 Local development setup

Run these steps from the repository root in Bash. Use a separate terminal for backend and frontend.

### 10.3.1 Step 1 — create and configure the environment file

```bash
cp .env.example .env
```

Edit `.env` and set at least a strong `JWT_SECRET_KEY` (32+ characters). Set `GEMINI_API_KEY` for real generation, `GROQ_API_KEY` for Whisper, `HINDSIGHT_API_URL`/`HINDSIGHT_API_KEY` for persistent memory, and `COVERR_API_KEY` for stock video search. Edge TTS narration uses Microsoft's online service without a key but needs outbound internet access. For SQLite local development, leave `DATABASE_URL` unset or set `DATABASE_URL=sqlite:///./creatoros_local.db`. Do not commit `.env`.

### 10.3.2 Step 2 — start the backend

```bash
cd backend
python -m venv .venv
source .venv/Scripts/activate        # Windows Git Bash
# source .venv/bin/activate          # macOS / Linux
pip install -r requirements.txt
cp ../.env .env                      # optional: backend/.env takes precedence; root .env also works
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

On Windows PowerShell/CMD, the virtualenv activation is `.venv\Scripts\activate` and README shows `.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000`. `alembic upgrade head` applies the three migrations (`4fa6bb0bdfd2` initial schema, `9c1f2a7b3d4e` revoked tokens, and `b4d2e8a1c7f0` audio and video projects). If the database is fresh and you prefer, the FastAPI lifespan also calls `Base.metadata.create_all()`; however, `create_all` does not alter existing tables, so use Alembic for schema changes. The backend settings loader checks `backend/.env` first and then the repository-root `.env`.

Expected startup log: `CreatorOS AI backend initialized (development)`. The lifespan creates `uploads/`, `processed_clips/`, `processed_clips/audio`, and `processed_clips/assembled`, and seeds the three plans.

Verify the API:

```bash
curl -s http://localhost:8000/api/v1/health
```

Expected: JSON with `database_connected: true`, `status: "ok"`, model/integration flags, `ffmpeg_available` matching whether FFmpeg is on PATH, `edge_tts_available: true` (a static flag), and `coverr_configured` matching whether `COVERR_API_KEY` is non-empty. Swagger UI is at `http://localhost:8000/docs`; OpenAPI JSON at `http://localhost:8000/openapi.json`.

### 10.3.3 Step 3 — start the frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Vite proxies `/api` to `http://localhost:8000`, and Axios uses the relative base `/api/v1`, so no frontend environment variable is required. Do not open the built `index.html` from the filesystem; use the dev server or nginx.

### 10.3.4 Step 4 — optional services for local development

The app starts without Gemini, Groq, Hindsight, FFmpeg, or a Coverr key:

- **Gemini:** add `GEMINI_API_KEY` to `.env` and restart the backend. Check `GET /api/v1/memory/gemini-status`. Without a key, agent endpoints return `503` unless `allow_preview_fallback=true`.
- **Groq Whisper:** add `GROQ_API_KEY`; upload transcription then works if FFmpeg is available. Without FFmpeg or key, use transcript import.
- **Hindsight:** start a compatible Hindsight server (the Compose service is the repository-provided option) and set `HINDSIGHT_API_URL`. The app works without it using local fallback memory.
- **FFmpeg:** install FFmpeg and ensure `ffmpeg` and `ffprobe` are on PATH, or set `FFMPEG_PATH`/`FFPROBE_PATH` to the executables. The backend Docker image already includes them. FFmpeg is needed for video audio extraction, clip export, narration duration probing fallback, and final MP4 assembly.
- **Coverr stock video:** add `COVERR_API_KEY` to `.env` and restart the backend. Check `GET /api/v1/stock-videos/capabilities` or the Video Producer capability banner. Without the key, search returns `503`.
- **Edge TTS narration:** no API key is required, but the backend host must reach Microsoft's Edge TTS service. If voice listing or synthesis fails with `502`/`503`/`504`, check outbound connectivity/proxy settings.

## 10.4 Docker Compose setup

Run from the repository root:

```bash
# create/edit .env with POSTGRES_PASSWORD, JWT_SECRET_KEY, GEMINI_API_KEY, GROQ_API_KEY,
# HINDSIGHT_API_KEY, COVERR_API_KEY, and optional model/voice overrides
docker compose up --build
```

Startup order inside Compose:

1. `postgres` starts with `pgvector/pgvector:pg18`, a named volume `pg_data`, and a healthcheck (`pg_isready`).
2. `hindsight` waits for Postgres to be healthy, then starts with its own internal schema `hindsight`, using `GEMINI_API_KEY`/`GEMINI_MODEL` as its LLM configuration.
3. `backend` waits for Postgres to be healthy, builds `backend/` (installing FFmpeg and Python requirements), runs `alembic upgrade head`, and starts Uvicorn on port 8000. It does not wait for Hindsight. Compose passes `COVERR_API_KEY` and sets the audio/video export directories under the shared `clip_data` volume (`/app/processed_clips`).
4. `frontend` builds the SPA with Node 22, then serves it with nginx and proxies `/api/` to `backend:8000`.

| Service | URL from host | Notes |
|---|---|---|
| Frontend | `http://127.0.0.1:3000` | nginx published only on loopback; SPA fallback to `index.html` |
| Backend API / docs | `http://localhost:8000/api/v1`, `http://localhost:8000/docs` | Published as `8000:8000` on all host interfaces |
| PostgreSQL | `localhost:5432` | Published as `5432:5432` on all host interfaces |
| Hindsight | `http://127.0.0.1:8888` (API), `127.0.0.1:9999` | Bound to loopback only |

First check: open the frontend, click **Launch Live Hackathon Demo Account**, and confirm the dashboard loads. Root `.env` values are read by Compose; `ENVIRONMENT=production` is forced inside the backend container, so a weak or empty `JWT_SECRET_KEY` causes an intentional startup failure.

**Data persistence and removal.** `docker compose down` stops containers and keeps the named volumes (`pg_data`, `upload_data`, `clip_data`). `docker compose down -v` also deletes those volumes (database, uploads, exported clips, narration MP3s, and assembled videos). That is destructive; use it only when a clean slate is intended. Hindsight's data lives in the same Postgres instance.

**Not verified here.** The Compose stack could not be started because Docker was unavailable on the documentation host. The service wiring above comes from `docker-compose.yml`, both Dockerfiles, `nginx.conf`, and `vite.config.ts`; it was not observed running.

## 10.5 Correct execution order for a first-time use

![Startup sequence](diagrams/d11_startup_sequence.png)

*Figure 10-1. Startup order from configuration to a running frontend. Diagram source: Appendix A, D11.*

Follow this order for a manual full-stack setup:

1. Install Python, Node, and (for Docker) Docker Compose.
2. Create `.env` with a strong JWT secret and any optional AI/service keys.
3. Start PostgreSQL (Compose) or use SQLite locally.
4. Apply migrations with `alembic upgrade head` (automatic inside the backend container).
5. Start the FastAPI backend; wait for startup log, plan seeding, and `/health` success.
6. Start Hindsight (optional; if started after the backend, refresh status on the Memory page).
7. Start Vite (or nginx via Compose).
8. Open the frontend, sign in/register, or launch the demo workspace.
9. Complete onboarding before using agents for real work.
10. Optionally configure Gemini, Groq, Coverr, and FFmpeg, then verify capabilities.

At runtime, the typical creator sequence is: register/demo → onboarding → discover ideas → generate content → edit/approve → give feedback → reuse from Library → schedule internally → optionally generate narration and assemble a stock-footage video in the AI Video Producer → optionally upload/import video and analyze/edit/export clips in Repurpose Video → log real metrics → run Performance Learning.

## 10.6 Run tests and build checks

These commands were executed during this documentation project:

```bash
# Backend (from backend/ with its virtualenv active)
pytest -q
# On Windows Git Bash, the verified form was:
# .venv/Scripts/pytest.exe -q

# Frontend (from frontend/)
npm test
npm run build
```

**Observed results during documentation:** at the earlier `5ecfd74` code state, backend `pytest -q` → **20 passed** (64.49s); at the final current working-tree state, backend `pytest -q` → **29 passed** (82.39s), frontend `npm test` → **3 test files, 7 tests passed**; `npm run build` → succeeded with a Vite warning that some chunks exceed 500 kB. Tests use dependency overrides and mocks for external services; they do not prove live Gemini, Groq, Hindsight, Edge TTS, Coverr, or real FFmpeg export/assembly behavior. Docker Compose and FFmpeg operations were not run on the documentation host.

## 10.7 Quick command reference

| Task | Command | Where |
|---|---|---|
| Install backend dependencies | `pip install -r requirements.txt` | `backend/` |
| Apply migrations | `alembic upgrade head` | `backend/` |
| Run backend dev server | `uvicorn app.main:app --reload --port 8000` | `backend/` |
| Run backend tests | `pytest -q` | `backend/` |
| Install frontend dependencies | `npm install` (or `npm ci`) | `frontend/` |
| Run frontend dev server | `npm run dev` | `frontend/` |
| Build frontend | `npm run build` | `frontend/` |
| Run frontend tests | `npm test` | `frontend/` |
| Preview production build | `npm run preview` | `frontend/` |
| Start full stack | `docker compose up --build` | repository root |
| Stop without deleting data | `docker compose down` | repository root |
| Stop and delete volumes | `docker compose down -v` | repository root |
| Health check | `curl -s http://localhost:8000/api/v1/health` | any shell |
| API docs | open `http://localhost:8000/docs` | browser |

## 10.8 Configuration failure notes

- **Backend exits at import time in production mode** when `JWT_SECRET_KEY` is missing, under 32 characters, or a known weak default. Set a strong secret in the Compose environment or root `.env`.
- **Frontend requests return 404 or CORS errors:** confirm the Vite/nginx proxy is active and the backend is running on port 8000. If using a separate API origin via `VITE_API_BASE_URL`, add that origin to `CORS_ORIGINS` and the nginx CSP `connect-src`.
- **`413` upload:** file exceeds `MAX_UPLOAD_MB` (100 MB default) or nginx's `client_max_body_size`. Both must be large enough.
- **`alembic` cannot find the database:** confirm `DATABASE_URL` uses a supported driver. Compose uses `postgresql+psycopg://`, and `psycopg[binary]` is in requirements.
- **Stock search returns `503`:** `COVERR_API_KEY` is missing in the backend environment (Compose reads it from the root `.env`). Add the key and restart. `502` can mean Coverr rejected the key or returned an upstream error; `429` means Coverr or the local media limiter rejected the request; `504` is a Coverr timeout; `400` can mean Coverr rejected the search parameters or the provider name is unknown.
- **Narration generation fails with `502`/`504`:** Edge TTS is an online service with no local key; check backend outbound internet access. An invalid voice or rate returns `400`, and empty text returns `400`.
- **Final video render returns `422`:** FFmpeg is not available to the backend; install FFmpeg or use the Docker image. A `400` on render means audio is missing/not ready or no clips are selected.
- **Generated `.env` files inside Docker images:** because no `.dockerignore` exists, `backend/.env` would be copied by `COPY . .`. Keep secrets only in a root `.env` used for interpolation, or add a `.dockerignore`.
- **Port conflicts:** host ports 3000 (frontend), 8000 (backend), 5432 (Postgres), and loopback ports 8888/9999 (Hindsight) must be free. Change host mappings in Compose if needed, not just container settings.

<!-- END-SETUP -->

# 11. Error Handling, Failure Modes, and Troubleshooting

This chapter explains how CreatorOS reports errors, what each status code means in this codebase, what happens to saved data when a call fails, and how to diagnose common setup and runtime problems. It follows the route handlers, exception classes, frontend `extractApiError`, and the service code as inspected in the current working tree.

## 11.1 Error-handling architecture

| Layer | Mechanism | What the user sees |
|---|---|---|
| Request validation | FastAPI / Pydantic v2 validates path, query, and JSON body. Invalid types, missing fields, wrong enum values, or pattern mismatches return `422` with FastAPI's `detail` array. | Frontend `extractApiError` turns validation arrays into readable messages or a toast. |
| Route checks | Routes raise `HTTPException(status_code=..., detail="...")` for ownership (`404`), active-render conflicts (`409`), missing configuration/preconditions (`503`, `422`, `400`), and rate limits (`429`). | Toast, inline error panel, or form alert, depending on the page. |
| LLM client errors | `GeminiServiceError` and Groq client exceptions have typed `status_code` values (`401`, `404`, `429`, `502`, `503`, `504`). Routes either map the status or surface a generic message. | Error banner/toast; some routes still return `200` with explicit fallback labels. |
| Background video render | The render route returns `202` before work completes. Later failures update `video_projects.status="failed"` and `error_message`; the frontend sees the failure on its next poll and shows a toast. | Error toast/message while selections remain for retry. |
| Unhandled exceptions | `main.py` registers a global `Exception` handler that logs the exception type and traceback for operators and returns `500 {"detail": "An internal server error occurred. Check server logs for details."}`. | Generic error text; no stack trace or secret in the response. |
| Frontend request errors | `extractApiError(err, fallback)` reads Axios error responses and normalizes strings, arrays, or `detail` objects; network failures use the fallback text. | Toast message or inline alert. |
| Missing optional integrations | Hindsight/Gemini/Groq/FFmpeg/Coverr availability is checked or caught; some features use labelled preview fallback or keyword fallback, or return explicit `503`/`422`. | Capability banner, offline badge, or explicit configuration message. |

**Important:** A failed HTTP request does not always mean nothing changed. `AgentRun` and `AgentMessage` rows commit step by step, upload rows can be created before transcription fails, and video assembly commits `queued` before returning `202`. Check the relevant list or trace before retrying.

## 11.2 Status codes used by CreatorOS

| Status | Typical meaning in this project | Examples |
|---|---|---|
| `200` | Success, sometimes with truthful failure flags | Memory operations with `hindsight_synced=false`; demo reset/fallback notes; health `status="degraded"`; download/preview files. |
| `201` | Resource created | Register, upload, transcript import, content generation, idea generation, generated audio, video project. |
| `202` | Background work accepted | `POST /video-studio/projects/{id}/render`. Work is not finished yet. |
| `400` | Logical or parameter error detected by route/service | Empty audio text, invalid TTS voice/rate/pitch, empty scene script, invalid clip URL/host/provider, missing/unready audio for render, no clips for render, Coverr rejecting parameters. |
| `401` | Missing/invalid/revoked token or invalid service key mapped from an LLM client | Protected route without a valid Bearer token; invalid Gemini key on some routes. |
| `403` | Authenticated but not allowed | Non-demo caller trying `POST /demo/reset`; calendar guard for unsupported external publication state. |
| `404` | Resource missing or not owned | Cross-user IDs on content, memory, audio, projects, or video; missing file on disk for download endpoints; missing content item for scene extraction. |
| `409` | State conflict | Duplicate email; unfinished audio/video download; editing/deleting/rendering a project while it is `queued`, `downloading_clips`, or `rendering`. |
| `413` | Upload too large | Multipart upload exceeds `MAX_UPLOAD_MB` while reading chunks. |
| `422` | Schema/request validation failure, or render precondition FFmpeg missing | Invalid request field/type; unsupported media upload validation; FFmpeg unavailable when starting a render; Edge TTS returned no audio for the text/voice. |
| `429` | Rate limit reached | Local in-memory limiter for selected routes, or Coverr API rate limit mapped from upstream `429` (`Retry-After` may be included in the message). |
| `500` | Unexpected server error | Unhandled exception caught by the global handler; response is generic. Check server logs. |
| `502` | Upstream service error | Gemini/Groq failures, Coverr authentication/upstream/invalid payload, Edge TTS synthesis failure, missing Hindsight upstream behavior in specific tools. |
| `503` | Service not configured/unavailable | Missing Gemini key with fallback off; missing `COVERR_API_KEY`; Coverr connection failure; Edge TTS voice catalog unavailable when no cache exists; Hindsight connection failures for some calls. |
| `504` | Upstream timeout | Gemini, Groq, Coverr, or Edge TTS timeout mapped by the client. |

## 11.3 New media pipeline error behavior

### 11.3.1 Edge TTS narration

| Failure | HTTP result | Data effect | Recovery |
|---|---|---|---|
| Content item not owned/missing | `404` "Referenced script/content item not found." | No audio row or file | Use an owned content item or send `text`. |
| Text empty after fallback composition | `400` | No row/file | Add a hook/body/CTA or explicit text. |
| Text exceeds `EDGE_TTS_MAX_CHARS` (15,000) | Schema `422` if >15,000 at request; service `400` if validation still triggers | No row/file | Shorten text. |
| Invalid voice format or not in available voice catalog | `400` | No row/file | Choose a voice from `GET /audio/voices`. |
| Rate outside `-50%` to `+100%`, or pitch outside `-50Hz` to `+50Hz` | `400` (format mismatch is `422`) | No row/file | Use the UI slider (`-30%` to `+40%`) or valid values. |
| Voice catalog refresh times out/fails but stale cache exists | Request continues with cached voices | No catalog loss | None needed. |
| Voice catalog fails with no cache | `503`/`504` from `/audio/voices` | Panel shows toast; no generate | Check backend outbound internet/proxy and retry. |
| Edge TTS produces no audio (`NoAudioReceived`) | `422` | No row/file | Try different text/voice. |
| Edge TTS upstream failure, empty file, or unexpected error | `502` | Temporary file removed; no row created (generate) or old row/file kept (regenerate) | Retry later. |
| Edge TTS exceeds `EDGE_TTS_TIMEOUT_SECONDS` (45 s) | `504` | Temporary file cleaned | Retry with shorter text. |
| Missing file at preview/download | `409` if status/path not ready; `404` if file missing on disk | `audio_ready=false` at serialization if file missing | Regenerate audio or check `AUDIO_EXPORT_DIR` volume. |
| Rate limit exceeded (`media_tts`, 60/min) | `429` from the local limiter | No new request handled | Wait for the 60-second window. |

Notes:
- `Generate` creates the database row only after successful synthesis and duration probing. `Regenerate` updates the existing row only after synthesis succeeds and deletes the old MP3 only when the new path differs.
- Usage records (`tts_audio`, `tts_audio_regen`) are written only on success.
- Voice-list failures are distinct from synthesis failures; the UI loads `/audio/voices` on mount and shows an error toast if it fails.

### 11.3.2 Coverr stock video and scene extraction

| Failure | HTTP result | Data effect | Recovery |
|---|---|---|---|
| `COVERR_API_KEY` empty | `503` "COVERR_API_KEY is not configured..." | No search call made | Add key to backend env/root `.env` and restart. |
| Unknown provider name in query/body | `400` "Stock video provider ... is not enabled. Active provider: coverr." | No project/clip save | Omit `provider` or use `coverr`. |
| Coverr rejects query/page parameters (400/422) | `400` with truncated body text | No results | Adjust query/filters. |
| Coverr auth failure (401/403) | `502` "Coverr API authentication failed. Verify COVERR_API_KEY in .env." | No results | Replace invalid/revoked key. |
| Coverr rate limit | `429` "Coverr API rate limit exceeded. Retry after ..." | No results | Wait for `Retry-After` or quota reset. |
| Coverr timeout | `504` "Coverr API request timed out." | No results | Retry; check network. |
| Coverr connection/DNS error | `503` "Could not connect to Coverr API." (request details sanitized) | No results | Check backend internet access/DNS. |
| Coverr upstream HTTP error or invalid JSON/schema | `502` | No results | Retry; check Coverr service status. |
| Local `media_stock` limiter | `429` | No search/extraction | Wait 60 seconds. |
| Scene extraction with no script or empty content fields | `400` | No LLM call | Provide `script_text` or non-empty owned content item. |
| Scene extraction with content item missing/not owned | `404` | No LLM call | Use owned content item. |
| Gemini failure during scene extraction | Request still succeeds (`200`) with `extraction_source="keyword_extractor"` | Local keyword queries returned | None needed; optionally fix Gemini for AI scenes. |
| Clip URL not HTTPS/allowed host on project save | `400` with validation message | Project create/update rejected | Use clips returned by Coverr search or allowed Coverr URLs. |
| More than 15 clips in project | Schema `422` | Project create/update rejected | Keep 15 or fewer clips. |

### 11.3.3 AI Video Producer save, render, and download

| Failure | HTTP result | Data effect | Recovery |
|---|---|---|---|
| Project not owned/missing | `404` | None | Use own project ID. |
| Referenced content item or audio not owned/missing | `404` | Create/update rejected | Select own resource or clear the reference. |
| Edit project while active | `409` "Cannot edit project while video rendering is in progress." | Project unchanged | Wait for completion/failure. |
| Render while active | `409` "Video assembly is already running for this project." | Project unchanged | Wait; there is no cancel endpoint. |
| Delete while active | `409` "Cannot delete a project while rendering is active." | Project and output kept | Wait. |
| Render without FFmpeg | `422` "FFmpeg is not installed on this host..." | Project unchanged | Install FFmpeg / use Docker image. |
| Render without attached audio | `400` "Generate and attach an Edge TTS narration audio track before rendering." | Project unchanged | Generate/select audio and save. |
| Attached audio not `ready` or file missing | `400` "Attached narration audio file is missing or not ready." | Project unchanged | Regenerate audio or reattach. |
| Render without selected clips | `400` "Select at least one stock video clip before assembling the final video." | Project unchanged | Add at least one clip. |
| Render request rate limit (`media_render`, 30/min) | `429` | Project unchanged | Wait. |
| Background download fails (DNS/SSRF block, host, HTTP error, content type, size >80 MB, empty download, too many redirects) | Render already returned `202`; project becomes `failed` at 0% | `error_message` describes the failing clip; selections preserved; temp clips cleaned | Try another clip or check network/FFmpeg. |
| Downloaded clip has no valid video stream | Background failure → project `failed` | `error_message`; selections preserved | Choose another clip. |
| Audio duration cannot be determined or FFmpeg assembly fails/non-zero exit | Background failure → project `failed` | Truncated FFmpeg stderr in `error_message` (last 280 chars) | Inspect error message/logs; retry after fixing. |
| Unexpected exception in background task | Background failure → project `failed` at 0% | Generic `Video assembly failed (ExceptionType).` message; traceback in server logs | Check logs. |
| File download before completion | `409` "Final video has not finished assembling yet." | None | Wait for `completed`. |
| Output file missing on disk | `404` "Assembled video file is missing on disk." | `output_ready=false` | Re-render. |
| Backend restarts during render | No HTTP error directly; polling may fail or keep seeing active status | Row can stay `queued`/`downloading_clips`/`rendering`; edit/render/delete blocked with `409` | Operator must correct the row manually; no automatic recovery exists. |
| Delete project after completion | `200 {deleted: true, id}` | Row and final MP4 removed | — |
| Delete generated audio during active render | Audio API does not check render status | Audio row/MP3 removed; project `audio_id` set null by FK; render may fail | Avoid deleting audio during render. |

## 11.4 Other error domains

| Area | Common failures | Practical troubleshooting |
|---|---|---|
| Auth | `401` invalid/expired/revoked token; `409` duplicate email; `422` validation; `429` auth limiter; login generic invalid credentials | Check `Authorization: Bearer` token, expiry (`ACCESS_TOKEN_EXPIRE_MINUTES`, default 1440), logged-in storage, and backend clock. If production startup fails immediately, check `JWT_SECRET_KEY` strength/length (32+). |
| Onboarding/content | `503` missing Gemini key (unless fallback enabled); `404` cross-user IDs; `502/504` upstream; `429`; `400` bad state transitions | Check `/memory/gemini-status`, model name/key, and `allow_preview_fallback` behavior. Failed runs still create `AgentRun` rows. |
| Memory/Hindsight | Hindsight offline often yields `200` with `hindsight_synced=false`; health reports `hindsight_connected=false`; some endpoints return `502/503` | Verify `HINDSIGHT_API_URL` (Compose uses `http://hindsight:8888`), service health, API key; local fallback uses profile/preferences/recent feedback. |
| Uploaded video | `400` extension/MIME/empty; `413` size; `422` analyze without transcript; `409` download before export; FFmpeg unavailable (`422`/failed clip) | Check file type and `MAX_UPLOAD_MB` vs nginx `client_max_body_size` (100m); check FFmpeg/ffprobe availability; Groq key and Whisper model for automatic transcription; otherwise use transcript import. |
| Calendar | `403` blocked fake publication transition; `404` own item missing; `422` validation | Use internal lifecycle states only; external publication is not implemented. |
| Database | Startup failure, `500`, `/health` `status="degraded"` | Check `DATABASE_URL`, Postgres health, volume, permissions; for schema changes run `alembic upgrade head`. |
| Docker / proxy | Frontend loads but API errors; `413` at nginx; CORS errors; SSE not used | Check Vite proxy (local) or nginx `/api/` proxy; if using custom `VITE_API_BASE_URL`, add origin to `CORS_ORIGINS` and CSP `connect-src`. |
| Frontend build/tests | Vitest/jsdom failures, TypeScript errors, chunk-size warning | Run `npm test` and `npm run build`; the Vite warning about chunks >500 kB is a warning, not a build failure. |

## 11.5 How to read a failure in the UI

1. **Toast or inline message:** read the text. `extractApiError` prefers backend `detail` messages for strings and validation arrays; otherwise it shows the fallback message.
2. **Browser Network tab:** inspect the failing request URL, status, and response JSON. Confirm the token header on blob/file requests (`fetchAuthorizedBlobUrl`, `downloadAuthorizedFile`).
3. **Backend terminal / container logs:** the logger is `creatoros.*`; secrets and common token patterns are scrubbed. Search for the failing route, exception type, or service logger (`creatoros.stock_video`, `creatoros.video_studio`, etc.).
4. **Database state:** for failed agent or render work, inspect the run or project row; a browser timeout does not prove the server did nothing.
5. **Capabilities endpoint:** `GET /api/v1/video-studio/capabilities`, `GET /api/v1/video/capabilities`, `GET /api/v1/memory/gemini-status`, `GET /api/v1/memory/groq-status`, and `GET /api/v1/health` show configuration and dependency flags. `edge_tts_available` is a static true flag; it does not test live connectivity.

## 11.6 Fast triage checklist

| Symptom | First checks |
|---|---|
| Backend does not start in Docker | `JWT_SECRET_KEY` set and at least 32 chars; Postgres healthy; `alembic upgrade head` succeeds; read `docker compose logs backend`. |
| All API calls fail from browser | Backend running on port 8000; Vite proxy/nginx `/api/` working; CORS origin allowed; token valid. |
| Upload rejected with `413` | File over 100 MB or `client_max_body_size`/`MAX_UPLOAD_MB` smaller than file. |
| Stock search shows "API key required" or returns `503` | `COVERR_API_KEY` non-empty in backend env or root `.env`; restart backend; check `/video-studio/capabilities` (`coverr_configured`). |
| Stock previews show blank cards | Browser blocked Coverr/CDN resources; check nginx CSP `img-src`/`media-src` includes `coverr.co`, `*.coverr.co`, `storage.googleapis.com`, `storage.cloud.google.com`. |
| Render button disabled or returns `422` | No audio or no clips attached; FFmpeg unavailable in `/video-studio/capabilities`; install FFmpeg or use Docker. |
| Render stuck in queued/rendering | Check backend logs; if backend restarted, row may be stale and blocks edits (`409`). No automatic cleanup exists. |
| Narration fails with `502`/`504` | Backend cannot reach Microsoft Edge TTS; check outbound internet/proxy. `400` means invalid text/voice/rate. |
| Hindsight shows offline | Hindsight service not running or URL/key wrong; app continues with local fallback. |
| Performance looks slow | Normal for multi-agent calls; browser Axios timeout is 45 s and may fire before backend finishes. Refresh to see saved state. |

<!-- END-ERRORS -->

# 12. Security Review

This chapter summarizes the security controls that exist in the current code, the residual risks that remain, and the security-relevant behavior of the newer narration, stock-footage, and video-assembly features. It is based on the repository code, `frontend/nginx.conf`, `backend/Dockerfile`, `docker-compose.yml`, and the existing `SECURITY_AUDIT_REPORT.md` (audit date 2026-12-18). It is not a penetration test, and no live external services were attacked or called with real credentials during this documentation task.

![Security layers](diagrams/d12_security_layers.png)

*Figure 12-1. Security controls from browser to database and external services. Diagram source: Appendix A, D12.*

## 12.1 Security model at a glance

| Area | Current control | Evidence / location | Residual risk |
|---|---|---|---|
| Authentication | Email/password with bcrypt (cost 12); HS256 JWT with `sub`, `email`, `jti`, `iat`, `exp`; default 24-hour lifetime | `services/auth_service.py`, `core/security.py`, `core/config.py` | Token stored in `localStorage`; long lifetime; no refresh rotation; no MFA/password reset/email verification. |
| Logout revocation | Logout inserts `jti`/expiry into `revoked_tokens`; `get_current_user` rejects revoked or inactive users; expired rows pruned at logout | `routes/auth.py`, `core/security.py`, `models/user.py` | Database failure during revocation is swallowed, so logout can return success while token remains valid until expiry. Tokens without `jti` would bypass revocation. |
| Authorization | Every user-facing query filters by `user_id == current_user.id`; cross-user IDs usually return `404`; demo reset requires authenticated `is_demo` user (`403` for others) | Route/service code; `routes/demo.py` | No roles, teams, admin, or sharing. Ownership checks must be repeated in every new route; one missing filter would be an IDOR. |
| Secrets in production | Settings validator rejects production `JWT_SECRET_KEY` shorter than 32 characters or matching known weak defaults | `core/config.py` | Root `.env`/Compose must actually supply a strong secret. No secret manager or key rotation. |
| Transport | Local dev and Compose use HTTP; CORS restricted to configured origins | `vite.config.ts`, `docker-compose.yml`, `main.py` | No TLS/HSTS locally. `connect-src` CSP still allows browser connections to `http://localhost:8000` and `http://127.0.0.1:8000`. |
| Rate limiting | In-memory sliding-window limiter (60 s) on 16 routes; auth/demo/AI/render 30/min, TTS/stock 60/min; per-process memory, reset on restart, key is `scope:request.client.host` | `core/rate_limit.py`, route dependencies | Not shared across workers/restarts; behind nginx all clients share the proxy peer address; no account lockout/backoff; many routes (files, project/audio CRUD, logout, upload, memory tools, feedback) are unthrottled. |
| Input validation | Pydantic v2 bounded strings, enums, query limits (e.g., `limit` 1–200/100; search page 1–50, per_page 1–30; project titles 2–255; clips max 15; scene max 8) | Route schemas and query declarations | Validation is not a substitute for authorization; output/URL validation still depends on service code. |
| SQL injection | SQLAlchemy ORM/parameterized queries; no raw SQL string concatenation found | Models, routes, services | Low risk as long as raw SQL is not added later. |
| XSS | React escapes text by default; nginx sends `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`; `server_tokens off` | `frontend/nginx.conf` | CSP allows `style-src 'unsafe-inline'` and Google Fonts; `localStorage` JWT would be exposed by any XSS; no `ErrorBoundary`. |
| File uploads | Extension allowlist, MIME prefix check, UUID stored filename, resolved-path containment, `MAX_UPLOAD_MB` (100 MB), bounded 1 MB read loop returning `413` early | `routes/video.py`, `services/video_service.py`, `nginx.conf` (`client_max_body_size 100m`) | Upload bytes are still accumulated in memory up to the 100 MB limit before writing; no magic-byte signature validation or malware scan. |
| Local file serving | File responses verify ownership and readiness; download filenames sanitized from titles; file paths are not returned in JSON; output deletion checks the path is inside export directories | `routes/audio.py`, `routes/video_studio.py`, `routes/video.py`, `video_assembly_service.py`, `tts_service.py` | Files on disk/volumes are not encrypted by the application; no retention/cleanup for uploads or old clips. |
| External AI/media | Gemini, Groq, Hindsight, Edge TTS, Coverr, and FFmpeg are called only from backend code (the browser loads Coverr preview media under CSP). API keys live in backend env, never in frontend code | Backend services; `frontend/src` | Third-party data processing (scripts, feedback, transcripts, voice text); prompt injection; Coverr/Coverr CDN availability; Edge TTS requires outbound internet. |
| Logging hygiene | `SecretRedactingFilter` scrubs `Bearer ...`, Google `AIza...`, Groq `gsk_...`, Hindsight `hsk_...`, and URL parameters named `api_key`, `key`, or `token`; configured secrets (Gemini, Groq, Hindsight, JWT, Coverr) are replaced with `[REDACTED_SECRET]` in log messages/args | `core/logging_utils.py`, `main.py` | Redaction applies to record message/args; formatted exception tracebacks are not guaranteed to be scrubbed if a secret appears inside an exception string. Do not log raw request bodies/headers. |
| Error responses | Generic `500` message; planned errors use explicit `detail`; Coverr connection errors do not print request URLs containing the key | `main.py`, `services/stock_video_service.py` | Some `detail` strings include upstream error text (for example Coverr 400 body or truncated FFmpeg stderr in project error message); review before exposing to untrusted users. |
| Public health endpoint | `/api/v1/health` is public and shows app name, database dialect/status, Gemini/Groq model names and configured flags, Hindsight URL/status, `ffmpeg_available`, `edge_tts_available: true`, `coverr_configured` | `routes/health.py` | Reveals configuration metadata and internal Hindsight URL to unauthenticated callers. |
| Demo account | Demo credentials are public by design; reset requires the demo user's token and is rate-limited; `GET /demo/info` no longer returns a password | `routes/demo.py`, `services/demo_service.py` | Shared demo workspace can be reset by anyone holding the public demo login; keep real data out of it. |
| Container/infra | nginx binds frontend `3000` and Hindsight `8888`/`9999` to loopback in Compose; backend Docker image installs FFmpeg; nginx proxies `/api/` with 180 s timeouts | `docker-compose.yml`, `Frontend nginx.conf`, `backend/Dockerfile` | Postgres `5432` and backend `8000` are published on all host interfaces; Postgres password defaults to `creatoros_pass` if `POSTGRES_PASSWORD` is unset; backend container runs as root; **no `.dockerignore`**, so `COPY . .` can copy stray local files (including `backend/.env` if present) into the image; Hindsight image tag is floating (`latest`). |

## 12.2 Security controls for the new media pipeline

### 12.2.1 Narration (Edge TTS)

- **Authentication:** every audio route requires a valid JWT via `get_current_user`. `audio_id` lookups filter by `user_id`, and `content_item_id` fallback text reads only an owned content item.
- **Input bounds:** text is limited to `EDGE_TTS_MAX_CHARS` (15,000), voice to 3–120 chars matching a locale-voice pattern and checked against the catalog when available, rate/pitch by regex and numeric range (`-50%` to `+100%`, `-50Hz` to `+50Hz`).
- **Storage safety:** output is written to a temporary dot-file inside `AUDIO_EXPORT_DIR`, checked to remain inside that directory, atomically replaced, and only then linked to a database row. Deletion (`tts_service.delete_audio_file`) only unlinks paths that resolve inside `AUDIO_EXPORT_DIR`.
- **File access:** streaming/download uses `FileResponse` with sanitized attachment filename; server paths are not serialized.
- **Rate limit:** `POST /audio/generate` and `POST /audio/{id}/regenerate` use bucket `media_tts` (60/min default). `GET /audio/voices` and file routes are not rate-limited.
- **Data leaving the system:** narration script text, voice, rate, and pitch are sent to Microsoft's online Edge TTS service. Do not narrate secrets or regulated personal data without reviewing the provider's data handling. No project API key is used for Edge TTS.
- **Rendering/cleanup risk:** deleting an audio row via `DELETE /audio/{id}` is **not** blocked while a video project is rendering; the linked project's `audio_id` becomes null and the MP3 file is removed, which can fail the active render. Deleting audio while a render uses it is an operational hazard, not an authorization bypass.

### 12.2.2 Stock video search and scene extraction (Coverr)

- **Authentication and key handling:** all stock routes require JWT. `COVERR_API_KEY` is read only in backend settings and sent in the `x-api-key` header (not in the URL query string). Connection errors are replaced with a static message so httpx request details are not exposed. The key is included in the logging redactor's configured secret list.
- **Rate limits:** `GET /stock-videos/search` and `POST /stock-videos/extract-scenes` use bucket `media_stock` (60/min). `GET /stock-videos/capabilities` is not rate-limited. Search responses are cached in memory per key digest/query/filters for `COVERR_CACHE_TTL_SECONDS` (1 h default, min 60 s, max 200 entries); the cache key hashes the API key.
- **Scene extraction:** the content item is scoped to the current user. Gemini is called only server-side; failures fall back to local keyword extraction. No tools are executed from model output.
- **Outbound request limits:** Coverr requests use fixed `COVERR_API_BASE_URL`; users can only influence query/filter/sort/page parameters validated by schema. Search supports a modular provider registry, but only `coverr` is registered; other provider names return `400`.
- **Browser content:** the browser displays Coverr/CDN-hosted previews. nginx CSP allows `img-src`/`media-src` from `coverr.co`, `*.coverr.co`, `storage.googleapis.com`, and `storage.cloud.google.com`. Allowing all of `storage.googleapis.com` is broader than the Coverr domains; it permits images/media from any Google Cloud Storage bucket under the app's origin if embedded by app content. No script execution from those origins is allowed (`script-src 'self'`).
- **External data:** search queries and filenames/URLs sent to Coverr reveal creator topic interests; scripts sent to Gemini for scene extraction are third-party processed. The Coverr download telemetry PATCH sends the clip ID to Coverr on successful download (5 s timeout, errors ignored).

### 12.2.3 Clip download and FFmpeg assembly (SSRF and file safety)

The new download path is the main new attack surface because the server fetches user-selected external URLs. Current controls in `validate_external_video_url`, `verify_public_hostname_dns`, and `download_stock_clip_safely`:

1. **Provider and URL scheme:** the clip's `provider` must be an enabled provider (`coverr`); `download_url` must use `https`, have a valid hostname, contain no embedded username/password, and use no port other than `443` (or default).
2. **Host allowlist:** initial hosts are `coverr.co`, `cdn.coverr.co`, and `storage.coverr.co`. On project save and initial download the redirect-host suffixes (`storage.googleapis.com`, `storage.cloud.google.com`) are **not** allowed. During download redirects, up to four hops are followed manually (`follow_redirects=False`); each redirected URL is re-validated with the broader list that adds `storage.googleapis.com` and `storage.cloud.google.com`.
3. **DNS/IP checks:** every hop calls `verify_public_hostname_dns(hostname)` in a worker thread. Literal IP or resolved addresses in private, loopback, link-local, multicast, reserved, or unspecified ranges are rejected. DNS resolution failure raises a stock error.
4. **Content checks and size cap:** responses with status `429` map to a rate-limit error; `>=400` map to a download failure; content type must be empty, `video/*`, or `application/octet-stream`; `Content-Length` and streamed byte count are limited by `MAX_STOCK_CLIP_MB` (80 MB); empty downloads fail. Downloads stream in 256 KB chunks while counting bytes.
5. **Temporary storage:** clips go into a fresh OS temporary directory created per render, named by index and external ID, and the directory is removed when the render context exits. Final outputs use `VIDEO_EXPORT_DIR / project_{uuid}.mp4` with resolved-path containment checks; old output deletion only unlinks files under `VIDEO_EXPORT_DIR`.
6. **Subprocess safety:** FFmpeg and ffprobe run via argument lists (`subprocess.run`/`asyncio.create_subprocess_exec` style, no shell); filter strings use numeric/validated durations and target dimensions from fixed `ASPECT_DIMENSIONS` map.
7. **Selected clip JSON:** project save validates each clip URL; the client cannot point `download_url` at arbitrary hosts or at internal IP literals.

**Residual SSRF weaknesses:**
- DNS is checked before the HTTP request, then httpx resolves the hostname again. A DNS-rebinding attacker controlling a record in the allowlisted suffix (or a compromised CDN DNS) could theoretically return a public IP for the check and a private IP for the connection. The host allowlist and TLS certificate validation reduce practical exploitability, but the code does not pin the checked IP. A stronger design would resolve the IP once and connect to that IP with the original Host/SNI.
- Redirects allow `storage.googleapis.com` and `storage.cloud.google.com` (shared cloud storage domains, not Coverr-only buckets). An allowed Coverr URL that redirects to an attacker-chosen public Google Cloud Storage object would pass host validation. Content is still constrained by type/size and never executed, but it is embedded into rendered video.
- The redirect loop allows up to four hops; it rejects loops only by hop count. Host/DNS validation is applied to every hop.
- Downloaded clips are not malware-scanned or decoded in a sandbox; FFmpeg processes untrusted media and could be exposed to parser vulnerabilities. Keep FFmpeg updated.

### 12.2.4 Video project lifecycle and background tasks

- **State and ownership:** project create/list/get/patch/delete/file/render filter by owned project IDs and verify referenced content/audio ownership. Active renders block edit, re-render, and delete on that project (`409`).
- **Background tasks:** renders run via `asyncio.create_task` inside the backend process with an in-memory `_project_locks` map and `_active_tasks` map. There is no persistent job queue, no worker isolation, no global concurrency cap per user/process beyond the 30/min request limiter, and no cancel endpoint. A user can start multiple renders for different projects, each consuming temp disk and CPU up to 240 seconds. A backend crash/restart loses tasks and can leave rows in active states.
- **Resource limits:** selected clips max 15; each clip max 80 MB; FFmpeg timeout 240 s; output inside export directory; final file size not explicitly capped. Multiple concurrent renders can exhaust disk/CPU.
- **Usage/quotas:** `video_assembly` usage rows are recorded after completion; plan limits are not enforced anywhere, so there is no billing/quota stop for heavy rendering.
- **Delete semantics:** `DELETE /video-studio/projects/{id}` removes the row and final MP4 when not active; it does not delete narration audio or content items. `DELETE /audio/{id}` removes the audio and sets project `audio_id` null even during a render.

## 12.3 Existing audit findings and current status

The repository's `SECURITY_AUDIT_REPORT.md` identified six issues that were fixed before/around the audit and several residual recommendations. The table below combines that report with current code verification.

| ID | Issue | Current status in code (verified) |
|---|---|---|
| V01 | Unauthenticated demo reset + demo password disclosure | **Fixed in code:** `GET /demo/info` no longer exposes password; `POST /demo/reset` requires authenticated demo user (403 for non-demo) and is rate-limited. |
| V02 | JWT valid after logout | **Fixed in code:** `revoked_tokens` table, `jti` claim, revocation check in `get_current_user`; logout not rate-limited. Residual: revocation DB failure is swallowed. |
| V03 | Unbounded `limit` params | **Fixed in code:** memory inspect and agent run list use bounded `Query(ge=..., le=...)`. |
| V04 | Weak JWT secret defaults | **Fixed in code:** production validator rejects weak/short secrets; `.env.example` uses placeholder; Compose uses empty fallback. Operators must still set a real secret. |
| V05 | Missing security headers / nginx version | **Fixed in code:** `server_tokens off` plus CSP and other headers in `frontend/nginx.conf`. |
| V06 | nginx 1 MB body limit blocked uploads | **Fixed in code:** `client_max_body_size 100m`, proxy timeouts 180 s. |
| V07 | Full upload buffered before size check | **Fixed in code:** route reads 1 MB chunks and aborts at the limit. It still accumulates accepted bytes in memory up to the limit. |
| V08 | Exposed infra ports / default Postgres password | **Residual:** `5432` and `8000` are still published on all interfaces in Compose; `POSTGRES_PASSWORD` still defaults to `creatoros_pass`; frontend/Hindsight are loopback-bound. |
| V09 | JWT in `localStorage` | **Residual/best practice:** unchanged; no XSS sink found, CSP added, but HttpOnly cookie + CSRF would be stronger. |
| V10 | `/health` exposes internal config | **Accepted/residual:** public health still exposes model names, DB dialect, Hindsight URL, readiness flags, and new `edge_tts_available`/`coverr_configured` flags. |
| V11 | Email existence disclosure on register | **Accepted:** duplicate email returns `409`; login stays generic `401`. |
| V12 | In-memory per-host rate limiting / shared proxy bucket | **Residual:** unchanged and extended to media routes. No Redis/shared store, no trusted forwarded-IP parsing, no account lockout. |
| V13 | No password reset/MFA/complexity beyond min 8 | **Residual:** unchanged. |
| V14 | Public demo credentials | **Accepted:** intended demo account; reset gated. |
| V15 | No TLS/HSTS locally | **Residual:** HTTP on localhost; no HSTS header. |
| V16 | Prompt-influenced AI output / untrusted media | **Monitor:** model output is validated by schemas and not auto-executed. New third-party inputs (Coverr metadata/clips, Edge TTS output, FFmpeg parsing) must be treated as untrusted. |

## 12.4 Additional new risks and technical gaps

| Risk | Notes | Suggested mitigation |
|---|---|---|
| Container hygiene | No `.dockerignore`; backend image runs as root; `COPY . .` may copy local `.env`, runtime DB, uploads, or clips into the image; FFmpeg increases attack surface | Add `.dockerignore`, run as non-root user, copy only needed files, pin base/Hindsight image versions. |
| Outbound network trust | Backend requires internet access for Edge TTS and Coverr; a compromised or misbehaving upstream can return large or malformed media | Enforce egress policy/proxy allowlist; keep 80 MB cap and timeouts; monitor outbound traffic; pin DNS/IP for downloads. |
| FFmpeg/ffprobe exposure | Media parsing happens in-process via subprocesses with timeouts (trim 120 s, probe 20 s, assembly 240 s); no CPU/memory cgroup limits in the backend service | Run media jobs in a restricted worker/container with CPU/memory limits and updated FFmpeg; cap concurrent renders. |
| Background task durability/concurrency | In-process tasks, no queue, no cancel, no recovery after restart; stale active rows block project operations; per-user concurrent renders not capped | Use a durable job queue/worker, idempotency keys, stale-job recovery/cancel, and per-user concurrency limits. |
| Account/plan abuse | Usage records exist but plans/quotas are not enforced; expensive AI/assembly work is only rate-limited per client host | Enforce plan quotas and per-user budgets; persistent rate limits/audit alerts. |
| File retention | Uploaded videos, old exported clips, audio, assembled videos, and temp files have limited or no cleanup; audio delete is not blocked during renders | Add retention/cleanup jobs; block audio deletion during active renders or snapshot the audio file before rendering. |
| CA/secret handling in errors | Coverr 400 body and FFmpeg stderr are included in messages/errors; logs redact message/args but not guaranteed traceback contents | Limit upstream error detail in production; review log access. |
| CSP breadth | `img-src`/`media-src` allow all of `storage.googleapis.com`/`storage.cloud.google.com`; `connect-src` allows localhost backend origins in production builds if this nginx config is used | Serve media through a narrow proxy/allowed Coverr hosts if possible; remove localhost origins from production CSP; add HSTS/TLS. |
| Frontend error isolation | No `ErrorBoundary`; an unexpected render error can blank a page; no global 401 redirect (AuthContext handles restore only) | Add error boundaries and centralized session-expiry handling. |
| Dependency currency | Backend requirements use ranges, no pip lock file; Hindsight uses `latest` tag; no CI CVE scan configured in repository | Pin/lock dependencies and run `pip-audit`, `npm audit`, and image scans in CI. |

## 12.5 Pre-deployment security checklist

1. Set strong unique `JWT_SECRET_KEY`, `POSTGRES_PASSWORD`, and external API keys in a root `.env`; never commit `.env`.
2. Put the stack behind TLS (reverse proxy) and enable HSTS; remove HTTP localhost origins from `connect-src` in production.
3. Restrict Postgres and backend ports to loopback/private network or firewall them; keep Hindsight UI port 9999 unexposed.
4. Add `.dockerignore`, run containers as non-root, and pin image tags. Ensure no `backend/.env` is in the build context.
5. Replace the in-memory limiter with a shared store (for example Redis) and trusted client-IP handling; add account lockout/backoff. Add per-user render concurrency/quota limits.
6. Replace or harden the background render mechanism for production (durable queue, cancel, stale-job recovery, resource limits).
7. Consider moving JWTs to HttpOnly Secure SameSite cookies with CSRF protection; shorten access-token lifetime and add refresh rotation.
8. Narrow CSP media/img origins where feasible; add `ErrorBoundary` and global session-expiry handling.
9. Add `pip-audit`/`npm audit` and container scanning to CI; pin dependencies.
10. Review data-processing terms for Gemini, Groq, Hindsight, Edge TTS, and Coverr; do not send secrets/regulated data to narration or scene prompts.

<!-- END-SECURITY -->

# 13. Limitations, Technical Debt, and Future Improvements

This chapter states what CreatorOS does **not** do, where the current implementation has deliberate shortcuts or rough edges, and what should be improved next. Each limitation is based on code or configuration inspected in the current working tree; it is not a roadmap promise.

## 13.1 Product scope limitations

| Area | Current limitation | Evidence | Possible improvement |
|---|---|---|---|
| External publishing | No OAuth or posting API integration for YouTube, Instagram, LinkedIn, X, or Facebook. Calendar entries are internal plans only; routes reject fake external publication states. | `routes/calendar.py`, Feature F14 | Add platform OAuth, publishing jobs, and status webhooks with real verification. |
| Real analytics | No social platform analytics sync. Metrics are manually logged or demo samples marked `is_sample_demo=true`. | `routes/analytics.py`, `services/demo_service.py` | Add official analytics connectors and data-refresh scheduling. |
| Billing and quotas | Plans (`free`, `creator_pro`, `studio`) and usage records exist, but no payment flow, subscription management, or quota enforcement exists. "Monthly" dashboard counts are actually all-time. | `services/plan_seed.py`, `services/dashboard_service.py`, routes | Add billing provider integration and enforce limits server-side. |
| Admin and teams | No admin role, user management, moderation, organisations, or sharing. Only `is_demo` exists. | `models/user.py`, routes | Add explicit role/permission model only if multi-user teams are needed. |
| Account recovery | No password reset, email verification, MFA, refresh tokens, or logout-all-sessions. JWT lifetime defaults to 24 hours. | `routes/auth.py`, `core/security.py`, `AuthContext.tsx` | Add verification/reset/refresh flows and shorter-lived access tokens. |
| Real-time UI | No WebSocket/SSE streams. Agent calls are request/response; only video render status uses polling (1.2 s interval). | Frontend pages, `VideoProducerStudio.tsx` | Add SSE/WebSocket progress with backoff and reconnect handling if needed. |
| General agent tools | Agents generate structured text/JSON; they do not call tools or perform actions. Media generation is done by dedicated backend services on explicit user requests. | `agents/`, `workflows/orchestrator.py` | If tool use is added, require explicit allowlists, human approval, sandboxing, and audit logs. |

## 13.2 Media pipeline limitations

### 13.2.1 Narration

- **Online dependency:** Edge TTS requires outbound internet access to Microsoft's service. There is no offline/local TTS fallback. `GET /health` and `/video-studio/capabilities` always report `edge_tts_available: true` without testing connectivity; failures appear on voice listing or synthesis.
- **Static default voice name:** `EDGE_TTS_DEFAULT_VOICE` exists in settings and Compose, but runtime code does not read it. The frontend defaults to `en-US-AriaNeural`; changing the env variable currently does not change the UI default.
- **Limited UI controls:** the UI exposes locale, voice, speech speed slider (`-30%` to `+40%`, step 5), title (non-compact mode only), and text. It always sends `pitch: "+0Hz"`. The API allows pitch `-50Hz` to `+50Hz` and rate `-50%` to `+100%`.
- **No delete/reuse management UI:** `DELETE /audio/{id}` and `GET /audio/{id}` are API-only. The compact Studio panel hides the saved-narration selector and title field. The Producer shows up to 50 recent narrations; there is no pagination or search.
- **Text/filename limits:** narration text is capped at 15,000 characters (`EDGE_TTS_MAX_CHARS`), title at 255, and generated MP3 filenames are UUID-based on disk with sanitized download names. Very long scripts must be split manually.
- **Editing projects after regenerating audio:** regenerating replaces the MP3 and updates the row; any project linked to that audio uses the new file/duration on the next render. There is no version history for narrations.
- **No captions/subtitles:** narration audio is not transcribed back into caption files, and the renderer does not burn in text or subtitles.

### 13.2.2 Stock video and scenes

- **Single provider and key requirement:** only the Coverr provider is registered. Without `COVERR_API_KEY`, stock search fails with `503` and the Producer cannot add clips through the UI. Building a modular provider registry exists, but no second provider is implemented.
- **Search normalization limits:** the backend requests `urls=true`, `filter=is_premium:false`, zero-based page, page size up to 100, and sort `popular|trending|date`. The UI does not expose sort; it sends query, orientation (when not `all`), page, and `per_page=9`. Search filters `square` and durations client-side; portrait/landscape use server filters plus local re-checks. Results depend on Coverr metadata shape and may be fewer than `per_page` when filters remove local hits.
- **Cache is in-memory:** search cache TTL defaults to 1 hour with up to 200 entries per backend process; it resets on restart and is not shared across workers. It is keyed by hashed API key, query, orientation, sort, page, per-page, and duration filters.
- **Browser-hosted previews:** the backend returns metadata only; thumbnails/videos are loaded from Coverr/CDN origins under CSP. If Coverr/CDN is blocked by a corporate proxy or its URLs expire, previews break even though metadata exists. The CSP allowlist includes shared Google Storage domains (`storage.googleapis.com`, `storage.cloud.google.com`) in addition to Coverr domains.
- **Limited selection:** a project holds at most 15 clips. There is no local stock library, favorites, collections, custom upload into the Producer, or trim-before-select editing. Clip ordering uses move-earlier/move-later buttons, not drag-and-drop.
- **Attribution is stored as text:** `Videos by Coverr` and per-source URLs are stored and displayed in the Video Credits panel. The backend does not verify that rendered output includes on-video attribution; credit display is in the UI/summary and metadata, not burned into the MP4.
- **Clip source URL validation:** project save only accepts HTTPS URLs on initial Coverr hosts. Download redirects allow Google storage suffixes and up to four hops. See Chapter 12 for SSRF/DNS-rebinding residual risk.
- **Download telemetry:** a successful clip download sends a non-fatal PATCH to Coverr's download-stats endpoint with a 5 s timeout. If that fails, the render continues and no retry/telemetry record is kept locally.

### 13.2.3 AI Video Producer and rendering

- **In-process background task:** rendering uses `asyncio.create_task` inside the backend process with an in-memory per-project lock and active-task map. A restart/crash loses active work; the project row can remain `queued`, `downloading_clips`, or `rendering`, which blocks edit, re-render, and delete with `409`. There is no automatic recovery, durable queue, or external worker.
- **No cancel or retry controls:** the UI has **Generate Final Video**, a progress bar, preview, and download, but no cancel button, retry button, project delete, or duplicate-project action. Delete project/audio endpoints are API-only. Deleting audio is not blocked during active rendering.
- **No concurrency/resource quotas:** the render route is rate-limited at 30 requests/min per client host, but a user can start multiple projects rendering concurrently. Each render can download up to 15 clips of 80 MB each, use temporary disk, and run FFmpeg up to 240 seconds. There is no per-user concurrency cap, global queue, disk quota, or CPU/memory limit.
- **FFmpeg required:** rendering returns `422` without FFmpeg. Docker installs it; local hosts need FFmpeg and ffprobe. Without FFmpeg, narration duration falls back to Edge TTS boundary estimates and clips cannot be exported or assembled.
- **Automatic editing only:** the timeline plan automatically trims clips proportionally (water-filling) when total footage covers narration, or loops them in order when footage is shorter. Per-clip start/end trimming, manual timing, speed changes, Ken Burns/zoom effects, and audio ducking are not supported.
- **Limited output styles:** aspect ratios are only `9:16` (1080×1920), `16:9` (1920×1080), and `1:1` (1080×1080). Transitions are only `crossfade` (0.5 s or reduced when segments are short) and `none` (concat). Output is always H.264/AAC MP4 at 30 fps (`libx264`, veryfast, CRF 22, AAC 192k, 44.1 kHz, `+faststart`). There is no background music track, text overlay, logo/watermark, or caption option.
- **Project list and schema limits:** `GET /video-studio/projects` returns the latest 40 projects with no pagination. Title must be 2–255 chars (UI falls back to `Untitled Narrated Video` if blank); script text max 15,000 chars; clips max 15; audio/track titles max 255. `PATCH` cannot explicitly clear `content_item_id` (only `clear_audio` exists for audio).
- **Preview/download mechanics:** download/preview files require Bearer auth, so the UI fetches blobs with `fetchAuthorizedBlobUrl`/`downloadAuthorizedFile`. Object URLs are revoked on cleanup. Axios/request timeouts are 45 s; polling ignores transient errors and has no maximum duration, so a stuck active row keeps polling until the page closes.
- **Secrets/error detail:** coverr parameter errors and FFmpeg stderr (last 280 chars) can be included in error messages/`error_message`, which may expose upstream details to the project owner.

## 13.3 Existing workspace and platform limitations

- **Video upload memory use:** the upload route reads 1 MB chunks and aborts at the size limit, but still collects accepted bytes in memory before writing. Concurrent uploads up to 100 MB each can pressure memory. No antivirus or media content scanning.
- **No video management/cleanup:** there is no delete endpoint for uploaded videos, transcripts, or clips; re-analysis replaces clip rows but not old exported files. Uploads and clips persist on disk volumes.
- **Memory editing UI gaps:** some memory/API capabilities have no UI controls (editing memory text, setting some flags, viewing all raw fields). Content ideas have no delete endpoint. Analytics records cannot be edited or deleted after logging. `updated_strategy` from Performance Learning is stored/returned at the API layer but not displayed on the Analytics page.
- **Pagination:** many lists use fixed limits (content/ideas, memory inspect, agent runs, audio 50, projects 40) rather than full pagination. The Library search fires on each keystroke without debounce.
- **Frontend robustness:** no `ErrorBoundary`; no global 401 redirect interceptor; `localStorage` JWT; CSP allows inline styles and Google Fonts; `connect-src` allows localhost backend URLs in the nginx config.
- **Rate limiting:** in-memory per-process, keyed by socket peer; behind nginx all users share the proxy address bucket. Resets on restart, not shared across workers, no account lockout. Some routes are not limited (file streaming, project/audio CRUD, logout, upload, memory tools, feedback).
- **Docker and infrastructure:** no `.dockerignore`; backend runs as root; Postgres and backend ports are published on all host interfaces; Postgres password fallback exists; Hindsight image uses `latest`; no TLS/HSTS locally. No automated backup/restore, health-based restart orchestration beyond Compose's Postgres health dependency, or monitoring.
- **Browser/API timeouts:** Axios 45 s; nginx proxy 180 s; Gemini/Groq/Edge TTS 45 s; FFmpeg trim 120 s; assembly 240 s; Hindsight 20 s; Coverr 20 s. Long multi-agent requests can time out in the browser while still completing on the server. A 240 s FFmpeg render runs in the background, so it avoids browser request timeout, but a server restart still loses it.
- **Internationalization/accessibility:** UI text is English only; language preferences flow into prompts (for example Telugu-English). No automated accessibility audit was done; compact panels use small text sizes.
- **Testing scope:** backend tests (29) and frontend tests (7) mock external SDKs/services. They do not prove live Gemini, Groq, Hindsight, Edge TTS, Coverr, real FFmpeg media processing, multi-user concurrency, or Docker Compose behavior. FFmpeg and Docker were unavailable on the documentation host; live external services were not called.
- **Documentation and legacy code drift:** older notes mention Groq for text generation, 18 models, or Pixabay stock media; current working-tree code is `Edge TTS + Coverr + FFmpeg` with 21 mapped tables. See Appendix C for the discrepancy list.

## 13.4 Priority improvements

| Priority | Improvement | Why |
|---|---|---|
| P1 | Durable render queue/worker with cancel, retry, stale-job recovery, and per-user concurrency/disk limits | Prevents lost renders, permanently blocked projects, and resource exhaustion. |
| P1 | Persistent/shared rate limiting with trusted client IP, account lockout, and enforced plan quotas | Current limiter is easy to bypass with restarts/workers and shared-proxy issues; costly AI/media calls have no user budget enforcement. |
| P1 | Production hardening: TLS/HSTS, `.dockerignore`, non-root containers, restricted ports, no default DB password, pinned image tags | Closes deployment-level gaps before shared/public use. |
| P2 | Add per-clip trim/reordering UX, subtitles/captions, optional background music, more transition/aspect options, and project delete/cancel/retry UI | Brings the Producer closer to a usable creator workflow. |
| P2 | Snapshot or lock narration audio during render; block audio deletion while a render uses it | Prevents mid-render failures and data races. |
| P2 | Harden outbound media downloads with IP pinning, narrow redirect hosts, malware/media scanning, and CPU/memory limits for FFmpeg | Reduces SSRF/DNS-rebinding and media-parser risk. |
| P2 | Frontend `ErrorBoundary`, centralized 401 handling, debounced search, pagination/load-more | Improves reliability and usability. |
| P3 | Add more stock providers or a local licensed asset library; expose sort/filter controls and attribution export file | Increases footage choice and compliance convenience. |
| P3 | Add refresh tokens/short-lived access tokens, password reset/MFA, and account deletion | Improves account security and control. |
| P3 | Add CI dependency/image scans, live integration tests (mocked vs real gated), and restore/backup procedures | Makes quality and operations repeatable. |

<!-- END-LIMITS -->

# 14. Glossary

| Term | Meaning in CreatorOS AI |
|---|---|
| **Agent** | One of eight specialized backend classes that builds a prompt, calls Gemini for structured output, validates it with Pydantic, and returns an `AgentHandoff`. Examples: ScriptWriterAgent, BrandVoiceAgent, VideoIntelligenceAgent. |
| **AgentRun / AgentMessage** | Database records of one orchestrated workflow and each step/agent handoff inside it. Used by the Agent Control Center and trace UI. |
| **Alembic** | Database migration tool. Three revisions exist: initial schema (`4fa6bb0bdfd2`), revoked tokens (`9c1f2a7b3d4e`), and generated audio/video projects (`b4d2e8a1c7f0`). |
| **API prefix** | All application routes are mounted under `/api/v1`; shorter paths in the document omit this prefix. |
| **Background render** | In-process asyncio task started by `POST /video-studio/projects/{id}/render`. It downloads stock clips, builds the timeline, runs FFmpeg, and updates `video_projects`. It is not a durable queue and is lost on backend restart. |
| **Bank (Hindsight)** | Per-user memory container named `{HINDSIGHT_BANK_ID_PREFIX}_user_{user_id}` (for example `creatoros_user_12`). |
| **Before/After proof** | Memory page demonstration that runs a stateless answer, stores feedback, recalls it, and generates a memory-adapted answer. |
| **Capabilities endpoint** | Readiness endpoints such as `GET /health`, `/video/capabilities`, `/video-studio/capabilities`, `/stock-videos/capabilities`, and memory model-status endpoints that report configuration/dependency flags. |
| **Clip (video)** | Either an uploaded-video suggested segment (`video_clips`) in Repurpose Video or a selected stock clip object stored in `video_projects.selected_clips_json` in AI Video Producer. |
| **ContentItem** | Saved draft/approved/archived content record (script or platform package) in `content_items`; owned by a user and optionally linked to an idea and agent run. |
| **ContentVersion** | Immutable snapshot appended whenever a ContentItem is saved, edited, or regenerated. |
| **Coverr** | External stock video provider integrated through its Stock Videos API (`x-api-key` header). Search results carry `Videos by Coverr` attribution and resolution metadata. |
| **CSP** | Content-Security-Policy response header set by nginx; restricts scripts, styles, images, media, and connections, and allows Coverr/CDN preview media. |
| **Demo user** | Seeded account with `is_demo=true`; can reset its own workspace via `/demo/reset`. Demo login is public by design. |
| **Edge TTS** | Microsoft Edge online neural text-to-speech service used through the `edge-tts` SDK to synthesize narration MP3s. No project API key is used. |
| **FFmpeg / ffprobe** | Local media executables invoked by the backend for duration probing, audio extraction, clip trimming, and final video assembly. FFmpeg is required for clip export and video render. |
| **GeneratedAudio** | Row in `generated_audio` describing one narration MP3 (title, source text, voice, language, rate, pitch, file path, size, duration, status, error). Linked optionally to a content item and to video projects. |
| **Hindsight** | External persistent-memory service accessed through `hindsight-client`; stores facts, decisions, and lessons per user. Local fallback uses relational profile/preferences/recent feedback when unavailable. |
| **JWT / `jti`** | JSON Web Token used for authentication. `jti` is a unique token ID stored in `revoked_tokens` on logout to revoke it before expiry. |
| **Live mode vs preview fallback** | Live mode calls Gemini. Preview/offline fallback (`allow_preview_fallback`) produces clearly labelled structural placeholder output when Gemini is missing or fails, only when the caller opts in. |
| **MemoryEvent** | Local audit row in `memory_events` recording memory operations and whether Hindsight synced. It is not a full copy of remote memory contents. |
| **Orchestrator** | `workflows/orchestrator.py`, which selects a workflow pipeline, runs agents sequentially, manages memory recall/reflect/retain, persists run/message rows, and records usage. |
| **Plan** | Seeded subscription row (`free`, `creator_pro`, `studio`) with display limits/prices. No billing or quota enforcement exists. |
| **Provider (stock)** | Modular stock video provider class. Only `coverr` is registered in the current code. |
| **Repurpose Video** | The `/video?tab=repurpose` tab for uploading media or importing a transcript, analyzing clips, editing bounds, and exporting clips. `/video` defaults to **AI Video Producer** unless `tab=repurpose` is set. |
| **Scene extraction** | `POST /stock-videos/extract-scenes`: splits a script/content item into up to 8 scene texts and produces short Coverr search queries via Gemini, with local keyword fallback. |
| **SSRF** | Server-Side Request Forgery. The stock clip downloader restricts URLs to HTTPS Coverr hosts, checks DNS results against non-public IP ranges, disables automatic redirects, limits hops, and caps download size to reduce SSRF risk. |
| **UsageRecord** | Row in `usage_records` recording actions such as `agent_run`, `llm_tokens`, `tts_audio`, `tts_audio_regen`, `video_assembly`, and `video_process`. Some dashboard totals are all-time even when labelled monthly. |
| **VideoProject** | Row in `video_projects` holding title, script, optional content/audio links, aspect ratio, transition, selected clip JSON, attribution summary, status/progress, output metadata, and error message. |
| **VideoProducerStudio** | Frontend component implementing the AI Video Producer: script/audio/project controls, scene suggestions, Coverr search, clip selection, render polling, final preview/download, and Video Credits. |
| **Worker / queue** | A separate process that consumes jobs from a durable queue. CreatorOS has **no external worker or queue**; only agent requests and an in-process asyncio render task. |
| **`allow_preview_fallback`** | Request flag on generation endpoints that permits clearly labelled preview output when Gemini is missing/fails; when off, missing Gemini returns `503`. |

<!-- END-GLOSSARY -->

# 15. Quick Reference Guide

## 15.1 URLs and ports

| Service | Local URL | Docker Compose URL | Notes |
|---|---|---|---|
| Frontend SPA | `http://localhost:5173` | `http://127.0.0.1:3000` | Vite dev proxy `/api` → `http://localhost:8000`; nginx proxies `/api/` → `backend:8000`. |
| Backend API | `http://localhost:8000/api/v1` | Same host port 8000 | Published on all host interfaces in Compose. |
| Swagger UI | `http://localhost:8000/docs` | `http://localhost:8000/docs` | OpenAPI JSON at `/openapi.json`. |
| Health check | `http://localhost:8000/api/v1/health` | Same | Public. |
| PostgreSQL | `localhost:5432` | `localhost:5432` | SQLite local file by default outside Compose; Postgres in Compose. |
| Hindsight API / UI | `http://127.0.0.1:8888` / `:9999` | Same | Loopback-bound in Compose. |
| Demo account | `demo@creatoros.ai` / `DemoCreator123!` | Same | Public demo credentials; reset requires the demo user token and is rate-limited. |

## 15.2 Common commands

| Task | Command | Where |
|---|---|---|
| Create env file | `cp .env.example .env` then edit | repository root |
| Install backend dependencies | `pip install -r requirements.txt` | `backend/` |
| Apply migrations | `alembic upgrade head` | `backend/` |
| Run backend dev server | `uvicorn app.main:app --reload --port 8000` | `backend/` |
| Run backend tests | `.venv/Scripts/pytest.exe -q` (Git Bash on Windows) or `pytest -q` | `backend/` |
| Evaluate memory vs stateless | `.venv/Scripts/python.exe scripts/evaluate_memory_vs_stateless.py` | `backend/` |
| Install frontend dependencies | `npm install` or `npm ci` | `frontend/` |
| Run frontend dev server | `npm run dev` | `frontend/` |
| Run frontend tests | `npm test` | `frontend/` |
| Build frontend | `npm run build` | `frontend/` |
| Preview build | `npm run preview` | `frontend/` |
| Start full stack | `docker compose up --build -d` | repository root |
| Tail backend logs | `docker compose logs -f backend` | repository root |
| Stop stack | `docker compose down` | repository root |
| Stop and delete volumes | `docker compose down -v` | repository root (destructive) |
| Check health | `curl -s http://localhost:8000/api/v1/health` | any shell |

## 15.3 Environment variables (most important)

| Variable | Default | Notes |
|---|---|---|
| `JWT_SECRET_KEY` | dev placeholder | Required strong 32+ char secret in production; Compose fails startup otherwise. |
| `DATABASE_URL` | SQLite file `backend/creatoros_local.db` | Compose uses `postgresql+psycopg://...`. |
| `GEMINI_API_KEY` / `GEMINI_MODEL` | empty / `gemini-3.1-flash-lite` | Real agents, section regeneration, AI scene queries. |
| `GROQ_API_KEY` / `GROQ_WHISPER_MODEL` | empty / `whisper-large-v3-turbo` | Optional Whisper transcription. |
| `HINDSIGHT_API_URL` / `HINDSIGHT_API_KEY` | `http://localhost:8888` / empty | Persistent memory; app falls back locally if unavailable. |
| `COVERR_API_KEY` | empty | Coverr Stock Videos API key sent as `x-api-key`; missing key makes search return `503`. |
| `COVERR_API_BASE_URL` / `COVERR_TIMEOUT_SECONDS` / `COVERR_CACHE_TTL_SECONDS` | `https://api.coverr.co` / `20.0` / `3600` | Coverr client endpoint, timeout, and search cache TTL (min 60 s). |
| `MAX_STOCK_CLIP_MB` | `80` | Maximum downloaded stock clip size. |
| `EDGE_TTS_MAX_CHARS` / `EDGE_TTS_TIMEOUT_SECONDS` / `EDGE_TTS_DEFAULT_VOICE` | `15000` / `45.0` / `en-US-AriaNeural` | Narration limits/timeouts. `EDGE_TTS_DEFAULT_VOICE` is declared but not read at runtime; UI uses the same hard-coded default. |
| `AUDIO_EXPORT_DIR` / `VIDEO_EXPORT_DIR` | `processed_clips/audio` / `processed_clips/assembled` | MP3 and final MP4 directories; Compose sets `/app/processed_clips/...`. |
| `FFMPEG_PATH` / `FFPROBE_PATH` | `ffmpeg` / `ffprobe` | Executables used for media operations; Windows resolver also searches WinGet FFmpeg folder. |
| `RATE_LIMIT_AUTH_PER_MINUTE` / `RATE_LIMIT_AI_PER_MINUTE` / `RATE_LIMIT_MEDIA_PER_MINUTE` | `30` / `30` / `60` | Local in-memory limiter buckets. |
| `VITE_API_BASE_URL` | `/api/v1` | Frontend build-time base; default works with Vite/nginx proxy. |

## 15.4 Main API groups (71 routes)

| Group | Prefix | Count | Key operations |
|---|---|---:|---|
| Health | `/health` | 1 | Public readiness snapshot (DB, Gemini, Groq, Hindsight, FFmpeg, Edge TTS flag, Coverr flag). |
| Auth | `/auth` | 4 | Register, login, logout (revokes `jti`), current user. |
| Onboarding | `/onboarding` | 2 | Read/save profile, preferences, social accounts; retain onboarding fact. |
| Dashboard | `/dashboard` | 1 | Aggregated profile, ideas, schedule, runs, content, memory, usage, integrations. |
| Memory | `/memory` | 10 | Status/model status, inspect, retain, recall, reflect, curate, clear, before/after proof. |
| Agents | `/agents` | 4 | Catalog/workflows, orchestrate, run history/detail. |
| Content | `/content` | 12 | Ideas generate/list/decide, content generate, library CRUD/detail, section regenerate, feedback, learning history. |
| Audio narration | `/audio` | 7 | Voices, generate, regenerate, list, get, stream/download file, delete. |
| Stock video | `/stock-videos` | 3 | Capabilities, Coverr search, scene extraction. |
| Video repurposing | `/video` | 9 | Capabilities, upload, transcript import, analyze, clip edit/export/download, list/detail. |
| AI Video Producer | `/video-studio` | 8 | Capabilities, projects list/create/get/patch/delete, render, final file. |
| Calendar | `/calendar` | 4 | List, create, update, delete with external-publication guard. |
| Analytics | `/analytics` | 3 | Overview, log real metric, performance learning. |
| Demo | `/demo` | 3 | Info, demo login, demo reset. |
| **Total** | | **71** | Full request/response details are in Chapter 9. |

## 15.5 Key tables (21 mapped)

| Domain | Tables |
|---|---|
| Identity and workspace | `users`, `revoked_tokens`, `subscription_plans`, `creator_profiles`, `creator_preferences`, `social_accounts` |
| Content and planning | `content_ideas`, `content_items`, `content_versions`, `content_feedback`, `content_schedules` |
| Video and media production | `uploaded_videos`, `video_transcripts`, `video_clips`, `generated_audio`, `video_projects` |
| Operations and analytics | `analytics_records`, `agent_runs`, `agent_messages`, `usage_records`, `memory_events` |

SQLite also contains Alembic's `alembic_version` table (22 tables total including it).

## 15.6 Feature-to-screen quick map

| Screen | Main capabilities |
|---|---|
| `/auth` | Sign in, register, launch demo. |
| `/onboarding` | Four-step creator profile/preferences/social setup. |
| `/dashboard` | Status cards, integration flags, usage, recent runs/content/schedule; demo reset. |
| `/studio` | Discover/accept ideas; generate content packages; edit/save/approve; regenerate sections; feedback; compact **Edge TTS Voiceover Studio**; **Produce Video with Stock Footage** button. |
| `/memory` | Status, inspect memories, before/after proof, retain/recall/reflect, invalidate, clear bank. |
| `/agents` | Agent catalog, workflow picker, orchestration, run trace, handoffs. |
| `/video` | **AI Video Producer** tab (default): script/audio, scene suggestions, Coverr search, clip selection, project save, background render, final preview/download, Video Credits. **Repurpose Video** tab (`?tab=repurpose`): upload/import transcript, analyze clips, edit/export/download. |
| `/library` | Search/filter, detail, versions, duplicate warning, reuse suggestion, approve/archive/delete, quick schedule. |
| `/calendar` | Internal weekly/monthly schedule list, add, shift by one day, delete. |
| `/analytics` | Real/sample KPI cards, charts, integrity label, log real metric, performance learning and history. |

## 15.7 New media flow in one line

**Studio script → Edge TTS MP3 → AI Video Producer prefill → Suggest Scenes from Script → Coverr search → select clips → attach narration → Generate Final Video (202 + polling) → preview/download MP4 with Video Credits.**

## 15.8 Where to look first when something fails

1. `GET /api/v1/health` for database and dependency flags.
2. `GET /api/v1/video-studio/capabilities` for FFmpeg, Edge TTS flag, Coverr configured, dimensions/transitions/attribution.
3. `GET /api/v1/video/capabilities` for FFmpeg, Groq Whisper, upload limit.
4. Backend logs (`creatoros.*`) for exceptions and service messages.
5. `video_projects.error_message` / `status` for failed renders; `AgentRun` trace for failed agent work.
6. Chapter 11 for the full error and troubleshooting tables.

<!-- END-QUICK -->

# Appendices

## Appendix A — Mermaid diagram sources

All diagrams in this document are stored as editable Mermaid source files in `documentation/diagrams/` along with rendered PNG files. The sources are reproduced below for traceability and future editing. To re-render one, use `mmdc -i <name>.mmd -o <name>.png -b white -w <width> -H <height> -s 2` with a Chrome/Puppeteer config.

### A.1 D01 — System architecture

```mermaid
flowchart LR
  subgraph Client["Browser"]
    SPA["React 19 SPA<br/>TypeScript, Vite, Tailwind"]
  end

  subgraph Edge["Web entry"]
    NGX["nginx :3000 (Docker)<br/>static SPA + /api proxy"]
    VITE["Vite dev server :5173<br/>local dev + /api proxy"]
  end

  subgraph Backend["FastAPI backend :8000"]
    ROUTES["14 route modules, 71 endpoints<br/>prefix /api/v1"]
    SEC["Security core<br/>bcrypt, JWT, jti revocation, rate limit"]
    ORCH["CreatorOrchestrator<br/>6 workflows, 8 agents"]
    HSM["HindsightMemoryService<br/>per-user bank"]
    VID["Video service<br/>upload, FFmpeg, transcripts"]
    MEDIA["Media production services<br/>Edge TTS, Coverr stock, FFmpeg assembly"]
    ORM["SQLAlchemy 2.0 models"]
  end

  DB[("PostgreSQL 18<br/>or SQLite fallback")]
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
  ROUTES --> ORM
  ORM --> DB
  ORCH --> GEM
  ORCH --> HSM
  VID --> FF
  VID --> GROQ
  MEDIA --> FF
  MEDIA --> EDGE
  MEDIA --> PEX
  HSM --> HS
  HS -->|"same Postgres, schema hindsight"| DB
```

### A.2 D02 — End-to-end user journey and state

```mermaid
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
```

### A.3 D03 — Authentication lifecycle

```mermaid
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
```

### A.4 D04 — Onboarding flow

```mermaid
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
```

### A.5 D05 — Content generation and feedback-learning loop

```mermaid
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
```

### A.6 D06 — Agent-run states and side effects

```mermaid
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
```

### A.7 D07 — Video repurposing pipeline

```mermaid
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
```

### A.8 D08 — Core entity-relationship diagram

```mermaid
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
```

### A.9 D09 — Operations and media entity-relationship diagram

```mermaid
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
```

### A.10 D10 — Authenticated request data flow

```mermaid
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
```

### A.11 D11 — Startup sequence

```mermaid
flowchart TD
  A["Prepare .env (copy .env.example)"] --> B{"Run mode"}
  B -- "Local development" --> C["Create backend virtualenv<br/>pip install -r requirements.txt"]
  C --> D["alembic upgrade head<br/>SQLite or PostgreSQL"]
  D --> E["uvicorn app.main:app --reload --port 8000"]
  E --> F["Lifespan: create upload/clip dirs<br/>Base.metadata.create_all<br/>ensure_default_plans"]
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
```

### A.12 D12 — Security layers

```mermaid
flowchart TB
  subgraph Browser["Browser"]
    UI["React pages"] --> LS["localStorage: access JWT"]
    UI --> AX["Axios request interceptor<br/>adds Authorization: Bearer JWT"]
  end

  AX --> EDGE["nginx (Docker) or Vite proxy (dev)"]
  EDGE --> MW["FastAPI: CORS allowlist,<br/>generic 500 handler, HTTPException"]
  MW --> AUTHN["get_current_user<br/>verify HS256 JWT, jti not revoked, user active"]
  AUTHN --> RL["Sliding-window rate limit on selected routes only<br/>auth register/login, demo, and AI routes (not logout)"]
  RL --> VAL["Pydantic v2 validation<br/>bounded strings, enums, Query limits"]
  VAL --> OWN["Ownership filter:<br/>user_id == current_user.id on every query"]
  OWN --> BIZ["Business services and orchestrator"]
  BIZ --> PRIV["SecretRedactingFilter on logs<br/>sanitize_memory_text before retain"]
  BIZ --> DB[("Relational DB")]
  BIZ --> HS["Hindsight bank<br/>prefix_user_{id}"]
  BIZ --> EXT["Gemini / Groq / Coverr API / Edge TTS called from backend"]
  EXT --> SAFE["Stock clip downloads: HTTPS Coverr host allowlist,<br/>DNS private-IP block, redirect limits, 80 MB cap"]
  BIZ --> FS["Uploads, clips, narration MP3s, assembled MP4s<br/>UUID names, outside web root"]
  UI -.->|"CSP allows Coverr images/media previews"| PEXW["Coverr-hosted preview media in browser"]
```

### A.13 D13 — Edge TTS, Coverr, and AI Video Producer assembly

```mermaid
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
```


## Appendix B — Verification checklist and second verification pass

### B.1 Checks run during documentation

| Check | Command | Observed result |
|---|---|---|
| Backend tests (final) | `cd backend && .venv/Scripts/pytest.exe -q` | **29 passed** in 82.39s (final log: `documentation/_build/logs/backend_pytest_final.log`). |
| Frontend tests (final) | `cd frontend && npm test` | **3 files / 7 tests passed** (final log: `documentation/_build/logs/frontend_test_final.log`). |
| Frontend build (final) | `cd frontend && npm run build` | Passed (`tsc && vite build`, built in 824ms) with a >500 kB chunk warning (final log: `documentation/_build/logs/frontend_build_final.log`). |
| OpenAPI/route extraction | `cd backend && .venv/Scripts/python.exe ../documentation/_build/extract_facts.py` | Live route table: **71 routes**, 21 mapped tables, 22 SQLite tables including `alembic_version`. |
| FFmpeg/ffprobe | `command -v ffmpeg` / `ffprobe` | Not available on the documentation host; real trimming, probing, and assembly were not exercised live. |
| Docker Compose | `docker compose ps` / `up` | Docker daemon was unavailable; stack not started or tested. |
| Live external services | — | Gemini, Groq, Hindsight, Edge TTS, and Coverr were not called with real credentials; tests mock them. |

### B.2 Workflow verification pass (first pass + media pass)

For each workflow, the frontend click handler, API request, route, service, database operation, and external response were compared with the written explanation. Corrections applied are listed.

| # | Workflow traced | Verified chain | Corrections made after tracing |
|---|---|---|---|
| 1 | Launch demo → dashboard | `AuthPage` **Launch Live Hackathon Demo Account** → `POST /demo/login` → `demo_service.demo_login_token()` seeds/resets demo user and returns JWT → `AuthContext.setSessionFromToken()` stores token → `DashboardPage` calls `GET /dashboard` with Bearer token → `dashboard_service.get_dashboard_overview()` scoped queries + Hindsight health. | Confirmed Axios default base is relative `/api/v1` (Vite/nginx proxy `/api`); `GET /demo/info` returns only demo email/description (no password); demo reset requires demo user (`403` otherwise) and is rate-limited; logout is not rate-limited. |
| 2 | Studio content generation, section regeneration, feedback | `StudioPage` → `POST /content/generate` → `routes/content.py` → `orchestrator.execute_workflow` (`script_generation` or `cross_platform_campaign`) → agents/messages/usage → `ContentItem`/`ContentVersion` → UI tabs; **Regenerate** → `POST /content/{id}/regenerate-section` → direct Gemini call + version row; feedback → `POST /content/{id}/feedback` → DB + Hindsight retain. | Section regeneration falls back only when the Gemini key is missing; a configured Gemini failure raises even if fallback flag is on. The Studio regenerate instruction sent is exactly `"Make this sharper, more conversational, and aligned with my recalled creator preferences"`. Rate limiter is in-memory 60 s sliding window on selected routes only. |
| 3 | Library scheduling → calendar display | `LibraryPage` schedule → `POST /calendar` → owned content + preferences; `CalendarPage` → `GET /calendar` → frontend filters entries to the selected weekly/monthly horizon by `scheduled_for <= now + 7/30 days`. | Calendar UI does not hide past scheduled entries just because they are before `now`; it only applies the upper horizon bound. External publication-like states remain blocked by backend guard (`403`). |
| 4 | Video clip analysis, export, download | `VideoPage` (Repurpose tab) → `POST /video/{id}/analyze` → orchestrator `video_repurposing` → `VideoIntelligenceAgent` clamps timestamps to transcript bounds/min 0.5 s → new `VideoClip` rows; **Trim Clip** → `POST /video/clips/{id}/export` → FFmpeg; **Download** → `fetchAuthorizedBlobUrl`/`downloadAuthorizedFile` with Bearer token → `GET /video/clips/{id}/download`. | Timestamp clamping is inside `VideoIntelligenceAgent`, not in the analyze route. Capability response fields are `ffmpeg_available`, `groq_whisper_configured`, `whisper_model`, `max_upload_mb`, `transcript_workflow_available`. The page now defaults to the Producer tab unless `?tab=repurpose`, and downloads use the authorized blob helper (not bare links). |
| 5 | Studio narration → Coverr stock search → project → background render → download | Compact/full `AudioNarrationPanel` → `/audio/voices`, `/audio/generate|regenerate`, `/audio/{id}/file` → Edge TTS + `generated_audio`/usage; Studio **Produce Video with Stock Footage** → `/video?contentId=...&tab=producer` → `VideoProducerStudio` loads capabilities/content/audio/projects → **Suggest Scenes from Script** → `/stock-videos/extract-scenes` (Gemini or keyword) → **Search Footage** → `/stock-videos/search` (Coverr, `x-api-key`, cache) → clip selection/local or saved project via POST/PATCH `/video-studio/projects` → **Generate Final Video** → POST render returns `202`, in-process task downloads clips (host/DNS/SSRF/size checks), plans timeline, FFmpeg renders to `processed_clips/assembled`, updates `video_projects` + `video_assembly` usage → UI polls GET project every 1.2 s → preview/download `/video-studio/projects/{id}/file`; Video Credits panel. | The repo changed during the task from a 53-route/19-table snapshot to 71 routes/21 tables, and the stock provider in the current working tree is **Coverr** (commit `1255401` plus uncommitted Coverr changes), not Pexels/Pixabay. Corrected all names, environment variables (`COVERR_API_KEY`), header auth, Coverr request params (`query`, `urls=true`, zero-based `page`, `page_size`, `sort`, `filter`), 1-hour cache, response fields (`available_resolutions`, `attribution_credit`, `attribution_url`), initial host allowlist (`coverr.co`, `cdn.coverr.co`, `storage.coverr.co`) plus redirect Google storage hosts, default attribution (`Videos by Coverr` vs backend fallback `Video by {author} on Coverr`), UI labels/button names, rate buckets (60/media, 30/render), and added Flow M, D13, and database/API entries. Confirmed render task progress, file naming, usage metadata, and that audio deletion is not blocked during a render. |

### B.3 What was not verified live (and how this document handled it)

| Area | Why not verified | Treatment in this document |
|---|---|---|
| Real Gemini, Groq, Hindsight responses | No credentials/live servers used for documentation | Documented from source, tests, and existing audit; tests mock SDKs. |
| Edge TTS live voices/synthesis | Requires outbound internet to Microsoft; not called | Documented from `tts_service.py`, tests (mocked), and error mappings; `edge_tts_available` treated as a static flag. |
| Coverr search/download/telemetry | No `COVERR_API_KEY` live call; tests mock HTTP | Documented from `stock_video_service.py` and routes; noted cache/TTL/header/body behavior and SSRF limits. |
| Real FFmpeg/ffprobe operations | FFmpeg/ffprobe absent on host PATH | Documented from command builders and routes; no claim that live export/assembly/audio probing was executed. |
| Docker Compose stack, nginx CSP in a browser | Docker daemon unavailable | Documented from Compose/nginx/Dockerfiles and marked unverified. |
| Browser UI visual layout, responsive behavior, accessibility | Not manually clicked through; only Vitest/RTL tests and build were run | UI descriptions come from JSX; visual appearance and end-to-end interactions are not claimed as visually verified. |
| Concurrency, load, 100 MB upload stress, multi-render resource use | Not tested here | Noted as limitations/risks; no performance claims made. |
| Alembic migrations against PostgreSQL | Not run; SQLite metadata/table list inspected | Migration history read from files; no claim of live upgrade execution. |

## Appendix C — Discrepancy register (code vs older notes)

| Item | Older statement (README/architecture/old docs) | Current working-tree code | Resolution in this document |
|---|---|---|---|
| Stock video provider | Pexels/Pixabay-era notes and commit `5ecfd74` used Pexels; HEAD `1255401` message says changed Pexels to Coverr, with further Coverr backend/frontend changes in the working tree | Active provider is **Coverr** (`COVERR_API_KEY`, `api.coverr.co`, `x-api-key`, `Videos by Coverr`) | Follows Coverr working-tree code; notes commit/uncommitted state. |
| Model/table count | 18 SQLAlchemy models in README/presentation; earlier docs used 19 mapped tables | **21 mapped tables** (`revoked_tokens`, `generated_audio`, `video_projects` added), 22 SQLite tables with `alembic_version` | Uses 21/22 everywhere. |
| API count | Earlier snapshot 53 endpoints; README may list older counts | **71 endpoints** across 14 route modules | Uses 71; API chapter generated from live OpenAPI. |
| Feature count | Earlier chapters listed 26 features | **29 features** (F27 Edge TTS narration, F28 Coverr search/scene extraction, F29 AI Video Producer/assembly) | Feature chapter includes all 29 and matrix. |
| Memory route count | Earlier repo map said 11 routes under `/memory` | **10 routes** (curate is `PATCH /memory/{memory_id}`) | Corrected in repo map and quick reference. |
| Text generation provider | `GROQ_INTEGRATION.md` and parts of `TEST_REPORT.md` mention Groq for text generation | Agents use **Google Gemini**; Groq is only for optional Whisper transcription and model-status checks | Follows code; described in Chapters 1, 2, 3, and 6. |
| Test counts | Older reports: backend 20, frontend 2 files/4 tests | Current: backend **29 passed** (mocked externals); frontend **3 files/7 tests** plus build | Updated front matter, setup, and appendices with current results. |
| Frontend error boundary | Earlier architecture draft mentioned `ErrorBoundary.tsx` | No `ErrorBoundary.tsx` exists | Removed false references; listed as robustness limitation. |
| Edge TTS availability | `/health` and `/video-studio/capabilities` report `edge_tts_available: true` | Static hard-coded flag; does not test live connectivity | Documented as a flag, not a live check. |
| `EDGE_TTS_DEFAULT_VOICE` | Listed in `.env.example` and passed by Compose | Declared in settings, but current `tts_service`/frontend do not read it; frontend hard-codes `en-US-AriaNeural` | Documented as declared-but-unused. |
| Env example completeness | Earlier docs called several names unused; current code uses them | `.env.example` lists Coverr key and audio/video dirs; settings also defines `COVERR_API_BASE_URL`, `COVERR_TIMEOUT_SECONDS`, `COVERR_CACHE_TTL_SECONDS`, `EDGE_TTS_TIMEOUT_SECONDS`, `RATE_LIMIT_MEDIA_PER_MINUTE` not shown there | Setup chapter lists all settings and defaults; notes missing example names. |
| "Monthly" usage | Dashboard labels monthly counts | Counters are all-time (`AgentRun` count, usage sums) | Described as all-time with plan limits informational. |
| Publishing and billing | Some product notes/roadmap wording implies more | No external publishing or billing/quota enforcement implemented | Clearly marked not implemented in Chapter 1 and Chapter 13. |
| Frontend API coverage list | Older repo map listed API-only operations and omitted new routes | New audio/stock/project endpoints used by components; audio delete, audio get, project delete, stock capabilities are API-only | Updated frontend calls table and API-only list. |

## Appendix D — Feature-to-code traceability

| Feature | Primary UI | Primary API | Core backend | Main tables |
|---|---|---|---|---|
| F01 Creator registration | `AuthPage` | `POST /auth/register` | `auth_service`, `security.py` | `users`, `subscription_plans` |
| F02 Sign-in and session restore | `AuthPage`, `AuthContext` | `POST /auth/login`, `GET /auth/me` | `auth_service`, `security.py` | `users`, `revoked_tokens` |
| F03 Demo account login and seeded workspace | `AuthPage`, `DashboardPage` | `GET /demo/info`, `POST /demo/login` | `demo_service` | Demo rows across tables |
| F04 Logout and token revocation | `AppShell`, `AuthContext` | `POST /auth/logout` | `security.py`, `routes/auth.py` | `revoked_tokens` |
| F05 Creator onboarding and profile editing | `OnboardingPage` | `GET/PUT /onboarding` | `onboarding_service`, Hindsight | `users`, `creator_profiles`, `creator_preferences`, `social_accounts` |
| F06 Dashboard overview | `DashboardPage` | `GET /dashboard` | `dashboard_service`, Hindsight health | Profile, content, runs, usage, schedule, memory events |
| F07 Memory inspection and audit trail | `MemoryPage` | `GET /memory/inspect`, `/memory/status` | `HindsightMemoryService` | `memory_events` |
| F08 Before/After cross-session memory proof | `MemoryPage` | `POST /memory/before-after-demo` | Hindsight + Gemini | `content_feedback`, `memory_events` |
| F09 Manual memory tools | `MemoryPage` | `/memory/retain`, `/recall`, `/reflect`, `PATCH /memory/{id}`, `DELETE /memory/bank` | Hindsight service | `memory_events` |
| F10 Memory-aware idea discovery and decisions | `StudioPage` | `/content/ideas/generate`, `/content/ideas`, `PATCH /content/ideas/{id}` | Orchestrator (`idea_discovery`), Hindsight | `content_ideas`, `agent_runs`, `agent_messages` |
| F11 AI content generation and cross-platform adaptation | `StudioPage` | `POST /content/generate` | Orchestrator (`script_generation`/`cross_platform_campaign`), Gemini | `content_items`, `content_versions`, `agent_runs`, `agent_messages`, `usage_records` |
| F12 Content editing, approval, section regeneration, version history | `StudioPage`, `LibraryPage` | `PATCH /content/{id}`, `POST /content/{id}/regenerate-section`, `GET /content/{id}` | Gemini direct + memory recall | `content_items`, `content_versions` |
| F13 Feedback learning loop | `StudioPage` | `POST /content/{id}/feedback`, `GET /content/learning/history` | Hindsight retain, local feedback | `content_feedback`, `memory_events` |
| F14 Content Library | `LibraryPage` | `GET /content`, `GET /content/{id}`, `PATCH /content/{id}`, `DELETE /content/{id}`, `POST /content` | `routes/content.py`, Hindsight | `content_items`, `content_versions`, `content_feedback`, `content_schedules` |
| F15 Scheduling content from Library | `LibraryPage` | `POST /calendar` | `routes/calendar.py` | `content_schedules`, `content_items`, `creator_preferences` |
| F16 Smart Calendar management | `CalendarPage` | `GET/POST/PATCH/DELETE /calendar` | `routes/calendar.py` | `content_schedules` |
| F17 Agent Control Center and manual orchestration | `AgentsPage` | `/agents/catalog`, `/agents/orchestrate`, `/agents/runs`, `/agents/runs/{id}` | Orchestrator, 8 agents | `agent_runs`, `agent_messages`, `usage_records` |
| F18 Video upload, audio extraction, Whisper transcription | `VideoPage` (Repurpose tab) | `GET /video/capabilities`, `POST /video/upload`, `GET /video` | `video_service`, Groq Whisper, FFmpeg | `uploaded_videos`, `video_transcripts`, `usage_records` |
| F19 Timestamped transcript import | `VideoPage` (Repurpose tab) | `POST /video/transcript-import` | `routes/video.py` | `uploaded_videos`, `video_transcripts` |
| F20 Transcript-grounded clip analysis | `VideoPage` (Repurpose tab) | `POST /video/{id}/analyze`, `GET /video/{id}` | Orchestrator (`video_repurposing`), `VideoIntelligenceAgent` | `video_clips`, `agent_runs`, `agent_messages` |
| F21 Clip boundary editing, FFmpeg export, download | `VideoPage` (Repurpose tab) | `PATCH /video/clips/{id}`, `POST /video/clips/{id}/export`, `GET /video/clips/{id}/download` | `video_service` FFmpeg | `video_clips`, `uploaded_videos` |
| F22 Growth analytics overview and real metric logging | `AnalyticsPage` | `GET /analytics/overview`, `POST /analytics/records` | `routes/analytics.py` | `analytics_records`, `content_schedules`, `content_items` |
| F23 Performance Learning Agent | `AnalyticsPage` | `POST /analytics/learn` | Orchestrator (`performance_learning`) | `analytics_records`, `content_feedback`, `content_items`, `agent_runs` |
| F24 Demo workspace reset | `DashboardPage` | `POST /demo/reset` | `demo_service` | Demo-owned rows recreated; Hindsight clear/retain |
| F25 Offline structural preview mode | Studio/Agents/Memory | Generation endpoints with `allow_preview_fallback` | BaseAgent fallback builders | `agent_messages`, content rows |
| F26 Workspace usage and integration/health diagnostics | `DashboardPage`, `/health` | `GET /health`, `/memory/gemini-status`, `/memory/groq-status`, `/dashboard` | `dashboard_service`, Gemini/Groq clients | `memory_events`, `usage_records`, `uploaded_videos` |
| F27 Edge TTS narration | `AudioNarrationPanel` (Studio compact + Producer full) | `/audio/voices`, `/audio/generate`, `/audio/{id}/regenerate`, `/audio`, `/audio/{id}`, `/audio/{id}/file`, `DELETE /audio/{id}` | `tts_service`, `routes/audio.py`, `probe_duration_seconds` | `generated_audio`, `usage_records`, `content_items` |
| F28 Coverr search + scene extraction | `VideoProducerStudio` | `/stock-videos/capabilities`, `/stock-videos/search`, `/stock-videos/extract-scenes` | `stock_video_service` (Coverr provider, Gemini + keyword fallback, URL/SSRF validation) | None for search; selected clips stored later in `video_projects.selected_clips_json` |
| F29 AI Video Producer + assembly | `VideoProducerStudio`, Studio button, `/video` default tab | `/video-studio/capabilities`, projects CRUD, `/render`, `/file` | `routes/video_studio.py`, `video_assembly_service`, `stock_video_service.download_stock_clip_safely` | `video_projects`, `generated_audio`, `usage_records`, `content_items`, `users` |

## Appendix E — File and function traceability (quick index)

| File / module | Key symbols | Role documented in |
|---|---|---|
| `backend/app/main.py` | `lifespan`, `safe_exception_handler`, router registration | Ch. 3, 6, 11, 12 |
| `backend/app/core/config.py` | `Settings`, `_validate_production_secret`, `max_upload_bytes`, `cors_origins_list` | Ch. 6, 10, 12 |
| `backend/app/core/security.py` | `get_current_user`, `hash_password`, `verify_password`, token create/decode | Ch. 3, 6, 12 |
| `backend/app/core/rate_limit.py` | `SlidingWindowRateLimiter`, `rate_limit_dependency` | Ch. 6, 9, 11, 12 |
| `backend/app/core/logging_utils.py` | `SecretRedactingFilter`, `configure_logging` | Ch. 3, 6, 12 |
| `backend/app/workflows/orchestrator.py` | `execute_workflow`, workflow pipelines, memory recall/retain, usage | Ch. 3, 6, 9, 11 |
| `backend/app/agents/base.py` + 8 agent modules | `BaseAgent`, agent `run`/fallback builders | Ch. 3, 4, 6 |
| `backend/app/services/tts_service.py` | `EdgeTTSService.list_voices`, `_validate_parameters`, `synthesize_to_mp3`, `delete_audio_file` | Ch. 4, 5, 9, 11, 12 |
| `backend/app/services/stock_video_service.py` | `CoverrStockVideoProvider`, `StockVideoService`, `validate_external_video_url`, `verify_public_hostname_dns`, `download_stock_clip_safely`, `extract_scenes_from_script` | Ch. 4, 5, 6, 9, 11, 12 |
| `backend/app/services/video_assembly_service.py` | `compute_timeline_plan`, `build_ffmpeg_assembly_command`, `assemble_narrated_video`, `delete_assembled_video_file` | Ch. 4, 5, 6, 11, 12 |
| `backend/app/api/routes/audio.py` | `list_tts_voices`, `generate_audio`, `regenerate_audio`, `stream_or_download_audio`, `delete_generated_audio` | Ch. 4, 9 |
| `backend/app/api/routes/stock_video.py` | `search_stock_videos`, `extract_script_scenes`, `stock_video_capabilities` | Ch. 4, 9 |
| `backend/app/api/routes/video_studio.py` | `_run_background_assembly`, `_validate_selected_clips`, project CRUD, `render_video_project`, `stream_or_download_final_video` | Ch. 4, 5, 9, 11 |
| `backend/app/models/media_production.py` | `GeneratedAudio`, `VideoProject` | Ch. 8 |
| `backend/app/schemas/media_production.py` | `GenerateAudioRequest`, `RegenerateAudioRequest`, `StockVideoClipItem`, `StockVideoSearchResponse`, `ExtractScenesRequest`, `CreateVideoProjectRequest`, `UpdateVideoProjectRequest`, `VideoProjectResponse` | Ch. 8, 9 |
| `backend/alembic/versions/b4d2e8a1c7f0_add_audio_and_video_projects.py` | `upgrade`, `downgrade` creating `generated_audio`, `video_projects` | Ch. 8, 10 |
| `backend/app/tests/test_phase6_audio_tts.py` | mocked Edge TTS route/service tests | Ch. 10, App. B |
| `backend/app/tests/test_phase7_stock_video.py` | mocked Coverr search/scene/SSRF/download tests | Ch. 10, App. B |
| `backend/app/tests/test_phase8_video_assembly.py` | assembly/timeline/project tests | Ch. 10, App. B |
| `frontend/src/components/AudioNarrationPanel.tsx` | voice loading, `handleGenerateNew`, `handleRegenerateCurrent`, `handleDownload`, blob preview | Ch. 4, 6 |
| `frontend/src/components/VideoProducerStudio.tsx` | `loadWorkspace`, `persistProject`, `handleExtractScenes`, `executeSearch`, clip handlers, `handleAssembleVideo`, polling effects, final blob/download, Video Credits | Ch. 4, 6 |
| `frontend/src/pages/VideoPage.tsx` | tab state from `?tab=repurpose|producer`, Producer/Repurpose rendering | Ch. 4, 6 |
| `frontend/src/services/api.ts` | `apiClient`, `extractApiError`, `fetchAuthorizedBlobUrl`, `downloadAuthorizedFile` | Ch. 3, 6 |
| `frontend/src/test/CreatorOSPages.test.tsx`, `Phase1.test.tsx`, `VideoProducer.test.tsx` | Vitest/RTL coverage (7 tests total) | Ch. 10, App. B |
| `frontend/nginx.conf` | CSP, security headers, `/api/` proxy, upload/timeouts | Ch. 6, 10, 12 |
| `docker-compose.yml`, `backend/Dockerfile`, `frontend/Dockerfile` | Services, env, volumes, migration startup command, FFmpeg install | Ch. 6, 10, 12 |

<!-- END-APPENDIX -->
