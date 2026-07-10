from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.vendor import Vendor


class VendorRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, vendor_id: UUID) -> Vendor | None:
        return self.db.get(Vendor, vendor_id)

    def list(
        self,
        *,
        company_id: UUID,
        page: int,
        page_size: int,
        payment_terms: str | None = None,
        search: str | None = None,
        status: str | None = None,
    ) -> tuple[list[Vendor], int]:
        filters = [Vendor.company_id == company_id]
        if search:
            pattern = f"%{search.strip()}%"
            filters.append(
                or_(
                    Vendor.vendor_id.ilike(pattern),
                    Vendor.name.ilike(pattern),
                    Vendor.contact_name.ilike(pattern),
                )
            )
        if status:
            filters.append(Vendor.status == status)
        if payment_terms:
            filters.append(Vendor.payment_terms == payment_terms)

        total = self.db.scalar(select(func.count()).select_from(Vendor).where(*filters)) or 0
        statement = (
            select(Vendor)
            .where(*filters)
            .order_by(Vendor.vendor_number)
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        return list(self.db.scalars(statement)), total

    def next_vendor_number(self, company_id: UUID) -> int:
        if self.db.bind and self.db.bind.dialect.name == "postgresql":
            return int(self.db.scalar(select(func.nextval("vendor_number_seq"))) or 1)

        current = self.db.scalar(
            select(func.max(Vendor.vendor_number)).where(Vendor.company_id == company_id)
        )
        return int(current or 0) + 1

    def create(self, data: dict[str, object]) -> Vendor:
        vendor = Vendor(**data)
        self.db.add(vendor)
        self.db.flush()
        return vendor

    def update(self, vendor: Vendor, data: dict[str, object]) -> Vendor:
        for field, value in data.items():
            setattr(vendor, field, value)
        self.db.flush()
        return vendor
