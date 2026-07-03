# ES-001: Atlas Foundation

## Status

Draft

## Summary

Establish the production foundation for Atlas, an AI-native Operations System for wholesale distributors.

This spec covers the initial monorepo structure, core backend and frontend foundations, first tenant-owned data models, and the first user journey:

```text
Login -> Create Company -> Today
```

## Goals

- Create a clear monorepo foundation for backend, frontend, shared packages, database ownership, documentation, Docker, and CI.
- Establish the first backend entities: `companies` and `users`.
- Provide health and foundation API endpoints.
- Create the first frontend flow from login to company creation to the Today workspace.
- Preserve architectural direction without implementing distributor-specific business logic yet.

## Non-Goals

- No order, inventory, purchasing, fulfillment, or accounting workflows.
- No production authentication implementation.
- No AI agent orchestration.
- No event bus implementation.
- No tenant billing or subscription logic.

## Architecture Decisions

This spec follows:

- [ADR-001: Atlas Will Be Event-Driven](../ADR/ADR-001-event-driven-architecture.md)
- [ADR-002: Atlas Is Multi-Tenant](../ADR/ADR-002-multi-tenant-architecture.md)
- [ADR-003: Business Logic Lives In Services](../ADR/ADR-003-business-logic-lives-in-services.md)

## Backend Scope

The backend is a FastAPI application in `apps/api`.

Required foundation:

- `GET /health`
- `POST /companies`
- `GET /companies/{id}`
- `POST /users`
- `GET /me`

Initial tables:

- `companies`
- `users`

Business logic should move into `app/services` as workflow behavior grows. API routes should remain thin.

## Frontend Scope

The frontend is a Next.js application in `apps/web`.

Initial flow:

```text
Login
  ↓
Create Company
  ↓
Today
```

The flow is allowed to be placeholder-backed until authentication and persistence are completed.

## Data Model

### companies

- `id`
- `name`
- `industry`
- `currency`
- `timezone`
- `created_at`
- `updated_at`

### users

- `id`
- `company_id`
- `first_name`
- `last_name`
- `email`
- `password_hash`
- `role`
- `status`

## Acceptance Criteria

- Monorepo structure exists for `apps`, `packages`, `docs`, `docker`, and `.github`.
- Backend app compiles and exposes the listed foundation endpoints.
- Alembic migrations define `companies` and `users`.
- Frontend home page presents the Login -> Create Company -> Today flow.
- ADRs 001 through 003 exist and are linked from this spec.
