from datetime import datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

PaymentTerms = Literal["Due on Receipt", "Net 15", "Net 30", "Net 45", "Net 60", "Net 90"]
CustomerStatus = Literal["active", "inactive"]


class CustomerBase(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    tax_id: str | None = Field(default=None, max_length=80)
    payment_terms: PaymentTerms | None = None
    credit_limit: Decimal | None = Field(default=None, ge=0)
    status: CustomerStatus = "active"
    contact_name: str | None = Field(default=None, max_length=160)
    phone: str | None = Field(default=None, max_length=80)
    email: str | None = Field(default=None, max_length=255)
    billing_street: str | None = Field(default=None, max_length=255)
    billing_city: str | None = Field(default=None, max_length=120)
    billing_state: str | None = Field(default=None, max_length=120)
    billing_zip_code: str | None = Field(default=None, max_length=40)
    billing_country: str | None = Field(default=None, max_length=120)
    shipping_street: str | None = Field(default=None, max_length=255)
    shipping_city: str | None = Field(default=None, max_length=120)
    shipping_state: str | None = Field(default=None, max_length=120)
    shipping_zip_code: str | None = Field(default=None, max_length=40)
    shipping_country: str | None = Field(default=None, max_length=120)
    notes: str | None = None

    @field_validator("*", mode="before")
    @classmethod
    def trim_strings(cls, value: object) -> object:
        if isinstance(value, str):
            stripped = value.strip()
            return stripped or None
        return value


class CustomerCreate(CustomerBase):
    status: CustomerStatus = "active"


class CustomerUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    tax_id: str | None = Field(default=None, max_length=80)
    payment_terms: PaymentTerms | None = None
    credit_limit: Decimal | None = Field(default=None, ge=0)
    status: CustomerStatus | None = None
    contact_name: str | None = Field(default=None, max_length=160)
    phone: str | None = Field(default=None, max_length=80)
    email: str | None = Field(default=None, max_length=255)
    billing_street: str | None = Field(default=None, max_length=255)
    billing_city: str | None = Field(default=None, max_length=120)
    billing_state: str | None = Field(default=None, max_length=120)
    billing_zip_code: str | None = Field(default=None, max_length=40)
    billing_country: str | None = Field(default=None, max_length=120)
    shipping_street: str | None = Field(default=None, max_length=255)
    shipping_city: str | None = Field(default=None, max_length=120)
    shipping_state: str | None = Field(default=None, max_length=120)
    shipping_zip_code: str | None = Field(default=None, max_length=40)
    shipping_country: str | None = Field(default=None, max_length=120)
    notes: str | None = None

    @field_validator("*", mode="before")
    @classmethod
    def trim_strings(cls, value: object) -> object:
        if isinstance(value, str):
            stripped = value.strip()
            return stripped or None
        return value

    @model_validator(mode="after")
    def validate_required_when_present(self) -> "CustomerUpdate":
        if "name" in self.model_fields_set and not self.name:
            raise ValueError("Customer Name is required.")
        if "status" in self.model_fields_set and not self.status:
            raise ValueError("Status is required.")
        return self


class CustomerRead(CustomerBase):
    id: UUID
    company_id: UUID
    customer_id: str
    customer_number: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CustomerPage(BaseModel):
    items: list[CustomerRead]
    page: int
    page_size: int
    total: int
