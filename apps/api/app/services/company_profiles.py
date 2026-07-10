from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.company import Company
from app.models.company_profile import CompanyProfile
from app.schemas.company_profile import CompanyProfileUpdate


class CompanyProfileService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_or_create_profile(self, *, company_id: UUID) -> CompanyProfile:
        self._ensure_company(company_id)
        profile = (
            self.db.query(CompanyProfile)
            .filter(CompanyProfile.company_id == company_id)
            .one_or_none()
        )
        if profile is not None:
            return profile

        profile = CompanyProfile(company_id=company_id, company_name="Magic Supplies")
        self.db.add(profile)
        self.db.commit()
        self.db.refresh(profile)
        return profile

    def update_profile(
        self,
        *,
        company_id: UUID,
        profile_in: CompanyProfileUpdate,
    ) -> CompanyProfile:
        profile = self.get_or_create_profile(company_id=company_id)
        data = profile_in.model_dump(exclude_unset=True)
        if not data:
            return profile
        for key, value in data.items():
            setattr(profile, key, value)

        try:
            self.db.commit()
            self.db.refresh(profile)
            return profile
        except IntegrityError:
            self.db.rollback()
            raise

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
