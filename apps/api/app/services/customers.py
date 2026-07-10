from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.company import Company
from app.models.customer import Customer
from app.repositories.customers import CustomerRepository
from app.schemas.customer import CustomerCreate, CustomerUpdate


class CustomerService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.customers = CustomerRepository(db)

    def list_customers(
        self,
        *,
        company_id: UUID,
        page: int,
        page_size: int,
        payment_terms: str | None = None,
        search: str | None = None,
        status: str | None = None,
    ) -> tuple[list[Customer], int]:
        return self.customers.list(
            company_id=company_id,
            page=page,
            page_size=page_size,
            payment_terms=payment_terms,
            search=search,
            status=status,
        )

    def get_customer(self, *, company_id: UUID, customer_id: UUID) -> Customer:
        customer = self.customers.get(customer_id)
        if customer is None or customer.company_id != company_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
        return customer

    def create_customer(self, *, company_id: UUID, customer_in: CustomerCreate) -> Customer:
        self._ensure_company(company_id)
        customer_number = self.customers.next_customer_number(company_id)
        data = customer_in.model_dump()
        data["company_id"] = company_id
        data["customer_number"] = customer_number
        data["customer_id"] = f"{customer_number:05d}"

        try:
            customer = self.customers.create(data)
            self.db.commit()
            self.db.refresh(customer)
            return customer
        except IntegrityError as exc:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Customer ID conflict. Please retry.",
            ) from exc

    def update_customer(
        self,
        *,
        company_id: UUID,
        customer_id: UUID,
        customer_in: CustomerUpdate,
    ) -> Customer:
        customer = self.get_customer(company_id=company_id, customer_id=customer_id)
        data = customer_in.model_dump(exclude_unset=True)
        if not data:
            return customer

        try:
            customer = self.customers.update(customer, data)
            self.db.commit()
            self.db.refresh(customer)
            return customer
        except IntegrityError as exc:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Customer update conflicts with existing data.",
            ) from exc

    def _ensure_company(self, company_id: UUID) -> None:
        if self.db.get(Company, company_id):
            return

        company = Company(
            id=company_id,
            name="Atlas",
            industry="Wholesale Distribution",
            currency="USD",
            timezone="America/Puerto_Rico",
        )
        self.db.add(company)
        self.db.flush()
