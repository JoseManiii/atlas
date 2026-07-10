# PO-001: Purchase Orders

Atlas Purchase Orders manage purchasing intent from vendor to warehouse while staying connected to the Inventory Engine.

## Scope

- Purchase order list, filtering, creation, draft editing, detail workspace, cancellation, and receiving.
- Statuses: `draft`, `ordered`, `partially_received`, `received`, `cancelled`.
- Purchase order lines reference products and store ordered quantity, received quantity, unit cost, and line status.

## Receiving

The receiving endpoint creates Inventory Movement records of type `receipt` through the Inventory Engine. Each movement includes the product, warehouse, quantity, unit cost, source document type `purchase_order`, source purchase order ID, user, and timestamp.

## Rules

- Draft purchase orders can be edited.
- Ordered and partially received purchase orders can be received.
- Received purchase orders cannot be edited or cancelled.
- Cancelled purchase orders are retained for auditability and are never hard deleted.
