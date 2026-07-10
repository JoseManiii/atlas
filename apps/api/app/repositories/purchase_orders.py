from datetime import date
from uuid import UUID
from zlib import crc32

from sqlalchemy import func, or_, select, text
from sqlalchemy.orm import Session, selectinload

from app.models.purchase_order import (
    PurchaseOrder,
    PurchaseOrderLine,
    PurchaseOrderReceipt,
    PurchaseOrderReceiptLine,
)
from app.models.vendor import Vendor

PO_LOCK_NAMESPACE = 5151


class PurchaseOrderRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, purchase_order_id: UUID) -> PurchaseOrder | None:
        statement = (
            select(PurchaseOrder)
            .where(PurchaseOrder.id == purchase_order_id)
            .options(
                selectinload(PurchaseOrder.vendor),
                selectinload(PurchaseOrder.lines).selectinload(PurchaseOrderLine.product),
                selectinload(PurchaseOrder.receipts)
                .selectinload(PurchaseOrderReceipt.lines)
                .selectinload(PurchaseOrderReceiptLine.product),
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
    ) -> tuple[list[PurchaseOrder], int]:
        filters = [PurchaseOrder.company_id == company_id]
        if search:
            pattern = f"%{search.strip()}%"
            filters.append(
                or_(
                    PurchaseOrder.po_id.ilike(pattern),
                    PurchaseOrder.vendor.has(Vendor.name.ilike(pattern)),
                )
            )
        if status:
            filters.append(PurchaseOrder.status == status)
        if date_from:
            filters.append(PurchaseOrder.order_date >= date_from)
        if date_to:
            filters.append(PurchaseOrder.order_date <= date_to)

        total = self.db.scalar(select(func.count()).select_from(PurchaseOrder).where(*filters)) or 0
        statement = (
            select(PurchaseOrder)
            .where(*filters)
            .options(
                selectinload(PurchaseOrder.vendor),
                selectinload(PurchaseOrder.lines).selectinload(PurchaseOrderLine.product),
                selectinload(PurchaseOrder.receipts)
                .selectinload(PurchaseOrderReceipt.lines)
                .selectinload(PurchaseOrderReceiptLine.product),
            )
            .order_by(PurchaseOrder.po_number.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        return list(self.db.scalars(statement)), total

    def next_po_number(self, company_id: UUID) -> int:
        if self.db.bind and self.db.bind.dialect.name == "postgresql":
            self.db.execute(
                text("SELECT pg_advisory_xact_lock(:namespace, :lock_key)"),
                {"lock_key": signed_crc32(str(company_id)), "namespace": PO_LOCK_NAMESPACE},
            )
        current = self.db.scalar(
            select(func.max(PurchaseOrder.po_number)).where(PurchaseOrder.company_id == company_id)
        )
        return int(current or 0) + 1

    def create(self, purchase_order: PurchaseOrder) -> PurchaseOrder:
        self.db.add(purchase_order)
        self.db.flush()
        return purchase_order


def signed_crc32(value: str) -> int:
    checksum = crc32(value.encode("utf-8"))
    if checksum >= 2**31:
        return checksum - 2**32
    return checksum
