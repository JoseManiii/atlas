from datetime import date
from io import BytesIO
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.inventory import Inventory
from app.schemas.sales_order import (
    SalesOrderCreate,
    SalesOrderPage,
    SalesOrderRead,
    SalesOrderStatus,
    SalesOrderUpdate,
)
from app.services.company_profiles import CompanyProfileService
from app.services.sales_order_pdf import build_sales_order_pdf
from app.services.sales_orders import SalesOrderService

router = APIRouter(prefix="/api/sales-orders", tags=["sales-orders"])
PDF_ALLOWED_STATUSES = {"open", "assigned_to_route"}
PDF_STATUS_ERROR = "Sales Order PDF is only available for Open or Assigned to Route sales orders."


def get_company_id(
    company_id: Annotated[UUID, Header(alias="X-Company-Id")],
) -> UUID:
    return company_id


@router.get("", response_model=SalesOrderPage)
def list_sales_orders(
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 50,
    date_from: date | None = None,
    date_to: date | None = None,
    search: str | None = None,
    status: SalesOrderStatus | None = None,
) -> SalesOrderPage:
    items, total = SalesOrderService(db).list_sales_orders(
        company_id=company_id,
        date_from=date_from,
        date_to=date_to,
        page=page,
        page_size=page_size,
        search=search,
        status=status,
    )
    return SalesOrderPage(items=items, page=page, page_size=page_size, total=total)


@router.post("", response_model=SalesOrderRead, status_code=201)
def create_sales_order(
    sales_order_in: SalesOrderCreate,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> SalesOrderRead:
    return SalesOrderService(db).create_sales_order(
        company_id=company_id,
        sales_order_in=sales_order_in,
    )


@router.get("/{sales_order_id}", response_model=SalesOrderRead)
def get_sales_order(
    sales_order_id: UUID,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> SalesOrderRead:
    return SalesOrderService(db).get_sales_order(
        company_id=company_id,
        sales_order_id=sales_order_id,
    )


@router.get("/{sales_order_id}/pdf")
def download_sales_order_pdf(
    sales_order_id: UUID,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> StreamingResponse:
    order = SalesOrderService(db).get_sales_order_entity(
        company_id=company_id,
        sales_order_id=sales_order_id,
    )
    if order.status not in PDF_ALLOWED_STATUSES:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=PDF_STATUS_ERROR)

    company_profile = CompanyProfileService(db).get_or_create_profile(company_id=company_id)
    product_ids = [line.product_id for line in order.lines]
    inventory_by_product_id = {
        inventory.product_id: inventory.quantity_on_hand
        for inventory in db.query(Inventory).filter(
            Inventory.company_id == company_id,
            Inventory.product_id.in_(product_ids),
        )
    }
    pdf_bytes = build_sales_order_pdf(order, company_profile, inventory_by_product_id)
    return StreamingResponse(
        BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{order.sales_order_id}.pdf"'},
    )


@router.patch("/{sales_order_id}", response_model=SalesOrderRead)
def update_sales_order(
    sales_order_id: UUID,
    sales_order_in: SalesOrderUpdate,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> SalesOrderRead:
    return SalesOrderService(db).update_sales_order(
        company_id=company_id,
        sales_order_id=sales_order_id,
        sales_order_in=sales_order_in,
    )


@router.post("/{sales_order_id}/cancel", response_model=SalesOrderRead)
def cancel_sales_order(
    sales_order_id: UUID,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> SalesOrderRead:
    return SalesOrderService(db).cancel_sales_order(
        company_id=company_id,
        sales_order_id=sales_order_id,
    )
