from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.inventory import InventoryDetail, InventoryPage
from app.services.inventory import InventoryService

router = APIRouter(prefix="/api/inventory", tags=["inventory"])


def get_company_id(
    company_id: Annotated[UUID, Header(alias="X-Company-Id")],
) -> UUID:
    return company_id


@router.get("", response_model=InventoryPage)
def list_inventory(
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 50,
) -> InventoryPage:
    return InventoryService(db).list_inventory(
        company_id=company_id,
        page=page,
        page_size=page_size,
    )


@router.get("/{inventory_id}", response_model=InventoryDetail)
def get_inventory(
    inventory_id: UUID,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> InventoryDetail:
    return InventoryService(db).get_inventory(company_id=company_id, inventory_id=inventory_id)
