# Third-Party Notices

CreatorOS AI uses open-source libraries and external APIs/SDKs. Respect all applicable license terms when distributing or deploying this software.

## Backend Dependencies (`backend/requirements.txt`)

| Package | Purpose | License (verify installed metadata) |
|---|---|---|
| `fastapi` | REST API framework | MIT License |
| `uvicorn` | ASGI server | BSD-3-Clause License |
| `sqlalchemy` | ORM and database toolkit | MIT License |
| `alembic` | Database schema migrations | MIT License |
| `pydantic` / `pydantic-settings` | Data validation and settings management | MIT License |
| `psycopg` / `psycopg-binary` | PostgreSQL database adapter | LGPL-3.0-or-later |
| `python-jose` | JWT signing and verification | MIT License |
| `bcrypt` | Password hashing | Apache-2.0 License |
| `python-multipart` | Multipart file upload parsing | Apache-2.0 License |
| `google-genai` | Official Google Gemini Python SDK | Apache-2.0 License |
| `groq` | Official Groq Python SDK (Whisper audio transcription) | Apache-2.0 License |
| `hindsight-client` | Official Hindsight Memory Python SDK | Apache-2.0 / MIT (per Vectorize package metadata) |
| `httpx` | HTTP client | BSD-3-Clause License |
| `edge-tts` | Microsoft Edge online TTS synthesis client | GPL-3.0-or-later |
| `Pillow` | Title cards, outro branding, logo scaling & watermarks | MIT-CMU (HPND) License |
| `pytest` / `pytest-asyncio` | Automated test runner | MIT / Apache-2.0 |

## Frontend Dependencies (`frontend/package.json`)

| Package | Purpose | License |
|---|---|---|
| `react` / `react-dom` | UI library | MIT License |
| `react-router-dom` | Client-side routing | MIT License |
| `axios` | HTTP client | MIT License |
| `tailwindcss` / `@tailwindcss/vite` | Utility-first CSS framework | MIT License |
| `framer-motion` | UI animations | MIT License |
| `lucide-react` | Open-source SVG icons | ISC License |
| `recharts` | Data visualization charts | MIT License |
| `vite` / `typescript` | Build tooling and type checking | MIT / Apache-2.0 |
| `vitest` / `@testing-library/*` / `jsdom` | Frontend testing | MIT License |

## External Infrastructure, Media & APIs

- **PostgreSQL / pgvector:** PostgreSQL License
- **Hindsight Memory Server (`ghcr.io/vectorize-io/hindsight`):** Vectorize open-source Hindsight license
- **Google Gemini API & Groq Whisper API:** Subject to Google API Terms of Service and Groq Terms of Service
- **Coverr Stock Video API:** Stock clips and provider metadata must preserve Coverr source attributions (`Videos by Coverr`) and comply with Coverr licensing/API terms
- **FFmpeg / FFprobe:** LGPL / GPL depending on build configuration (invoked as external CLI binaries)
