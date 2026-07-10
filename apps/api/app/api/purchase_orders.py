from datetime import date
from io import BytesIO
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.purchase_order import (
    PurchaseOrderClose,
    PurchaseOrderCreate,
    PurchaseOrderPage,
    PurchaseOrderRead,
    PurchaseOrderReceive,
    PurchaseOrderStatus,
    PurchaseOrderUpdate,
)
from app.services.company_profiles import CompanyProfileService
from app.services.purchase_order_pdf import build_purchase_order_pdf
from app.services.purchase_orders import PurchaseOrderService

router = APIRouter(prefix="/api/purchase-orders", tags=["purchase-orders"])
PDF_ALLOWED_STATUSES = {"open", "partially_received"}
PDF_STATUS_ERROR = (
    "Purchase Order PDF is only available for Open or Partially Received purchase orders."
)


def get_company_id(
    company_id: Annotated[UUID, Header(alias="X-Company-Id")],
) -> UUID:
    return company_id


@router.get("", response_model=PurchaseOrderPage)
def list_purchase_orders(
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 50,
    date_from: date | None = None,
    date_to: date | None = None,
    search: str | None = None,
    status: PurchaseOrderStatus | None = None,
) -> PurchaseOrderPage:
    items, total = PurchaseOrderService(db).list_purchase_orders(
        company_id=company_id,
        date_from=date_from,
        date_to=date_to,
        page=page,
        page_size=page_size,
        search=search,
        status=status,
    )
    return PurchaseOrderPage(items=items, page=page, page_size=page_size, total=total)


@router.post("", response_model=PurchaseOrderRead, status_code=201)
def create_purchase_order(
    purchase_order_in: PurchaseOrderCreate,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> PurchaseOrderRead:
    return PurchaseOrderService(db).create_purchase_order(
        company_id=company_id,
        purchase_order_in=purchase_order_in,
    )


@router.get("/{purchase_order_id}", response_model=PurchaseOrderRead)
def get_purchase_order(
    purchase_order_id: UUID,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> PurchaseOrderRead:
    return PurchaseOrderService(db).get_purchase_order(
        company_id=company_id,
        purchase_order_id=purchase_order_id,
    )


@router.patch("/{purchase_order_id}", response_model=PurchaseOrderRead)
def update_purchase_order(
    purchase_order_id: UUID,
    purchase_order_in: PurchaseOrderUpdate,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> PurchaseOrderRead:
    return PurchaseOrderService(db).update_purchase_order(
        company_id=company_id,
        purchase_order_id=purchase_order_id,
        purchase_order_in=purchase_order_in,
    )


@router.post("/{purchase_order_id}/receive", response_model=PurchaseOrderRead)
def receive_purchase_order(
    purchase_order_id: UUID,
    receive_in: PurchaseOrderReceive,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
    user_id: Annotated[UUID | None, Header(alias="X-User-Id")] = None,
) -> PurchaseOrderRead:
    return PurchaseOrderService(db).receive_purchase_order(
        company_id=company_id,
        purchase_order_id=purchase_order_id,
        receive_in=receive_in,
        user_id=user_id,
    )


@router.get("/{purchase_order_id}/pdf")
def download_purchase_order_pdf(
    purchase_order_id: UUID,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> StreamingResponse:
    order = PurchaseOrderService(db).get_purchase_order_entity(
        company_id=company_id,
        purchase_order_id=purchase_order_id,
    )
    if order.status not in PDF_ALLOWED_STATUSES:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=PDF_STATUS_ERROR)

    company_profile = CompanyProfileService(db).get_or_create_profile(company_id=company_id)
    pdf_bytes = build_purchase_order_pdf(order, company_profile)
    return StreamingResponse(
        BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{order.po_id}.pdf"'},
    )


@router.post("/{purchase_order_id}/close", response_model=PurchaseOrderRead)
def close_purchase_order(
    purchase_order_id: UUID,
    close_in: PurchaseOrderClose,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> PurchaseOrderRead:
    _ = close_in
    return PurchaseOrderService(db).close_purchase_order(
        company_id=company_id,
        purchase_order_id=purchase_order_id,
    )


@router.post("/{purchase_order_id}/cancel", response_model=PurchaseOrderRead)
def cancel_purchase_order(
    purchase_order_id: UUID,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> PurchaseOrderRead:
    return PurchaseOrderService(db).cancel_purchase_order(
        company_id=company_id,
        purchase_order_id=purchase_order_id,
    )
