from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.product import Product
from app.schemas.product import (
    ProductCreate,
    ProductPage,
    ProductRead,
    ProductStatus,
    ProductUpdate,
    UnitType,
)
from app.services.products import ProductService

router = APIRouter(prefix="/api/products", tags=["products"])


def get_company_id(
    company_id: Annotated[UUID, Header(alias="X-Company-Id")],
) -> UUID:
    return company_id


@router.get("", response_model=ProductPage)
def list_products(
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 50,
    brand: str | None = None,
    category: str | None = None,
    search: str | None = None,
    status: ProductStatus | None = None,
    unit_type: UnitType | None = None,
) -> ProductPage:
    products, total = ProductService(db).list_products(
        brand=brand,
        category=category,
        company_id=company_id,
        page=page,
        page_size=page_size,
        search=search,
        status=status,
        unit_type=unit_type,
    )
    return ProductPage(items=products, page=page, page_size=page_size, total=total)


@router.post("", response_model=ProductRead, status_code=201)
def create_product(
    product_in: ProductCreate,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> Product:
    return ProductService(db).create_product(company_id=company_id, product_in=product_in)


@router.get("/{product_id}", response_model=ProductRead)
def get_product(
    product_id: UUID,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> Product:
    return ProductService(db).get_product(company_id=company_id, product_id=product_id)


@router.patch("/{product_id}", response_model=ProductRead)
def update_product(
    product_id: UUID,
    product_in: ProductUpdate,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> Product:
    return ProductService(db).update_product(
        company_id=company_id,
        product_id=product_id,
        product_in=product_in,
    )
