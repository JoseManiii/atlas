# PCS-001: Product Catalog

## Status

Draft

## Summary

Build the first production-ready business capability in Atlas: Product Catalog.

The Product Catalog manages company-owned products and their vendor sourcing relationships. Inventory quantities remain a separate capability.

Capability 2.1 elevates the catalog into a Product Workspace with overview,
procurement, operational policy, activity, notes, and document placeholder sections.

## Backend Scope

Entities:

- `Product`
- `Vendor`
- `ProductVendor`

Implemented API endpoints:

- `GET /companies/{company_id}/products`
- `POST /companies/{company_id}/products`
- `GET /companies/{company_id}/products/{product_id}`
- `GET /companies/{company_id}/products/{product_id}/workspace`
- `PATCH /companies/{company_id}/products/{product_id}`
- `DELETE /companies/{company_id}/products/{product_id}`
- `GET /companies/{company_id}/products/{product_id}/notes`
- `POST /companies/{company_id}/products/{product_id}/notes`
- `PATCH /companies/{company_id}/products/{product_id}/notes/{note_id}`
- `DELETE /companies/{company_id}/products/{product_id}/notes/{note_id}`
- `GET /companies/{company_id}/vendors`
- `POST /companies/{company_id}/vendors`
- `GET /companies/{company_id}/products/{product_id}/vendors`
- `POST /companies/{company_id}/products/{product_id}/vendors`
- `PATCH /companies/{company_id}/products/{product_id}/vendors/{product_vendor_id}`
- `DELETE /companies/{company_id}/products/{product_id}/vendors/{product_vendor_id}`

Product list supports:

- Pagination with `page` and `page_size`
- Search by SKU, product name, brand, category, or preferred vendor with `search`
- Status filtering with `status`

Product Workspace fields include:

- SKU, name, brand, category, barcode, status, and unit of measure
- Primary warehouse, safety stock threshold, reorder policy, and coverage target
- Preferred and alternate vendors, lead time, MOQ, package multiple, and standard cost
- Product notes through the generic `Note` domain
- Chronological activity generated from product audit and catalog state
- Document placeholders only; upload is intentionally deferred

## Frontend Scope

Pages:

- `/products`
- `/products/[productId]`
- `/previews/products`

The Product Workspace has six sections:

- Overview
- Procurement
- Operations
- Activity
- Notes
- Documents

Procurement contains product-vendor management for vendor SKUs, costs, lead times, and primary vendor selection.

Global navigation now uses the Atlas capability framework:

- Dashboard
- Products
- Inventory
- Purchasing
- Sales
- Customers
- Vendors
- Warehouses
- Actions
- Settings

## Architecture

- API routes stay thin.
- Product business behavior lives in `ProductService`.
- Persistence lives in `ProductRepository`.
- Frontend product API calls live in `product-api.ts`.
- Frontend uses existing Atlas UI primitives.
- Inventory quantities are deliberately excluded from this capability.

## Definition of Done

- Backend tests pass.
- Frontend typecheck, lint, and build pass.
- Product list supports search.
- Product Workspace is navigable across all six sections.
- Create/Edit product dialogs exist.
- Vendor management exists.
- Product notes can be added, edited, and deleted.
- Documents show the no-documents placeholder.
- Documentation is updated.

## Frontend Data Integration

The Product Catalog frontend now prefers backend API data wherever endpoints exist:

- Product search and pagination use `GET /companies/{company_id}/products`.
- Product list preferred vendor and operational metrics hydrate from product workspace APIs.
- Product Workspace uses `GET /companies/{company_id}/products/{product_id}/workspace`.
- Create/edit product, vendor assignment, and note management use backend mutations.

Mock product data remains only as an offline fallback for local preview when the API is not running.
