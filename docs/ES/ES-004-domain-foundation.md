# ES-004: Domain Foundation

## Status

Draft

## Summary

Implement the Atlas core domain foundation for wholesale distribution operations.

This backend-only slice defines the first durable domain model, migration path, seed data, and tests. It does not implement UI or AI behavior.

## Scope

Entities:

- Company
- User
- Warehouse
- Product
- Vendor
- ProductVendor
- Customer
- Inventory
- InventoryMovement
- PurchaseOrder
- PurchaseOrderLine
- SalesOrder
- SalesOrderLine
- Action
- Event
- Note
- Document

## Modeling Rules

- UUID primary keys are used for every entity.
- Company is the tenant root.
- Every tenant-owned business entity includes `company_id`.
- Audited entities include `created_at`, `updated_at`, `created_by`, and `updated_by`.
- Mutable business records include `deleted_at` for soft deletion.
- Append-style records such as `Event` and `InventoryMovement` are not soft deleted.
- Business logic belongs in services.
- Persistence logic belongs in repositories.
- API endpoints must remain thin.

## Core Relationships

- A company has users, warehouses, products, vendors, and customers.
- Products can be linked to vendors through `ProductVendor`.
- Inventory belongs to a company, warehouse, and product.
- Inventory movements reference inventory, warehouse, and product.
- Purchase orders belong to vendors and warehouses.
- Purchase order lines belong to purchase orders and products.
- Sales orders belong to customers and warehouses.
- Sales order lines belong to sales orders and products.
- Actions, events, notes, and documents can reference domain entities through `entity_type` and `entity_id`.

## Seed Data

The demo seed creates one company with:

- One admin user
- One warehouse
- One product
- One vendor
- One customer
- One product-vendor relationship
- One inventory record
- One inventory movement
- One purchase order and line
- One sales order and line
- One action
- One event
- One note
- One document

Run demo seed data explicitly after migrations only when a showcase dataset is needed:

```bash
cd apps/api
python -m app.db.seed
```

Normal development and reset testing should leave the database empty unless a test
creates records directly.

## Verification

Required checks:

- Backend starts successfully.
- Alembic migration SQL generates successfully.
- PostgreSQL migrations run successfully when Postgres is available.
- Tests pass.
- Seed data loads correctly.

Current automated tests cover:

- Model relationships
- Company-scoped CRUD
- Audit fields
- Uniqueness conflicts
- Demo seed loading
