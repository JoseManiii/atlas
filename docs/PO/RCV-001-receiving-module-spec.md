# RCV-001 Receiving Module Specification

Receiving records products physically received from vendors and is the point where purchased goods enter inventory.

## Workflow

Purchase Order -> Receive Products -> Update Inventory -> Update Purchase Order Status

Purchase Orders do not update inventory. Receiving records post receipt movements through the Inventory Engine.

## Statuses

- Open
- Posted
- Cancelled

Open receiving records can be cancelled before posting. Posted receiving records are locked and preserve inventory movement history. Cancelled receiving records do not affect inventory.

## Business Rules

- Receiving pulls line items from the selected Purchase Order.
- Partial receiving is allowed.
- Receiving more than the remaining Purchase Order quantity is blocked.
- Posting Receiving increases stock on hand and creates immutable receipt movements.
- Posting Receiving updates the Purchase Order to Partially Received or Received.
- Receiving does not create invoices, payments, sales orders, or customer records.

## Inventory Traceability

Posted movements are linked to:

- Product
- Purchase Order through the Receiving record
- Receiving record
- Vendor through the Receiving record
- Warehouse
- User
- Timestamp
