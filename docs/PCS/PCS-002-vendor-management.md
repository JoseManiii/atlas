# PCS-002: Vendor Management

## Status

Draft

## Summary

Vendor Management turns suppliers into first-class operational workspaces in Atlas.

Vendors remain company-scoped, soft-deletable business entities with audit fields. Product
relationships use the existing `ProductVendor` join model so Product Catalog, Purchasing, and
future Inventory capabilities can share the same supplier data layer.

## Backend Scope

Implemented API endpoints:

- `GET /vendors`
- `GET /vendors/search`
- `GET /vendors/{vendor_id}`
- `POST /vendors`
- `PUT /vendors/{vendor_id}`
- `DELETE /vendors/{vendor_id}`
- `GET /vendors/{vendor_id}/notes`
- `POST /vendors/{vendor_id}/notes`
- `PATCH /vendors/{vendor_id}/notes/{note_id}`
- `DELETE /vendors/{vendor_id}/notes/{note_id}`

Vendor list supports pagination, search, and status filtering.

Vendor Workspace response includes:

- Vendor profile and contact fields
- Products supplied through `ProductVendor`
- Vendor notes
- Demo activity timeline
- Document placeholder

## Frontend Scope

Pages:

- `/vendors`
- `/vendors/[vendorId]`

Vendor Workspace sections:

- Overview
- Contacts
- Products
- Terms
- Activity
- Notes
- Documents

The right-side `Atlas Insights` panel displays placeholder operational values only. No AI,
purchasing analytics, or inventory quantities are implemented.

## Product Polish

Capability 2.2 adds:

- Product Workspace `Atlas Insights` panel
- Improved product status badges
- Clickable product rows
- Activity timeline icons
- Global search placeholder: `Search or ask Atlas...`

## Architecture

- Controllers stay thin.
- Vendor behavior lives in `ProductService` for now because vendor-product relationships share
  Product Catalog repository infrastructure.
- Persistence lives in `ProductRepository`.
- Notes use the shared `Note` domain with `entity_type = "vendor"`.
- Inventory remains outside this capability.
