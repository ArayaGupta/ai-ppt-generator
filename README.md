# AI-Powered Intelligent Presentation Planning & Generation System

A production-oriented SaaS foundation for creating professional PowerPoint presentations from natural-language prompts. The system uses a staged intelligence pipeline: semantic understanding, reasoning, presentation planning, structured generation, validation, quality evaluation, visual planning, and PowerPoint export.

## Phase 1 status

Phase 1 establishes the deployable foundation: a FastAPI API, PostgreSQL persistence, Alembic migrations, JWT authentication, user preferences, structured logging, Docker Compose, and a Next.js frontend shell with a typed API client.

## Quick start

1. Copy `.env.example` to `.env` and replace `JWT_SECRET_KEY` and `GEMINI_API_KEY`.
2. Run `docker compose up --build`.
3. Open `http://localhost:3000`; API documentation is at `http://localhost:8000/docs`.

For local development, create a Python environment in `backend`, install `requirements.txt`, set `DATABASE_URL` for a local PostgreSQL instance, run `alembic upgrade head`, then start `uvicorn app.main:app --reload`. In `frontend`, run `npm install` followed by `npm run dev`.

## Configuration

All runtime configuration is environment based. `GEMINI_MODEL` controls the active Gemini model and defaults to `gemini-2.5-flash` in `.env.example`; application code reads it exclusively through centralized settings.

See [the living architecture document](docs/architecture.md) for the implemented module map, responsibilities, data model, and extension points.

