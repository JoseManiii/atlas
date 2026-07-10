# PO-002 Purchase Order Module Specification

Purchase Orders represent the company commitment to purchase products from vendors.

## Workflow

Vendor -> Create Purchase Order -> Receive Products -> Inventory Updated

Purchase Orders do not update inventory by themselves. Inventory changes only when receiving creates Inventory Engine receipt movements.

## Header Fields

- Purchase Order Number, generated automatically
- Vendor
- Order Date
- Expected Delivery Date
- Status
- Buyer
- Vendor Reference Number
- Payment Terms, defaulted from Vendor
- Currency
- Warehouse or Receiving Location
- Notes

## Statuses

- Open
- Partially Received
- Received
- Cancelled

Open purchase orders can be edited. Partially received purchase orders can continue receiving. Received and cancelled purchase orders are locked from editing.

## Line Fields

- Product
- Vendor SKU
- Description
- Ordered Quantity
- Received Quantity
- Remaining Quantity
- Unit Cost
- Discount
- Tax
- Line Total

## Business Rules

- Purchase Orders do not create accounting entries or invoices.
- Multiple receiving transactions are allowed for partially received Purchase Orders.
- Fully received Purchase Orders automatically move to Received.
- Cancelling is allowed only before any quantity has been received.
- Received inventory remains authoritative through Inventory Movements.
