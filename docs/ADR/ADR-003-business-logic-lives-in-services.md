# ADR-003: Business Logic Lives In Services

## Status

Accepted

## Context

Atlas will coordinate operational workflows across users, companies, orders, inventory, purchasing, events, AI actions, and integrations. As the system grows, business rules need a consistent home so API routes, repositories, and background jobs do not duplicate or scatter behavior.

## Decision

Business logic in Atlas will live in services.

API routes should handle request and response concerns. Repositories should handle persistence concerns. Services should coordinate business rules, workflow decisions, validation that depends on domain state, and calls across repositories, events, actions, and AI modules.

## Consequences

- Route handlers should stay thin.
- Repositories should not contain workflow decisions.
- Services become the primary unit for business behavior and related tests.
- Background jobs and API routes can reuse the same service logic.
- Service boundaries should follow meaningful business capabilities rather than technical convenience.
