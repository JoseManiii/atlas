from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

PaymentTerms = Literal["Due on Receipt", "Net 15", "Net 30", "Net 45", "Net 60", "Net 90"]
VendorStatus = Literal["active", "inactive"]


class VendorBase(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    tax_id: str | None = Field(default=None, max_length=80)
    payment_terms: PaymentTerms | None = None
    status: VendorStatus = "active"
    contact_name: str | None = Field(default=None, max_length=160)
    phone: str | None = Field(default=None, max_length=80)
    email: str | None = Field(default=None, max_length=255)
    street: str | None = Field(default=None, max_length=255)
    city: str | None = Field(default=None, max_length=120)
    state: str | None = Field(default=None, max_length=120)
    zip_code: str | None = Field(default=None, max_length=40)
    country: str | None = Field(default=None, max_length=120)
    notes: str | None = None


class VendorCreate(VendorBase):
    status: VendorStatus = "active"


class VendorUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    tax_id: str | None = Field(default=None, max_length=80)
    payment_terms: PaymentTerms | None = None
    status: VendorStatus | None = None
    contact_name: str | None = Field(default=None, max_length=160)
    phone: str | None = Field(default=None, max_length=80)
    email: str | None = Field(default=None, max_length=255)
    street: str | None = Field(default=None, max_length=255)
    city: str | None = Field(default=None, max_length=120)
    state: str | None = Field(default=None, max_length=120)
    zip_code: str | None = Field(default=None, max_length=40)
    country: str | None = Field(default=None, max_length=120)
    notes: str | None = None


class VendorRead(VendorBase):
    id: UUID
    company_id: UUID
    vendor_id: str
    vendor_number: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class VendorPage(BaseModel):
    items: list[VendorRead]
    page: int
    page_size: int
    total: int
