from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.vendor import Vendor
from app.schemas.vendor import (
    PaymentTerms,
    VendorCreate,
    VendorPage,
    VendorRead,
    VendorStatus,
    VendorUpdate,
)
from app.services.vendors import VendorService

router = APIRouter(prefix="/api/vendors", tags=["vendors"])


def get_company_id(
    company_id: Annotated[UUID, Header(alias="X-Company-Id")],
) -> UUID:
    return company_id


@router.get("", response_model=VendorPage)
def list_vendors(
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 50,
    payment_terms: PaymentTerms | None = None,
    search: str | None = None,
    status: VendorStatus | None = None,
) -> VendorPage:
    vendors, total = VendorService(db).list_vendors(
        company_id=company_id,
        page=page,
        page_size=page_size,
        payment_terms=payment_terms,
        search=search,
        status=status,
    )
    return VendorPage(items=vendors, page=page, page_size=page_size, total=total)


@router.post("", response_model=VendorRead, status_code=201)
def create_vendor(
    vendor_in: VendorCreate,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> Vendor:
    return VendorService(db).create_vendor(company_id=company_id, vendor_in=vendor_in)


@router.get("/{vendor_id}", response_model=VendorRead)
def get_vendor(
    vendor_id: UUID,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> Vendor:
    return VendorService(db).get_vendor(company_id=company_id, vendor_id=vendor_id)


@router.patch("/{vendor_id}", response_model=VendorRead)
def update_vendor(
    vendor_id: UUID,
    vendor_in: VendorUpdate,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> Vendor:
    return VendorService(db).update_vendor(
        company_id=company_id,
        vendor_id=vendor_id,
        vendor_in=vendor_in,
    )
