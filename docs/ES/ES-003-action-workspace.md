# ES-003: Action Workspace

## Status

Draft

## Summary

Build the first interactive workflow in Atlas. Operators can open a Priority Queue item from the Today Workspace and work through a dedicated Action Workspace.

The prototype uses static mock data only and does not connect to the backend.

## Goals

- Navigate from a Priority Queue item to a dedicated action route.
- Present the action title, priority, summary, operational impact, recommendations, timeline, notes, and workflow controls.
- Make recommended next steps selectable.
- Make notes editable in local component state.
- Support primary workflow actions: Approve, Modify, Complete, and Return.
- Keep layout responsive and reusable.

## Non-Goals

- No API integration.
- No persistence for notes or selected recommendations.
- No authentication or authorization behavior.
- No event creation.
- No backend workflow state transitions.

## User Experience

The Action Workspace should help an operator understand:

- What situation needs a decision?
- How urgent is it?
- What is the operational impact?
- What does Atlas recommend next?
- What has happened so far?
- What action should be taken now?

## Prototype Scope

Routes:

- `/` renders the Today Workspace.
- `/actions/[actionId]` renders a static Action Workspace for the selected priority item.

Core interface areas:

- Header with back navigation, priority, owner, due time, and status.
- Plain-English situation summary.
- Operational impact grid.
- Selectable recommended next steps.
- Timeline of relevant events.
- Editable notes section.
- Primary workflow controls.

## Acceptance Criteria

- Clicking a Priority Queue item opens its Action Workspace.
- The Action Workspace renders from static mock data.
- Recommended next steps are selectable.
- Notes can be edited locally.
- Approve, Modify, Complete, and Return update visible workspace state.
- The implementation uses reusable UI primitives and remains frontend-only.
