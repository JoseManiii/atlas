# SO-001: Sales Orders

Atlas Sales Orders manage customer demand from order entry through fulfillment.

## Scope

- Sales order list, filtering, creation, draft editing, detail workspace, cancellation, and fulfillment.
- Statuses: `draft`, `confirmed`, `partially_fulfilled`, `fulfilled`, `cancelled`.
- Sales order lines reference persisted products and store ordered quantity, fulfilled quantity, unit price, and line status.

## Persistence

Sales Orders are PostgreSQL-backed through the Atlas service and repository pattern.

API endpoints:

- `GET /api/sales-orders`
- `GET /api/sales-orders/{id}`
- `POST /api/sales-orders`
- `PATCH /api/sales-orders/{id}`
- `POST /api/sales-orders/{id}/cancel`
- `POST /api/sales-orders/{id}/fulfill`

## Rules

- Sales order numbers are generated backend-side as `SO-00001`, `SO-00002`, and so on.
- Draft sales orders can be edited.
- Confirmed and partially fulfilled sales orders can be fulfilled.
- Fulfillment creates Inventory Engine `sale` movements when inventory is available.
- Fulfilled and cancelled sales orders cannot be edited.
- Cancelled sales orders are retained for auditability and are never hard deleted.

## Clean Start

No demo sales orders are seeded by default. A clean database returns a successful empty Sales Orders list.
