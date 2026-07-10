from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.company_profile import CompanyProfile
from app.schemas.company_profile import CompanyProfileRead, CompanyProfileUpdate
from app.services.company_profiles import CompanyProfileService

router = APIRouter(prefix="/api/settings", tags=["settings"])


def get_company_id(
    company_id: Annotated[UUID, Header(alias="X-Company-Id")],
) -> UUID:
    return company_id


@router.get("/company-profile", response_model=CompanyProfileRead)
def get_company_profile(
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> CompanyProfile:
    return CompanyProfileService(db).get_or_create_profile(company_id=company_id)


@router.patch("/company-profile", response_model=CompanyProfileRead)
def update_company_profile(
    profile_in: CompanyProfileUpdate,
    db: Annotated[Session, Depends(get_db)],
    company_id: Annotated[UUID, Depends(get_company_id)],
) -> CompanyProfile:
    return CompanyProfileService(db).update_profile(
        company_id=company_id,
        profile_in=profile_in,
    )
