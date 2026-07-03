from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.warehouse import Warehouse


class WarehouseRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_for_company(self, company_id: UUID) -> list[Warehouse]:
        statement = (
            select(Warehouse).where(Warehouse.company_id == company_id).order_by(Warehouse.name)
        )
        return list(self.db.scalars(statement))

    def get_for_company(self, company_id: UUID, warehouse_id: UUID) -> Warehouse | None:
        statement = select(Warehouse).where(
            Warehouse.company_id == company_id,
            Warehouse.id == warehouse_id,
        )
        return self.db.scalar(statement)

    def create(self, data: dict[str, object]) -> Warehouse:
        warehouse = Warehouse(**data)
        self.db.add(warehouse)
        self.db.commit()
        self.db.refresh(warehouse)
        return warehouse

    def update(self, warehouse: Warehouse, data: dict[str, object]) -> Warehouse:
        for field, value in data.items():
            setattr(warehouse, field, value)
        self.db.commit()
        self.db.refresh(warehouse)
        return warehouse
