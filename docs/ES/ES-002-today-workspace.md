# ES-002: Today Workspace

## Status

Draft

## Summary

Create a polished frontend prototype for the Atlas Today workspace.

The Today workspace is the operator's daily command surface. It summarizes current operational health, highlights priority work, exposes exceptions, and presents AI-prepared actions for review.

## Goals

- Deliver a polished, responsive Next.js and Tailwind CSS prototype.
- Use static mock data only.
- Build reusable UI components that are compatible with the shadcn/ui structure.
- Focus on operational clarity for wholesale distributors.
- Make the first viewport useful as a working application surface.

## Non-Goals

- No API integration.
- No authentication integration.
- No persistent state.
- No event bus integration.
- No production AI workflow execution.

## User Experience

The Today workspace should help an operator answer:

- What needs attention right now?
- Which customers, orders, vendors, or inventory issues are at risk?
- What AI-prepared work can be reviewed quickly?
- What are the next operating checkpoints for the day?

## Prototype Scope

The prototype includes:

- Workspace header with company context and search affordance.
- Sidebar navigation for core operations areas.
- KPI cards for daily operational health.
- Priority queue for time-sensitive work.
- Exception watchlist table.
- AI action queue.
- Day plan timeline.

## Design Principles

- Dense but readable operational UI.
- Quiet visual hierarchy.
- Responsive layout across mobile, tablet, and desktop.
- Cards only for meaningful information containers.
- Reusable primitives for buttons, badges, and cards.

## Acceptance Criteria

- Home page renders the Today workspace prototype.
- Prototype uses static mock data.
- UI is responsive and avoids API calls.
- Reusable UI components exist under `apps/web/src/components/ui`.
- Today workspace lives under `apps/web/src/features/today`.
