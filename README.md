# Atlas

Atlas is an AI-native Operations System for wholesale distributors.

This repository contains the production foundation for the Atlas monorepo. It intentionally avoids business logic for now.

## Structure

```text
atlas/
├── apps/
│   ├── api/        # FastAPI backend
│   └── web/        # Next.js frontend
├── packages/
│   ├── shared/     # Shared types/constants
│   └── ui/         # Shared UI components
├── docs/
│   ├── APS/
│   ├── ES/
│   └── ADR/
├── docker-compose.yml
└── README.md
```

## Prerequisites

- Python 3.12
- Node.js 20+
- npm 10+
- Docker and Docker Compose

## Environment

```bash
cp apps/api/.env.example apps/api/.env
cp apps/web/.env.example apps/web/.env.local
```

## Start PostgreSQL

```bash
docker compose up -d postgres
```

PostgreSQL runs at `localhost:5432` with database, username, and password set to `atlas`.

## Backend

```bash
cd apps/api
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

Health check:

```bash
curl http://localhost:8000/health
```

## Frontend

```bash
npm install
npm run dev
```

The web app runs at `http://localhost:3000`.

## Checks

Backend:

```bash
cd apps/api
ruff check .
pytest
```

Frontend:

```bash
npm run lint
npm run typecheck
npm run build
```

## Database Migrations

Alembic is configured in `apps/api`.

```bash
cd apps/api
alembic revision --autogenerate -m "describe change"
alembic upgrade head
```
