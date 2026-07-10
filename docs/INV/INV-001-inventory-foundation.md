# INV-001: Inventory Foundation

## Status

Draft

## Summary

Inventory Foundation introduces company-scoped inventory visibility for Atlas. It connects
products, warehouses, inventory balances, movements, replenishment policy, notes, and document
placeholders into a dedicated Inventory Workspace.

Inventory remains separate from Product Catalog. The Product Workspace can show operational policy,
but stock quantities and inventory transactions live in this capability.

## Backend Scope

Entities expanded:

- `Inventory`
- `InventoryMovement`
- `Note`

Implemented API endpoints:

- `GET /api/inventory` (`/inventory` remains available for compatibility)
- `GET /api/inventory/{inventory_id}` (`/inventory/{inventory_id}` remains available for compatibility)
- `GET /inventory/{inventory_id}/notes`
- `POST /inventory/{inventory_id}/notes`
- `PATCH /inventory/{inventory_id}/notes/{note_id}`
- `DELETE /inventory/{inventory_id}/notes/{note_id}`

Inventory list supports:

- Pagination with `page` and `page_size`
- Search by SKU, product name, warehouse, or status with `search`
- Status filtering with `status`

Inventory Workspace response includes:

- Overview fields for product, warehouse, on-hand, allocated, available, average cost, inventory
  value, and days of supply
- Warehouse fields for bin locations, cycle count date, last receipt, and last shipment
- Replenishment fields for preferred vendor, lead time, reorder point, reorder quantity, safety
  stock, and coverage target
- Purchase history and vendor history from purchase order lines
- Sales velocity from recent sales order lines
- Inventory transactions from inventory movements
- Inventory event timeline
- Notes through the shared `Note` domain with `entity_type = "inventory"`
- Document placeholders only

## Frontend Scope

Pages:

- `/inventory`
- `/inventory/[inventoryId]`

Inventory list shows:

- Summary cards for Total SKUs, Low Stock, Out of Stock, Overstock, and Inventory Value
- Search
- Clickable inventory rows with SKU, product, warehouse, quantities, reorder policy, days of
  supply, and status

Inventory Workspace sections:

- Overview
- Warehouse
- Replenishment
- Purchase History
- Sales Velocity
- Transactions
- Activity
- Notes
- Documents

The right-side `Atlas Inventory Insights` panel displays placeholder operational values only. AI
recommendations are label-level placeholders and do not call an AI service.

## Architecture

- API routes stay thin.
- Inventory behavior lives in `InventoryService`.
- Persistence lives in `InventoryRepository`.
- Inventory notes use the shared note API pattern.
- Demo seed data can explicitly create one realistic demo inventory record with movements,
  warehouse fields, replenishment policy, and an inventory note. It is not loaded during
  normal local startup.
- Purchasing analytics and inventory planning engines are intentionally deferred.

## Definition of Done

- Backend migrations run.
- Backend tests pass.
- Frontend typecheck, lint, and build pass.
- Inventory list is accessible from global navigation.
- Inventory detail pages are navigable.
- Inventory notes can be added, edited, and deleted.
- Documentation is updated.
