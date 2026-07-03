from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.company import Company


class CompanyRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self) -> list[Company]:
        return list(self.db.scalars(select(Company).order_by(Company.name)))

    def get(self, company_id: UUID) -> Company | None:
        return self.db.get(Company, company_id)

    def create(self, data: dict[str, object]) -> Company:
        company = Company(**data)
        self.db.add(company)
        self.db.commit()
        self.db.refresh(company)
        return company

    def update(self, company: Company, data: dict[str, object]) -> Company:
        for field, value in data.items():
            setattr(company, field, value)
        self.db.commit()
        self.db.refresh(company)
        return company
