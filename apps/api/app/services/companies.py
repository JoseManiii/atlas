from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.company import Company
from app.repositories.companies import CompanyRepository
from app.schemas.company import CompanyCreate, CompanyUpdate


class CompanyService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.companies = CompanyRepository(db)

    def list_companies(self) -> list[Company]:
        return self.companies.list()

    def get_company(self, company_id: UUID) -> Company:
        company = self.companies.get(company_id)
        if company is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found")
        return company

    def create_company(self, company_in: CompanyCreate) -> Company:
        return self.companies.create(company_in.model_dump())

    def update_company(self, company_id: UUID, company_in: CompanyUpdate) -> Company:
        company = self.get_company(company_id)
        data = company_in.model_dump(exclude_unset=True)
        if not data:
            return company

        try:
            return self.companies.update(company, data)
        except IntegrityError as exc:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Company update conflicts with existing data",
            ) from exc
