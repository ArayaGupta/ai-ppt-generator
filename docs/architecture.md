# Living architecture

This document is synchronized with the implemented system. It records current behavior, not aspirational components.

## System boundary

```text
Next.js client -> /api/v1 FastAPI -> service layer -> repositories -> PostgreSQL
                         |               |
                         |               -> provider/engine interfaces (Phase 2)
                         -> SSE job stream (Phase 4)
```

## Implemented in Phase 1

| Component | Location | Responsibility |
| --- | --- | --- |
| Configuration | `backend/app/core/config.py` | Validates all environment-driven settings, including `GEMINI_MODEL`. |
| Application factory | `backend/app/main.py` | FastAPI initialization, CORS, routers, error handlers, and request logging. |
| Database | `backend/app/database/` | Async SQLAlchemy engine, sessions, declarative metadata, and Alembic integration. |
| Domain models | `backend/app/models/` | UUID-based users, refresh sessions, user preferences, presentations, slides, themes, jobs, audit records, and history. |
| Repositories | `backend/app/repositories/` | Persistence boundary for users and refresh sessions. |
| Services | `backend/app/services/auth_service.py` | Registration, credential verification, refresh-token rotation, logout, and profile management. |
| Security | `backend/app/core/security.py` | bcrypt password hashing and signed JWT access/refresh tokens. |
| HTTP APIs | `backend/app/api/v1/` | Versioned health, authentication, and current-user routes with Pydantic contracts. |
| Schema migration | `backend/alembic/versions/20260726_0001_phase_one_foundation.py` | Creates the normalized Phase 1 PostgreSQL schema. |
| Frontend integration | `frontend/src/lib/` | Axios client with token refresh and typed authentication API. |

## Dependency direction

HTTP routes depend on services. Services depend on repository contracts/implementations and core utilities. Repositories depend on SQLAlchemy models. Database models never depend on HTTP or frontend concerns. Future intelligence and presentation engines will be called by application services, not API routes.

## Data model

`users` owns one `user_preferences` row and many `refresh_sessions`, `presentations`, `generation_jobs`, `audit_records`, and `presentation_history` records. A `presentation` owns ordered `slides` and an optional `presentation_blueprint`. All identifiers are UUIDs. User-facing entities have UTC timestamps; presentations support soft deletion through `deleted_at`.

## Security model

Passwords are bcrypt hashes. Access tokens are short-lived JWTs. Refresh tokens are independently signed JWTs and persisted as SHA-256 digests; rotation revokes the prior session. The client keeps access tokens in memory and uses an HTTP-only refresh cookie. CORS permits only the configured frontend URL.

## Configuration

Pydantic Settings loads `.env`. `LLM_PROVIDER` and `GEMINI_MODEL` are configuration values, not literals spread through modules. `GEMINI_MODEL=gemini-2.5-flash` is the documented default and can be upgraded by changing the environment only.

## Implemented API surface

All routes are versioned under `/api/v1` and return a `{ "data": ... }` envelope on success.

| Route | Behavior |
| --- | --- |
| `GET /health` | Database-aware health response. |
| `POST /auth/register` | Creates a user and default preferences. |
| `POST /auth/login` | Issues an in-memory access token and HTTP-only refresh cookie. |
| `POST /auth/refresh` | Rotates the persisted refresh session and returns a new access token. |
| `POST /auth/logout` | Revokes the current refresh session and clears its cookie. |
| `GET/PATCH /users/me` | Reads or updates the authenticated profile. |
| `POST /users/me/change-password` | Verifies the current password before changing it. |

## Phase 1 verification record

| Check | Status | Evidence or local command |
| --- | --- | --- |
| Python source syntax | Verified | `python -m compileall -q backend/app backend/alembic` completed successfully. |
| Placeholder/forbidden-ML scan | Fixed | Removed the only no-op `pass` statement from the declarative base. No TODOs, `NotImplementedError`, Random Forest, or scikit-learn references remain. |
| Imports and dependency direction | Verified | API routes reference services; services reference repositories/core; repository and model imports are acyclic by inspection. Frontend alias imports map to `src/*` through `tsconfig.json`. |
| Gemini model configurability | Verified | `GEMINI_MODEL` appears only in centralized settings and `.env.example`; the default is `gemini-2.5-flash`. |
| Docker file consistency | Fixed | Added `frontend/public/.gitkeep`, satisfying the frontend Dockerfile `COPY public` instruction. |
| Backend startup and dependency imports | Pending local verification | Prerequisite: Python 3.12 and `python -m pip install -r backend/requirements.txt`. Run `cd backend && alembic upgrade head && uvicorn app.main:app --reload`. Expected: Uvicorn serves `GET /api/v1/health` with `{"data":{"status":"healthy"}}`. |
| Migration execution | Pending local verification | Prerequisite: PostgreSQL and a `.env` copied from `.env.example`. Run `cd backend && alembic upgrade head`. Expected: revision `20260726_0001` applies and creates the Phase 1 tables. |
| Authentication integration | Pending local verification | After startup, register with `POST /api/v1/auth/register`, log in with `POST /api/v1/auth/login`, call `GET /api/v1/users/me` with the bearer token, then call `/auth/refresh`. Expected: profile retrieval succeeds and refresh rotates the refresh session. |
| Frontend type/build | Pending local verification | Prerequisite: Node.js 22+. Run `cd frontend && npm ci && npm run build`. Expected: Next.js exits with code 0 and emits `.next/`. |
| Compose validation and container startup | Pending local verification | Prerequisite: Docker Desktop. Run `docker compose config` then `docker compose up --build`. Expected: PostgreSQL becomes healthy; Alembic runs; backend is on port 8000 and frontend on port 3000. |

## Extension points scheduled for later phases

- Provider interfaces and Gemini implementation: Phase 2
- Reasoning, semantic, planning, content validation, and quality engines: Phase 2
- Visual/theme/layout/PPTX engines: Phase 3
- Job streaming, presentation APIs, and complete editor integration: Phase 4
