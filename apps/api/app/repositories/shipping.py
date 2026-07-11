from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.customer import Customer
from app.models.sales_order import SalesOrder, SalesOrderLine
from app.models.shipping import ShippingRoute, ShippingRouteAssignment


class ShippingRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_route(self, route_id: UUID) -> ShippingRoute | None:
        statement = (
            select(ShippingRoute)
            .where(ShippingRoute.id == route_id)
            .options(
                selectinload(ShippingRoute.assignments)
                .selectinload(ShippingRouteAssignment.sales_order)
                .selectinload(SalesOrder.customer),
                selectinload(ShippingRoute.assignments)
                .selectinload(ShippingRouteAssignment.sales_order)
                .selectinload(SalesOrder.lines)
                .selectinload(SalesOrderLine.product),
            )
        )
        return self.db.scalar(statement)

    def list_routes(
        self,
        *,
        company_id: UUID,
        page: int,
        page_size: int,
    ) -> tuple[list[ShippingRoute], int]:
        total = (
            self.db.scalar(
                select(func.count()).select_from(ShippingRoute).where(
                    ShippingRoute.company_id == company_id
                )
            )
            or 0
        )
        statement = (
            select(ShippingRoute)
            .where(ShippingRoute.company_id == company_id)
            .options(
                selectinload(ShippingRoute.assignments)
                .selectinload(ShippingRouteAssignment.sales_order)
                .selectinload(SalesOrder.customer),
                selectinload(ShippingRoute.assignments)
                .selectinload(ShippingRouteAssignment.sales_order)
                .selectinload(SalesOrder.lines)
                .selectinload(SalesOrderLine.product),
            )
            .order_by(ShippingRoute.route_date.desc(), ShippingRoute.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        return list(self.db.scalars(statement)), total

    def list_unassigned_sales_orders(
        self,
        *,
        company_id: UUID,
        page: int,
        page_size: int,
    ) -> tuple[list[SalesOrder], int]:
        filters = [
            SalesOrder.company_id == company_id,
            SalesOrder.status == "open",
            ~SalesOrder.id.in_(
                select(ShippingRouteAssignment.sales_order_id).where(
                    ShippingRouteAssignment.company_id == company_id
                )
            ),
        ]
        total = self.db.scalar(select(func.count()).select_from(SalesOrder).where(*filters)) or 0
        statement = (
            select(SalesOrder)
            .where(*filters)
            .options(
                selectinload(SalesOrder.customer),
                selectinload(SalesOrder.lines).selectinload(SalesOrderLine.product),
            )
            .order_by(SalesOrder.order_date.asc(), SalesOrder.sales_order_number.asc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        return list(self.db.scalars(statement)), total

    def get_sales_orders_by_ids(self, sales_order_ids: list[UUID]) -> list[SalesOrder]:
        if not sales_order_ids:
            return []
        statement = (
            select(SalesOrder)
            .where(SalesOrder.id.in_(sales_order_ids))
            .options(
                selectinload(SalesOrder.customer),
                selectinload(SalesOrder.lines).selectinload(SalesOrderLine.product),
            )
        )
        return list(self.db.scalars(statement))

    def existing_assignments(self, sales_order_ids: list[UUID]) -> list[ShippingRouteAssignment]:
        if not sales_order_ids:
            return []
        statement = select(ShippingRouteAssignment).where(
            ShippingRouteAssignment.sales_order_id.in_(sales_order_ids)
        )
        return list(self.db.scalars(statement))

    def max_route_sequence(self, route_id: UUID) -> int:
        return (
            self.db.scalar(
                select(func.max(ShippingRouteAssignment.sequence)).where(
                    ShippingRouteAssignment.route_id == route_id
                )
            )
            or 0
        )

    def create_route(self, route: ShippingRoute) -> ShippingRoute:
        self.db.add(route)
        self.db.flush()
        return route


def _customer_name_filter(pattern: str):
    return SalesOrder.customer.has(Customer.name.ilike(pattern))
