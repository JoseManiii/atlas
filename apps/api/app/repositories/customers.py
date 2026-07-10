from uuid import UUID
from zlib import crc32

from sqlalchemy import func, or_, select, text
from sqlalchemy.orm import Session

from app.models.customer import Customer

CUSTOMER_ID_LOCK_NAMESPACE = 6262


class CustomerRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, customer_id: UUID) -> Customer | None:
        return self.db.get(Customer, customer_id)

    def list(
        self,
        *,
        company_id: UUID,
        page: int,
        page_size: int,
        payment_terms: str | None = None,
        search: str | None = None,
        status: str | None = None,
    ) -> tuple[list[Customer], int]:
        filters = [Customer.company_id == company_id]
        if search:
            pattern = f"%{search.strip()}%"
            filters.append(
                or_(
                    Customer.name.ilike(pattern),
                    Customer.contact_name.ilike(pattern),
                    Customer.phone.ilike(pattern),
                    Customer.email.ilike(pattern),
                    Customer.tax_id.ilike(pattern),
                )
            )
        if status:
            filters.append(Customer.status == status)
        if payment_terms:
            filters.append(Customer.payment_terms == payment_terms)

        total = self.db.scalar(select(func.count()).select_from(Customer).where(*filters)) or 0
        statement = (
            select(Customer)
            .where(*filters)
            .order_by(func.lower(Customer.name), Customer.customer_number)
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        return list(self.db.scalars(statement)), total

    def next_customer_number(self, company_id: UUID) -> int:
        if self.db.bind and self.db.bind.dialect.name == "postgresql":
            self.db.execute(
                text("SELECT pg_advisory_xact_lock(:namespace, :lock_key)"),
                {
                    "lock_key": signed_crc32(str(company_id)),
                    "namespace": CUSTOMER_ID_LOCK_NAMESPACE,
                },
            )

        current = self.db.scalar(
            select(func.max(Customer.customer_number)).where(Customer.company_id == company_id)
        )
        return int(current or 0) + 1

    def create(self, data: dict[str, object]) -> Customer:
        customer = Customer(**data)
        self.db.add(customer)
        self.db.flush()
        return customer

    def update(self, customer: Customer, data: dict[str, object]) -> Customer:
        for field, value in data.items():
            setattr(customer, field, value)
        self.db.flush()
        return customer


def signed_crc32(value: str) -> int:
    checksum = crc32(value.encode("utf-8"))
    if checksum >= 2**31:
        return checksum - 2**32
    return checksum
