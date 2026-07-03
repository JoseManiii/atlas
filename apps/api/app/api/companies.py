from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.company import Company
from app.models.user import User
from app.models.warehouse import Warehouse
from app.schemas.company import CompanyCreate, CompanyRead, CompanyUpdate
from app.schemas.user import UserRead, UserUpdate
from app.schemas.warehouse import WarehouseCreate, WarehouseRead, WarehouseUpdate
from app.services.companies import CompanyService
from app.services.users import UserService
from app.services.warehouses import WarehouseService

router = APIRouter(prefix="/companies", tags=["companies"])


@router.get("", response_model=list[CompanyRead])
def list_companies(db: Annotated[Session, Depends(get_db)]) -> list[Company]:
    return CompanyService(db).list_companies()


@router.post("", response_model=CompanyRead, status_code=status.HTTP_201_CREATED)
def create_company(company_in: CompanyCreate, db: Annotated[Session, Depends(get_db)]) -> Company:
    return CompanyService(db).create_company(company_in)


@router.get("/{company_id}", response_model=CompanyRead)
def get_company(company_id: UUID, db: Annotated[Session, Depends(get_db)]) -> Company:
    return CompanyService(db).get_company(company_id)


@router.patch("/{company_id}", response_model=CompanyRead)
def update_company(
    company_id: UUID,
    company_in: CompanyUpdate,
    db: Annotated[Session, Depends(get_db)],
) -> Company:
    return CompanyService(db).update_company(company_id, company_in)


@router.get("/{company_id}/users", response_model=list[UserRead])
def list_company_users(company_id: UUID, db: Annotated[Session, Depends(get_db)]) -> list[User]:
    return UserService(db).list_company_users(company_id)


@router.get("/{company_id}/users/{user_id}", response_model=UserRead)
def get_company_user(
    company_id: UUID,
    user_id: UUID,
    db: Annotated[Session, Depends(get_db)],
) -> User:
    return UserService(db).get_company_user(company_id, user_id)


@router.patch("/{company_id}/users/{user_id}", response_model=UserRead)
def update_company_user(
    company_id: UUID,
    user_id: UUID,
    user_in: UserUpdate,
    db: Annotated[Session, Depends(get_db)],
) -> User:
    return UserService(db).update_company_user(company_id, user_id, user_in)


@router.get("/{company_id}/warehouses", response_model=list[WarehouseRead])
def list_company_warehouses(
    company_id: UUID,
    db: Annotated[Session, Depends(get_db)],
) -> list[Warehouse]:
    return WarehouseService(db).list_company_warehouses(company_id)


@router.post(
    "/{company_id}/warehouses",
    response_model=WarehouseRead,
    status_code=status.HTTP_201_CREATED,
)
def create_company_warehouse(
    company_id: UUID,
    warehouse_in: WarehouseCreate,
    db: Annotated[Session, Depends(get_db)],
) -> Warehouse:
    return WarehouseService(db).create_company_warehouse(company_id, warehouse_in)


@router.get("/{company_id}/warehouses/{warehouse_id}", response_model=WarehouseRead)
def get_company_warehouse(
    company_id: UUID,
    warehouse_id: UUID,
    db: Annotated[Session, Depends(get_db)],
) -> Warehouse:
    return WarehouseService(db).get_company_warehouse(company_id, warehouse_id)


@router.patch("/{company_id}/warehouses/{warehouse_id}", response_model=WarehouseRead)
def update_company_warehouse(
    company_id: UUID,
    warehouse_id: UUID,
    warehouse_in: WarehouseUpdate,
    db: Annotated[Session, Depends(get_db)],
) -> Warehouse:
    return WarehouseService(db).update_company_warehouse(company_id, warehouse_id, warehouse_in)
