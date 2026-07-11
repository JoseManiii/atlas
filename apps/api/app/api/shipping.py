from io import BytesIO
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.inventory import Inventory
from app.schemas.shipping import (
    ShippingRouteAssign,
    ShippingRouteCreate,
    ShippingRouteDetail,
    ShippingRoutePage,
    ShippingRouteReorder,
    ShippingRouteUpdate,
    ShippingUnassignedSalesOrderPage,
)
from app.services.company_profiles import CompanyProfileService
from app.services.shipping import ShippingService
from app.services.shipping_pdf import build_route_pdf_package

router = APIRouter(prefix="/api/shipping", tags=["shipping"])
ROUTE_PDF_CANCELLED_ERROR = "Route PDF is not available for cancelled routes."
ROUTE_PDF_EMPTY_ERROR = "Route has no sales orders to export."


def get_company_id(
    company_id: Annotated[UUID, Header(alias="X-Company-Id")],
) -> UUID:
    return company_id


@router.get("/unassigned-sales-orders", response_model=ShippingUnassignedSalesOrderPage)
def list_unassigned_sales_orders(
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 50,
) -> ShippingUnassignedSalesOrderPage:
    items, total = ShippingService(db).list_unassigned_sales_orders(
        company_id=company_id,
        page=page,
        page_size=page_size,
    )
    return ShippingUnassignedSalesOrderPage(
        items=items,
        page=page,
        page_size=page_size,
        total=total,
    )


@router.get("/routes", response_model=ShippingRoutePage)
def list_routes(
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 50,
) -> ShippingRoutePage:
    items, total = ShippingService(db).list_routes(
        company_id=company_id,
        page=page,
        page_size=page_size,
    )
    return ShippingRoutePage(items=items, page=page, page_size=page_size, total=total)


@router.post("/routes", response_model=ShippingRouteDetail, status_code=201)
def create_route(
    route_in: ShippingRouteCreate,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> ShippingRouteDetail:
    return ShippingService(db).create_route(company_id=company_id, route_in=route_in)


@router.get("/routes/{route_id}", response_model=ShippingRouteDetail)
def get_route(
    route_id: UUID,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> ShippingRouteDetail:
    return ShippingService(db).get_route(company_id=company_id, route_id=route_id)


@router.patch("/routes/{route_id}", response_model=ShippingRouteDetail)
def update_route(
    route_id: UUID,
    route_in: ShippingRouteUpdate,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> ShippingRouteDetail:
    return ShippingService(db).update_route(
        company_id=company_id,
        route_id=route_id,
        route_in=route_in,
    )


@router.delete("/routes/{route_id}", status_code=204)
def delete_route(
    route_id: UUID,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> None:
    ShippingService(db).delete_route(company_id=company_id, route_id=route_id)


@router.get("/routes/{route_id}/pdf")
def download_route_pdf(
    route_id: UUID,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> StreamingResponse:
    service = ShippingService(db)
    route = service._get_route(company_id=company_id, route_id=route_id)
    if route.status == "cancelled":
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=ROUTE_PDF_CANCELLED_ERROR)
    if not route.assignments:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=ROUTE_PDF_EMPTY_ERROR)

    company_profile = CompanyProfileService(db).get_or_create_profile(company_id=company_id)
    product_ids = [
        line.product_id
        for assignment in route.assignments
        for line in assignment.sales_order.lines
    ]
    inventory_by_product_id = {
        inventory.product_id: inventory.quantity_on_hand
        for inventory in db.query(Inventory).filter(
            Inventory.company_id == company_id,
            Inventory.product_id.in_(product_ids),
        )
    }
    pdf_bytes = build_route_pdf_package(route, company_profile, inventory_by_product_id)
    return StreamingResponse(
        BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="route-{route.route_name}.pdf"',
        },
    )


@router.post("/routes/{route_id}/assign", response_model=ShippingRouteDetail)
def assign_sales_orders(
    route_id: UUID,
    assign_in: ShippingRouteAssign,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> ShippingRouteDetail:
    return ShippingService(db).assign_sales_orders(
        company_id=company_id,
        route_id=route_id,
        assign_in=assign_in,
    )


@router.patch("/routes/{route_id}/sequence", response_model=ShippingRouteDetail)
def reorder_sales_orders(
    route_id: UUID,
    reorder_in: ShippingRouteReorder,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> ShippingRouteDetail:
    return ShippingService(db).reorder_sales_orders(
        company_id=company_id,
        route_id=route_id,
        reorder_in=reorder_in,
    )
