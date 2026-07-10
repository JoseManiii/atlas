from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.company import Company
from app.models.vendor import Vendor
from app.repositories.vendors import VendorRepository
from app.schemas.vendor import VendorCreate, VendorUpdate


class VendorService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.vendors = VendorRepository(db)

    def list_vendors(
        self,
        *,
        company_id: UUID,
        page: int,
        page_size: int,
        payment_terms: str | None = None,
        search: str | None = None,
        status: str | None = None,
    ) -> tuple[list[Vendor], int]:
        return self.vendors.list(
            company_id=company_id,
            page=page,
            page_size=page_size,
            payment_terms=payment_terms,
            search=search,
            status=status,
        )

    def get_vendor(self, *, company_id: UUID, vendor_id: UUID) -> Vendor:
        vendor = self.vendors.get(vendor_id)
        if vendor is None or vendor.company_id != company_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vendor not found")
        return vendor

    def create_vendor(self, *, company_id: UUID, vendor_in: VendorCreate) -> Vendor:
        self._ensure_company(company_id)
        vendor_number = self.vendors.next_vendor_number(company_id)
        data = vendor_in.model_dump()
        data["company_id"] = company_id
        data["vendor_number"] = vendor_number
        data["vendor_id"] = f"{vendor_number:05d}"

        try:
            vendor = self.vendors.create(data)
            self.db.commit()
            self.db.refresh(vendor)
            return vendor
        except IntegrityError as exc:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Vendor ID conflict. Please retry.",
            ) from exc

    def update_vendor(
        self,
        *,
        company_id: UUID,
        vendor_id: UUID,
        vendor_in: VendorUpdate,
    ) -> Vendor:
        vendor = self.get_vendor(company_id=company_id, vendor_id=vendor_id)
        data = vendor_in.model_dump(exclude_unset=True)
        if not data:
            return vendor

        try:
            vendor = self.vendors.update(vendor, data)
            self.db.commit()
            self.db.refresh(vendor)
            return vendor
        except IntegrityError as exc:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Vendor update conflicts with existing data",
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
