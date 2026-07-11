from decimal import Decimal
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.sales_order import SalesOrder
from app.models.shipping import ShippingRoute, ShippingRouteAssignment
from app.repositories.shipping import ShippingRepository
from app.schemas.shipping import (
    ShippingRouteAssign,
    ShippingRouteCreate,
    ShippingRouteDetail,
    ShippingRouteReorder,
    ShippingRouteSummary,
    ShippingRouteUpdate,
    ShippingSalesOrderRead,
)
from app.services.sales_orders import inventory_average_costs, sales_order_profitability


class ShippingService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.shipping = ShippingRepository(db)

    def list_unassigned_sales_orders(
        self,
        *,
        company_id: UUID,
        page: int,
        page_size: int,
    ) -> tuple[list[ShippingSalesOrderRead], int]:
        orders, total = self.shipping.list_unassigned_sales_orders(
            company_id=company_id,
            page=page,
            page_size=page_size,
        )
        average_costs = inventory_average_costs(self.db, company_id=company_id, orders=orders)
        return [serialize_sales_order(order, average_costs=average_costs) for order in orders], total

    def list_routes(
        self,
        *,
        company_id: UUID,
        page: int,
        page_size: int,
    ) -> tuple[list[ShippingRouteSummary], int]:
        routes, total = self.shipping.list_routes(
            company_id=company_id,
            page=page,
            page_size=page_size,
        )
        average_costs = inventory_average_costs(
            self.db,
            company_id=company_id,
            orders=[assignment.sales_order for route in routes for assignment in route.assignments],
        )
        return [serialize_route_summary(route, average_costs=average_costs) for route in routes], total

    def create_route(
        self,
        *,
        company_id: UUID,
        route_in: ShippingRouteCreate,
    ) -> ShippingRouteDetail:
        route = ShippingRoute(
            company_id=company_id,
            route_name=route_in.route_name,
            route_date=route_in.route_date,
            status=route_in.status,
            notes=route_in.notes,
        )
        self.shipping.create_route(route)
        self.db.commit()
        return self.get_route(company_id=company_id, route_id=route.id)

    def get_route(self, *, company_id: UUID, route_id: UUID) -> ShippingRouteDetail:
        route = self._get_route(company_id=company_id, route_id=route_id)
        average_costs = inventory_average_costs(
            self.db,
            company_id=company_id,
            orders=[assignment.sales_order for assignment in route.assignments],
        )
        return serialize_route_detail(route, average_costs=average_costs)

    def update_route(
        self,
        *,
        company_id: UUID,
        route_id: UUID,
        route_in: ShippingRouteUpdate,
    ) -> ShippingRouteDetail:
        route = self._get_route(company_id=company_id, route_id=route_id)
        if route.status != "open":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Only Open routes can be edited.",
            )

        route.route_name = route_in.route_name
        route.route_date = route_in.route_date
        route.status = route_in.status
        route.notes = route_in.notes
        self.db.commit()
        return self.get_route(company_id=company_id, route_id=route.id)

    def delete_route(self, *, company_id: UUID, route_id: UUID) -> None:
        route = self._get_route(company_id=company_id, route_id=route_id)
        if route.status == "cancelled":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Cancelled routes cannot be deleted.",
            )

        for assignment in route.assignments:
            if assignment.sales_order.status == "assigned_to_route":
                assignment.sales_order.status = "open"

        self.db.delete(route)
        self.db.commit()

    def assign_sales_orders(
        self,
        *,
        company_id: UUID,
        route_id: UUID,
        assign_in: ShippingRouteAssign,
    ) -> ShippingRouteDetail:
        route = self._get_route(company_id=company_id, route_id=route_id)
        if route.status != "open":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Only Open routes can receive sales orders.",
            )

        sales_order_ids = unique_ids(assign_in.sales_order_ids)
        orders = self.shipping.get_sales_orders_by_ids(sales_order_ids)
        orders_by_id = {order.id: order for order in orders}
        if len(orders_by_id) != len(sales_order_ids) or any(
            order.company_id != company_id or order.status != "open" for order in orders
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Only Open sales orders can be assigned to routes.",
            )

        if self.shipping.existing_assignments(sales_order_ids):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Sales orders already assigned to a route cannot be reassigned.",
            )

        next_sequence = self.shipping.max_route_sequence(route.id) + 1
        for sales_order_id in sales_order_ids:
            order = orders_by_id[sales_order_id]
            route.assignments.append(
                ShippingRouteAssignment(
                    company_id=company_id,
                    sales_order_id=order.id,
                    sequence=next_sequence,
                    assigned_total=sales_order_profitability(order)["revenue"],
                )
            )
            order.status = "assigned_to_route"
            next_sequence += 1

        self.db.commit()
        return self.get_route(company_id=company_id, route_id=route.id)

    def reorder_sales_orders(
        self,
        *,
        company_id: UUID,
        route_id: UUID,
        reorder_in: ShippingRouteReorder,
    ) -> ShippingRouteDetail:
        route = self._get_route(company_id=company_id, route_id=route_id)
        if route.status != "open":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Only Open routes can be reordered.",
            )

        requested_ids = unique_ids(reorder_in.sales_order_ids)
        assignments_by_order_id = {
            assignment.sales_order_id: assignment for assignment in route.assignments
        }
        if set(requested_ids) != set(assignments_by_order_id):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Route order must include every assigned sales order exactly once.",
            )

        for sequence, sales_order_id in enumerate(requested_ids, start=1):
            assignments_by_order_id[sales_order_id].sequence = sequence

        self.db.commit()
        return self.get_route(company_id=company_id, route_id=route.id)

    def _get_route(self, *, company_id: UUID, route_id: UUID) -> ShippingRoute:
        route = self.shipping.get_route(route_id)
        if route is None or route.company_id != company_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Route not found",
            )
        return route


