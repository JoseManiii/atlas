from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel


class InventoryRead(BaseModel):
    id: UUID
    product_id: UUID
    product_name: str
    sku: str
    quantity_on_hand: Decimal
    average_unit_cost: Decimal
    inventory_value: Decimal
    last_received_date: datetime | None
    last_purchase_order_id: UUID | None
    last_purchase_order_number: str | None


class InventoryMovementRead(BaseModel):
    id: UUID
    occurred_at: datetime
    movement_type: str
    reference: str
    vendor_invoice_number: str
    quantity_change: Decimal
    received_unit_cost: Decimal
    average_unit_cost_after: Decimal


class InventoryDetail(InventoryRead):
    movements: list[InventoryMovementRead]


class InventoryPage(BaseModel):
    items: list[InventoryRead]
    page: int
    page_size: int
    total: int
    total_products: int
    total_units_on_hand: Decimal
    total_inventory_value: Decimal
