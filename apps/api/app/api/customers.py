from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.customer import Customer
from app.schemas.customer import (
    CustomerCreate,
    CustomerPage,
    CustomerRead,
    CustomerStatus,
    CustomerUpdate,
    PaymentTerms,
)
from app.services.customers import CustomerService

router = APIRouter(prefix="/api/customers", tags=["customers"])


def get_company_id(
    company_id: Annotated[UUID, Header(alias="X-Company-Id")],
) -> UUID:
    return company_id


@router.get("", response_model=CustomerPage)
def list_customers(
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 50,
    payment_terms: PaymentTerms | None = None,
    search: str | None = None,
    status: CustomerStatus | None = None,
) -> CustomerPage:
    customers, total = CustomerService(db).list_customers(
        company_id=company_id,
        page=page,
        page_size=page_size,
        payment_terms=payment_terms,
        search=search,
        status=status,
    )
    return CustomerPage(items=customers, page=page, page_size=page_size, total=total)


@router.post("", response_model=CustomerRead, status_code=201)
def create_customer(
    customer_in: CustomerCreate,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> Customer:
    return CustomerService(db).create_customer(company_id=company_id, customer_in=customer_in)


@router.get("/{customer_id}", response_model=CustomerRead)
def get_customer(
    customer_id: UUID,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> Customer:
    return CustomerService(db).get_customer(company_id=company_id, customer_id=customer_id)


@router.patch("/{customer_id}", response_model=CustomerRead)
def update_customer(
    customer_id: UUID,
    customer_in: CustomerUpdate,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> Customer:
    return CustomerService(db).update_customer(
        company_id=company_id,
        customer_id=customer_id,
        customer_in=customer_in,
    )
