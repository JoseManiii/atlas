# APS-002 Workflow Reset

Atlas Phase 1 resets the product direction around the Magic Supplies purchasing and inventory workflow.

Current focus:

Vendors + Products -> Purchase Orders -> Inventory.

Customers, Sales Orders, Shipping, Invoicing, Credit Memos, Accounts Receivable, and Reports remain downstream ERP capabilities, but they are not the current operational focus.

## Preserved Foundation

- FastAPI, SQLAlchemy, Alembic, PostgreSQL, and the repository/service pattern remain the backend foundation.
- Next.js, shared Atlas shell, shared detail page components, shared drawers, shared tables, and shared document upload/download remain the frontend foundation.
- The existing document system remains available, but the current workflow centers on purchasing and inventory documents.

## Corrected Workflow

- Vendors are simple supplier master records used when creating Purchase Orders.
- Products are simple item master records used when creating Purchase Orders.
- Purchase Orders are the first real operational transaction.
- Vendor selection happens inside the Purchase Order.
- Product selection happens inside the Purchase Order.
- Receiving is handled inside the Purchase Order workflow.
- Receiving Purchase Orders updates Inventory.
- Inventory is the result of received Purchase Order quantities and is traceable back to Purchase Orders.

## Removed Assumptions

- Vendors do not use preferred-vendor logic.
- Products do not use default-vendor logic.
- Products do not own minimum stock or reorder quantity setup.
- Product creation does not require vendor relationships.
- Receiving is not exposed as a separate navigation module in the current UI.

## Development Data Reset

Use the reset script to clear local operational records and uploaded files:

```bash
./scripts/reset-dev-data.sh
```

The reset removes operational records from:

- Products
- Vendors
- Purchase Orders and lines
- Inventory and inventory movements
- Downstream records if they exist locally
- Documents and uploaded files
- Notes, events, and actions

The reset recreates only the required local baseline:

- Atlas Local Company
- Local Operator user

Demo operational records are not loaded unless explicitly requested with the demo seed command.
