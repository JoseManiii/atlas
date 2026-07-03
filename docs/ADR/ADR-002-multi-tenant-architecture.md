# ADR-002: Atlas Is Multi-Tenant

## Status

Accepted

## Context

Atlas serves wholesale distributors as separate companies using a shared operations platform. Each company needs isolated users, workflows, operational data, AI actions, and integrations.

The product foundation already models `companies` and associates `users` with a `company_id`.

## Decision

Atlas will be multi-tenant.

Tenant ownership will be represented by a company boundary. Application data that belongs to a distributor must be associated with a company and accessed through that tenant context.

## Consequences

- Company context is required for tenant-owned data.
- Backend queries must enforce tenant scoping.
- API design should avoid endpoints that can accidentally cross company boundaries.
- Authentication and authorization must carry tenant context.
- Future background jobs, events, AI actions, and integrations must preserve company ownership.
- Tests should cover tenant isolation as shared workflows are introduced.
