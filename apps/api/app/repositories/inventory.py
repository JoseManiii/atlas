from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.inventory import Inventory, InventoryMovement


class InventoryRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_for_product(self, *, company_id: UUID, product_id: UUID) -> Inventory | None:
        return self.db.scalar(
            select(Inventory).where(
                Inventory.company_id == company_id,
                Inventory.product_id == product_id,
            )
        )

    def get(self, *, company_id: UUID, inventory_id: UUID) -> Inventory | None:
        return self.db.scalar(
            select(Inventory)
            .where(
                Inventory.company_id == company_id,
                Inventory.id == inventory_id,
            )
            .options(
                selectinload(Inventory.product),
                selectinload(Inventory.last_purchase_order),
                selectinload(Inventory.movements).selectinload(InventoryMovement.purchase_order),
            )
        )

    def list(self, *, company_id: UUID, page: int, page_size: int) -> tuple[list[Inventory], int]:
        total = self.db.scalar(
            select(func.count()).select_from(Inventory).where(Inventory.company_id == company_id)
        ) or 0
        statement = (
            select(Inventory)
            .where(Inventory.company_id == company_id)
            .options(selectinload(Inventory.product), selectinload(Inventory.last_purchase_order))
            .order_by(Inventory.updated_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        return list(self.db.scalars(statement)), total

    def summary(self, *, company_id: UUID) -> tuple[int, object, object]:
        total_products = self.db.scalar(
            select(func.count()).select_from(Inventory).where(Inventory.company_id == company_id)
        ) or 0
        total_units = self.db.scalar(
            select(func.coalesce(func.sum(Inventory.quantity_on_hand), 0)).where(
                Inventory.company_id == company_id
            )
        )
        total_value = self.db.scalar(
            select(
                func.coalesce(func.sum(Inventory.quantity_on_hand * Inventory.average_unit_cost), 0)
            ).where(Inventory.company_id == company_id)
        )
        return total_products, total_units, total_value
