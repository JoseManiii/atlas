from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.warehouse import Warehouse
from app.repositories.companies import CompanyRepository
from app.repositories.warehouses import WarehouseRepository
from app.schemas.warehouse import WarehouseCreate, WarehouseUpdate


class WarehouseService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.companies = CompanyRepository(db)
        self.warehouses = WarehouseRepository(db)

    def list_company_warehouses(self, company_id: UUID) -> list[Warehouse]:
        self._ensure_company(company_id)
        return self.warehouses.list_for_company(company_id)

    def get_company_warehouse(self, company_id: UUID, warehouse_id: UUID) -> Warehouse:
        self._ensure_company(company_id)
        warehouse = self.warehouses.get_for_company(company_id, warehouse_id)
        if warehouse is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Warehouse not found")
        return warehouse

    def create_company_warehouse(
        self,
        company_id: UUID,
        warehouse_in: WarehouseCreate,
    ) -> Warehouse:
        self._ensure_company(company_id)
        data = warehouse_in.model_dump()
        data["company_id"] = company_id

        try:
            return self.warehouses.create(data)
        except IntegrityError as exc:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Warehouse code already exists for this company",
            ) from exc

    def update_company_warehouse(
        self,
        company_id: UUID,
        warehouse_id: UUID,
        warehouse_in: WarehouseUpdate,
    ) -> Warehouse:
        warehouse = self.get_company_warehouse(company_id, warehouse_id)
        data = warehouse_in.model_dump(exclude_unset=True)
        if not data:
            return warehouse

        try:
            return self.warehouses.update(warehouse, data)
        except IntegrityError as exc:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Warehouse update conflicts with existing data",
            ) from exc

    def _ensure_company(self, company_id: UUID) -> None:
        if self.companies.get(company_id) is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found")
