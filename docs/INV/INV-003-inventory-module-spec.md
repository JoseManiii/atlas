# INV-003: Inventory Module Specification

## Purpose

Inventory provides a real-time stock view by product and warehouse. It is not the source of truth for operational transactions. Inventory quantities are the result of approved movements from Receiving, Shipping, Adjustments, Returns, Manufacturing, or future modules.

## Current Record Shape

Each inventory record represents one product in one warehouse and exposes:

- SKU
- Product name
- Warehouse
- Quantity on hand
- Quantity allocated
- Quantity available
- Quantity on order
- Minimum stock
- Reorder quantity
- Inventory value
- Last movement date

Inventory quantities must not be edited from the Inventory screen.

## Movement Rules

Every stock change must create an immutable inventory movement. Receiving increases inventory. Shipping, adjustments, returns, and future manufacturing flows should use the same movement-led approach.

Movement history must remain auditable and traceable to source documents through reference type, reference ID, warehouse, user, and timestamp.

## User Experience

The Inventory list uses the shared Atlas table pattern with no action column. Row click opens the Inventory Detail page.

The detail page includes:

- Overview
- Movement History
- Purchase History
- Sales History
- Documents
- Activity

Missing history displays empty states. No demo rows or placeholder transaction records should appear.

## Alerts

Inventory should display clear alerts for:

- Low stock
- Out of stock
- Negative inventory
- Reorder needed

These alerts must be calculated from real persisted inventory data.
