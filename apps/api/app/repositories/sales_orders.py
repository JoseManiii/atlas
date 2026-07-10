from datetime import date
from uuid import UUID
from zlib import crc32

from sqlalchemy import func, or_, select, text
from sqlalchemy.orm import Session, selectinload

from app.models.customer import Customer
from app.models.sales_order import SalesOrder, SalesOrderLine

SALES_ORDER_LOCK_NAMESPACE = 7373


class SalesOrderRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, sales_order_id: UUID) -> SalesOrder | None:
        statement = (
            select(SalesOrder)
            .where(SalesOrder.id == sales_order_id)
            .options(
                selectinload(SalesOrder.customer),
                selectinload(SalesOrder.lines).selectinload(SalesOrderLine.product),
            )
        )
        return self.db.scalar(statement)

    def list(
        self,
        *,
        company_id: UUID,
        date_from: date | None = None,
        date_to: date | None = None,
        page: int,
        page_size: int,
        search: str | None = None,
        status: str | None = None,
    ) -> tuple[list[SalesOrder], int]:
        filters = [SalesOrder.company_id == company_id]
        if search:
            pattern = f"%{search.strip()}%"
            filters.append(
                or_(
                    SalesOrder.sales_order_id.ilike(pattern),
                    SalesOrder.customer_po_number.ilike(pattern),
                    SalesOrder.customer.has(Customer.name.ilike(pattern)),
                )
            )
        if status:
            filters.append(SalesOrder.status == status)
        if date_from:
            filters.append(SalesOrder.order_date >= date_from)
        if date_to:
            filters.append(SalesOrder.order_date <= date_to)

        total = self.db.scalar(select(func.count()).select_from(SalesOrder).where(*filters)) or 0
        statement = (
            select(SalesOrder)
            .where(*filters)
            .options(
                selectinload(SalesOrder.customer),
                selectinload(SalesOrder.lines).selectinload(SalesOrderLine.product),
            )
            .order_by(SalesOrder.sales_order_number.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        return list(self.db.scalars(statement)), total

    def next_sales_order_number(self, company_id: UUID) -> int:
        if self.db.bind and self.db.bind.dialect.name == "postgresql":
            self.db.execute(
                text("SELECT pg_advisory_xact_lock(:namespace, :lock_key)"),
                {
                    "lock_key": signed_crc32(str(company_id)),
                    "namespace": SALES_ORDER_LOCK_NAMESPACE,
                },
            )

        current = self.db.scalar(
            select(func.max(SalesOrder.sales_order_number)).where(
                SalesOrder.company_id == company_id
            )
        )
        return int(current or 0) + 1

    def create(self, sales_order: SalesOrder) -> SalesOrder:
        self.db.add(sales_order)
        self.db.flush()
        return sales_order


def signed_crc32(value: str) -> int:
    checksum = crc32(value.encode("utf-8"))
    if checksum >= 2**31:
        return checksum - 2**32
    return checksum
