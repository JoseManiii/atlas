from decimal import Decimal
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.customer import Customer
from app.models.product import Product
from app.models.sales_order import SalesOrder, SalesOrderLine
from app.repositories.sales_orders import SalesOrderRepository
from app.schemas.sales_order import SalesOrderCreate, SalesOrderRead, SalesOrderUpdate


class SalesOrderService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.sales_orders = SalesOrderRepository(db)

    def list_sales_orders(
        self,
        *,
        company_id: UUID,
        date_from,
        date_to,
        page: int,
        page_size: int,
        search: str | None = None,
        status: str | None = None,
    ) -> tuple[list[SalesOrderRead], int]:
        orders, total = self.sales_orders.list(
            company_id=company_id,
            date_from=date_from,
            date_to=date_to,
            page=page,
            page_size=page_size,
            search=search,
            status=status,
        )
        return [serialize_sales_order(order) for order in orders], total

    def get_sales_order(self, *, company_id: UUID, sales_order_id: UUID) -> SalesOrderRead:
        order = self._get_order(company_id=company_id, sales_order_id=sales_order_id)
        return serialize_sales_order(order)

    def get_sales_order_entity(self, *, company_id: UUID, sales_order_id: UUID) -> SalesOrder:
        return self._get_order(company_id=company_id, sales_order_id=sales_order_id)

    def create_sales_order(
        self,
        *,
        company_id: UUID,
        sales_order_in: SalesOrderCreate,
    ) -> SalesOrderRead:
        customer = self._get_active_customer(company_id, sales_order_in.customer_id)
        self._validate_active_products(company_id, sales_order_in.lines)

        sales_order_number = self.sales_orders.next_sales_order_number(company_id)
        order = SalesOrder(
            company_id=company_id,
            sales_order_number=sales_order_number,
            sales_order_id=f"{sales_order_number:05d}",
            customer_id=customer.id,
            customer_po_number=sales_order_in.customer_po_number,
            order_date=sales_order_in.order_date,
            status="open",
            notes=sales_order_in.notes,
        )
        replace_lines(order, sales_order_in.lines)

        try:
            self.sales_orders.create(order)
            self.db.commit()
            self.db.refresh(order)
            return self.get_sales_order(company_id=company_id, sales_order_id=order.id)
        except IntegrityError as exc:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Sales Order number conflict. Please retry.",
            ) from exc

    def update_sales_order(
        self,
        *,
        company_id: UUID,
        sales_order_id: UUID,
        sales_order_in: SalesOrderUpdate,
    ) -> SalesOrderRead:
        order = self._get_order(company_id=company_id, sales_order_id=sales_order_id)
        if order.status != "open":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Only Open sales orders can be edited.",
            )
        customer = self._get_active_customer(company_id, sales_order_in.customer_id)
        self._validate_active_products(company_id, sales_order_in.lines)

        order.customer_id = customer.id
        order.customer_po_number = sales_order_in.customer_po_number
        order.order_date = sales_order_in.order_date
        order.notes = sales_order_in.notes
        order.lines.clear()
        replace_lines(order, sales_order_in.lines)
        self.db.commit()
        return self.get_sales_order(company_id=company_id, sales_order_id=order.id)

    def cancel_sales_order(self, *, company_id: UUID, sales_order_id: UUID) -> SalesOrderRead:
        order = self._get_order(company_id=company_id, sales_order_id=sales_order_id)
        if order.status != "open":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Only Open sales orders can be cancelled.",
            )
        order.status = "cancelled"
        self.db.commit()
        return self.get_sales_order(company_id=company_id, sales_order_id=order.id)

    def _get_order(self, *, company_id: UUID, sales_order_id: UUID) -> SalesOrder:
        order = self.sales_orders.get(sales_order_id)
        if order is None or order.company_id != company_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Sales Order not found",
            )
        return order

    def _get_active_customer(self, company_id: UUID, customer_id: UUID) -> Customer:
        customer = self.db.get(Customer, customer_id)
        if customer is None or customer.company_id != company_id or customer.status != "active":
            raise HTTPException(status_code=422, detail="Active customer is required.")
        return customer

    def _validate_active_products(self, company_id: UUID, lines) -> None:
        product_ids = [line.product_id for line in lines]
        products = {
            product.id: product
            for product in self.db.query(Product).filter(
                Product.company_id == company_id,
                Product.id.in_(product_ids),
                Product.status == "active",
            )
        }
        if len(products) != len(set(product_ids)):
            raise HTTPException(
                status_code=422,
                detail="All Sales Order lines require active products.",
            )


def replace_lines(order: SalesOrder, lines) -> None:
    for index, line_in in enumerate(lines, start=1):
        order.lines.append(
            SalesOrderLine(
                line_number=index,
                product_id=line_in.product_id,
                quantity_ordered=line_in.quantity_ordered,
                sales_price=line_in.sales_price,
            )
        )


def serialize_sales_order(order: SalesOrder) -> SalesOrderRead:
    total = Decimal("0")
    lines = []
    for line in order.lines:
        line_total = line.quantity_ordered * line.sales_price
        total += line_total
        lines.append(
            {
                "id": line.id,
                "line_number": line.line_number,
                "product_id": line.product_id,
                "product_name": line.product.name,
                "sku": line.product.sku,
                "unit_type": line.product.unit_type,
                "quantity_ordered": line.quantity_ordered,
                "sales_price": line.sales_price,
                "line_total": line_total,
            }
        )

    return SalesOrderRead(
        id=order.id,
        company_id=order.company_id,
        sales_order_number=order.sales_order_number,
        sales_order_id=order.sales_order_id,
        customer_id=order.customer_id,
        customer_name=order.customer.name,
        customer_po_number=order.customer_po_number,
        order_date=order.order_date,
        status=order.status,
        notes=order.notes,
        lines=lines,
        total=total,
        created_at=order.created_at,
        updated_at=order.updated_at,
    )
