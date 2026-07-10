# APS-003 Vendor Module Specification

Vendors are simple supplier master records for products and services purchased by Atlas.

## Connected Workflows

- Purchase Orders are created for active vendors.
- Purchase Order receiving history is derived from receipt inventory movements.
- Accounts Payable integration is reserved for a future workflow.

## Master Data Fields

- Vendor name, vendor code, active or inactive status
- Vendor type, tax ID/EIN, website, primary currency, payment terms
- Primary contact name, position, email, phone, mobile
- Street, city, state, ZIP, country
- Internal notes and documents

## Vendor List

The Vendor list shows vendor name, contact, phone, email, payment terms, open purchase orders, and status.

Supported filters include search, status, vendor type, payment terms, and country.

## Detail Tabs

- Overview
- Purchase Orders
- Receiving History
- Documents
- Activity Log

## Business Rules

- Inactive vendors are excluded from new Purchase Order vendor selectors by default.
- Vendors do not use preferred-vendor logic.
- Vendors do not require product attachment.
- Vendors with Purchase Orders cannot be archived; they should be marked inactive.
- Historical Purchase Orders keep the vendor information captured at the time of the transaction.