def serialize_route_summary(
    route: ShippingRoute,
    *,
    average_costs: dict[UUID, Decimal] | None = None,
) -> ShippingRouteSummary:
    average_costs = average_costs or {}
    order_summaries = [
        sales_order_profitability(assignment.sales_order, average_costs=average_costs)
        for assignment in route.assignments
    ]
    return ShippingRouteSummary(
        id=route.id,
        company_id=route.company_id,
        route_name=route.route_name,
        route_date=route.route_date,
        status=route.status,
        notes=route.notes,
        assigned_order_count=len(route.assignments),
        customers_in_route=len(
            {assignment.sales_order.customer_id for assignment in route.assignments}
        ),
        total_route_value=sum((summary["revenue"] for summary in order_summaries), Decimal("0")),
        total_route_profit=sum((summary["profit"] for summary in order_summaries), Decimal("0")),
        created_at=route.created_at,
        updated_at=route.updated_at,
    )


def serialize_route_detail(
    route: ShippingRoute,
    *,
    average_costs: dict[UUID, Decimal] | None = None,
) -> ShippingRouteDetail:
    average_costs = average_costs or {}
    summary = serialize_route_summary(route, average_costs=average_costs)
    return ShippingRouteDetail(
        **summary.model_dump(),
        sales_orders=[
            serialize_sales_order(
                assignment.sales_order,
                average_costs=average_costs,
                sequence=assignment.sequence,
            )
            for assignment in sorted(route.assignments, key=lambda assignment: assignment.sequence)
        ],
    )


def serialize_sales_order(
    order: SalesOrder,
    *,
    average_costs: dict[UUID, Decimal] | None = None,
    sequence: int | None = None,
) -> ShippingSalesOrderRead:
    profitability = sales_order_profitability(order, average_costs=average_costs)
    return ShippingSalesOrderRead(
        id=order.id,
        customer_id=order.customer_id,
        sales_order_id=order.sales_order_id,
        customer_name=order.customer.name,
        customer_po_number=order.customer_po_number,
        order_date=order.order_date,
        total=profitability["revenue"],
        profit=profitability["profit"],
        margin_percent=profitability["margin_percent"],
        sequence=sequence,
    )

def unique_ids(ids: list[UUID]) -> list[UUID]:
    seen: set[UUID] = set()
    unique: list[UUID] = []
    for item_id in ids:
        if item_id in seen:
            continue
        seen.add(item_id)
        unique.append(item_id)
    return unique
