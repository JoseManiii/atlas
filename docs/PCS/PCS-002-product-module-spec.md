# PCS-002 Product Module Specification

Products are simple Atlas master records for items that are bought, stocked, sold, manufactured, or tracked.

## Connected Workflows

- Purchase Orders select products as line items.
- Receiving Purchase Orders updates Inventory.
- Inventory quantities are read from Inventory and Inventory Movements, not edited from Product detail.

## Master Data Fields

- Product name, SKU, barcode, brand, category, unit of measure, description
- Cost, selling price
- Active or inactive status
- Track inventory, taxable
- Notes, optional image URL, optional documents

## Product List

The Product list shows product name, SKU, brand, category, cost, selling price, stock on hand, and status.

Supported filters include search, category, brand, status, low stock, and inventory tracking.

## Business Rules

- SKU remains a manual user-entered product identifier.
- Products do not have a default vendor.
- Product creation does not require a vendor relationship.
- Minimum stock and reorder quantity belong to Inventory planning, not Product creation.
- Products used in operational records cannot be archived; they should be marked inactive.
- Inactive products are excluded from new Purchase Order product selectors by default.
- Inventory quantities are not manually edited from Product pages.
