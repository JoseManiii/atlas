# ADR-001: Atlas Will Be Event-Driven

## Status

Accepted

## Context

Atlas is an AI-native Operations System for wholesale distributors. The system will coordinate workflows across orders, inventory, purchasing, fulfillment, exceptions, users, AI actions, and external integrations.

These workflows need durable state transitions, auditable activity, and room for asynchronous processing as the product grows.

## Decision

Atlas will use an event-driven architecture.

Important business and system state changes will be represented as events. Services, workflows, AI actions, and integrations may react to those events without tightly coupling every operation to a single synchronous request path.

## Consequences

- Events become a first-class part of the system model.
- Backend modules should avoid hiding important state changes inside isolated side effects.
- Future integrations can subscribe to or react from event streams.
- The architecture must account for idempotency, retries, ordering, observability, and failure handling.
- Early implementation can remain simple while preserving the event-driven direction.
