# AR-001: Invoice Foundation

Atlas recognizes the downstream billing path as:

`Sales Order -> Invoice -> Credit Order -> Payment`

## Principles

- Creating a Sales Order records customer demand only.
- Sales Order creation must not reduce inventory.
- Inventory impact belongs to a fulfillment/invoicing workflow, not simple order entry.
- Invoice will become the billing document and will eventually support downloadable Invoice PDFs.
- Credit Orders and Payments are future downstream modules.

## Current Sprint Boundary

This sprint adds the foundation note and keeps the Sales Order workflow ready for future Invoice integration without introducing a premature Invoice UI.
