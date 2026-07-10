# Atlas

Atlas is an operational ERP foundation for wholesale distributors.

This repository contains the clean foundation for the Atlas monorepo. The app
currently exposes only blank modules for Dashboard, Vendors, Products, Purchase
Orders, and Inventory so workflows can be designed and approved step by step.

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
│   ├── AR/
│   ├── ES/
│   ├── INV/
│   ├── PCS/
│   ├── SO/
│   ├── WH/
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
cp -n apps/api/.env.example apps/api/.env
cp -n apps/web/.env.example apps/web/.env.local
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
cd ../..
./scripts/dev-backend.sh
```

`./scripts/dev-backend.sh` does not load demo data. The foundation starts clean.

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
cd ../..
./scripts/test-backend.sh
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

## Reset Local Development Data

To reset local operational records while preserving only the baseline local
company/user, run:

```bash
./scripts/reset-dev-data.sh
```

This removes local operational records and uploaded files. Workflow-specific
records should be introduced only after the corresponding module is approved.
