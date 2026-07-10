# INV-002: Inventory Engine

## Status

Draft

## Summary

The Inventory Engine is the authoritative stock ledger for Atlas. Every inventory-changing workflow
must call the engine instead of updating inventory balances directly.

Inventory is tracked per company, product, and warehouse. Atlas does not maintain global product
quantity as a source of truth.

## Inventory Lifecycle

1. A module requests an inventory action such as receipt, sale, transfer, return, production, or
   adjustment.
2. The Inventory Engine validates company, product, warehouse, user, quantity, and source document.
3. The engine locks or creates the relevant warehouse inventory record.
4. The engine calculates quantity before and quantity after.
5. The engine updates the inventory balance and status.
6. The engine creates an immutable `InventoryMovement` record.
7. Inventory and movement are committed in a single database transaction.

If a correction is required, Atlas creates a reversing or adjustment movement. Existing movements
are never updated or deleted.

## Movement Types

Supported movement types:

- `receipt`
- `sale`
- `transfer_in`
- `transfer_out`
- `inventory_adjustment`
- `cycle_count`
- `return_in`
- `return_out`
- `production_consumption`
- `production_output`

Movement types are represented by the `InventoryMovementType` enum.

## Movement Record

Each movement records:

- Product
- Warehouse
- Movement type
- Signed quantity
- Quantity before
- Quantity after
- Unit cost
- Total cost
- Reference type
- Reference ID
- Reason
- User
- Notes
- Timestamp
- Created and updated audit fields

## Service Responsibilities

`InventoryEngineService` owns inventory-changing behavior:

- `receive_inventory`
- `issue_inventory`
- `transfer_inventory`
- `adjust_inventory`
- `reserve_inventory` stub
- `release_reservation` stub

API routes, Purchasing, Sales, Manufacturing, Returns, and future modules should call these service
methods. They should not duplicate quantity calculations.

## API

Movement history:

- `GET /inventory/products/{product_id}/movements`
- `GET /inventory/warehouses/{warehouse_id}/movements`

Inventory actions:

- `POST /inventory/receipts`
- `POST /inventory/adjustments`
- `POST /inventory/transfers`

Inventory action requests require:

- `X-Company-Id`
- `X-User-Id`
- source `reference_type`
- source `reference_id`

Anonymous inventory actions are rejected.

## Performance

Movement history is paginated and filtered in the database. Indexes support company/product/time,
company/warehouse/time, company/type/time, and reference lookups.

Movement APIs support pagination, movement type filtering, and ascending or descending timestamp
sorting.
