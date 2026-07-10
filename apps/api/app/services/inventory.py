from decimal import Decimal
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories.inventory import InventoryRepository
from app.schemas.inventory import (
    InventoryDetail,
    InventoryMovementRead,
    InventoryPage,
    InventoryRead,
)


class InventoryService:
    def __init__(self, db: Session) -> None:
        self.inventory = InventoryRepository(db)

    def list_inventory(self, *, company_id: UUID, page: int, page_size: int) -> InventoryPage:
        records, total = self.inventory.list(company_id=company_id, page=page, page_size=page_size)
        items = [serialize_inventory(record) for record in records]
        total_products, total_units_on_hand, total_inventory_value = self.inventory.summary(
            company_id=company_id
        )
        return InventoryPage(
            items=items,
            page=page,
            page_size=page_size,
            total=total,
            total_products=total_products,
            total_units_on_hand=Decimal(total_units_on_hand),
            total_inventory_value=Decimal(total_inventory_value).quantize(Decimal("0.01")),
        )

    def get_inventory(self, *, company_id: UUID, inventory_id: UUID) -> InventoryDetail:
        record = self.inventory.get(company_id=company_id, inventory_id=inventory_id)
        if record is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Inventory record not found",
            )
        read = serialize_inventory(record)
        return InventoryDetail(
            **read.model_dump(),
            movements=[
                InventoryMovementRead(
                    id=movement.id,
                    occurred_at=movement.occurred_at,
                    movement_type=movement.movement_type,
                    reference=movement.purchase_order.po_id,
                    vendor_invoice_number=movement.vendor_invoice_number,
                    quantity_change=movement.quantity_change,
                    received_unit_cost=movement.received_unit_cost,
                    average_unit_cost_after=movement.average_unit_cost_after,
                )
                for movement in record.movements
            ],
        )


def serialize_inventory(record) -> InventoryRead:
    inventory_value = (record.quantity_on_hand * record.average_unit_cost).quantize(
        Decimal("0.01")
    )
    return InventoryRead(
        id=record.id,
        product_id=record.product_id,
        product_name=record.product.name,
        sku=record.product.sku,
        quantity_on_hand=record.quantity_on_hand,
        average_unit_cost=record.average_unit_cost,
        inventory_value=inventory_value,
        last_received_date=record.last_received_date,
        last_purchase_order_id=record.last_purchase_order_id,
        last_purchase_order_number=record.last_purchase_order.po_id
        if record.last_purchase_order
        else None,
    )
