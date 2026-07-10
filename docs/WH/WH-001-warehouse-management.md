# WH-001: Warehouse Management

## Status

Draft

## Summary

Warehouse Management makes warehouses first-class operational workspaces in Atlas. The capability
connects warehouse profiles, locations/bins, inventory stored in each warehouse, activity, notes,
document placeholders, and readiness insights.

## Backend Scope

Entities expanded or added:

- `Warehouse`
- `WarehouseLocation`
- `Inventory`
- `Note`
- `Document`

Implemented API endpoints:

- `GET /warehouses`
- `GET /warehouses/search`
- `GET /warehouses/{warehouse_id}`
- `POST /warehouses`
- `PUT /warehouses/{warehouse_id}`
- `DELETE /warehouses/{warehouse_id}`
- `GET /warehouses/{warehouse_id}/inventory`
- `GET /warehouses/{warehouse_id}/locations`
- `POST /warehouses/{warehouse_id}/locations`
- `PUT /warehouses/{warehouse_id}/locations/{location_id}`
- `DELETE /warehouses/{warehouse_id}/locations/{location_id}`
- `GET /warehouses/{warehouse_id}/activity`
- `GET /warehouses/{warehouse_id}/notes`
- `POST /warehouses/{warehouse_id}/notes`
- `PUT /warehouses/{warehouse_id}/notes/{note_id}`
- `DELETE /warehouses/{warehouse_id}/notes/{note_id}`
- `GET /warehouses/{warehouse_id}/documents`

Warehouse list supports pagination, search, and status filtering.

## Frontend Scope

Pages:

- `/warehouses`
- `/warehouses/[warehouseId]`

Warehouse list uses the shared Atlas `DataTable` component with clickable rows and no Open button.

Warehouse Workspace sections:

- Overview
- Locations
- Inventory
- Receiving
- Shipping
- Activity
- Notes
- Documents

The right-side `Atlas Warehouse Insights` panel displays placeholder/demo operational readiness
values. No AI service is called.

## Architecture

- API routes stay thin.
- Warehouse behavior lives in `WarehouseService`.
- Persistence lives in `WarehouseRepository`.
- Warehouse notes use the shared `Note` domain with `entity_type = "warehouse"`.
- Warehouse documents use the shared document placeholder pattern.
- Inventory remains a separate capability, but warehouse workspaces can show warehouse-level
  inventory records and link to Inventory Detail.

## Definition of Done

- Backend migrations run.
- Backend tests pass.
- Frontend typecheck, lint, and build pass.
- Warehouses are accessible from global navigation.
- Warehouse list and workspace use real APIs when available.
- Locations can be added, edited, and archived.
- Warehouse notes can be added, edited, and deleted.
- No horizontal scrollbars or Open buttons are used in list tables.
