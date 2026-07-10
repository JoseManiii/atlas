from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class CompanyProfileUpdate(BaseModel):
    company_name: str | None = Field(default=None, min_length=1, max_length=255)
    legal_name: str | None = Field(default=None, max_length=255)
    phone: str | None = Field(default=None, max_length=80)
    email: str | None = Field(default=None, max_length=255)
    website: str | None = Field(default=None, max_length=255)
    physical_street_address: str | None = Field(default=None, max_length=255)
    physical_city: str | None = Field(default=None, max_length=120)
    physical_state: str | None = Field(default=None, max_length=120)
    physical_zip_code: str | None = Field(default=None, max_length=40)
    physical_country: str | None = Field(default=None, max_length=120)
    postal_street_address: str | None = Field(default=None, max_length=255)
    postal_city: str | None = Field(default=None, max_length=120)
    postal_state: str | None = Field(default=None, max_length=120)
    postal_zip_code: str | None = Field(default=None, max_length=40)
    postal_country: str | None = Field(default=None, max_length=120)
    tax_id: str | None = Field(default=None, max_length=80)

    @field_validator("*", mode="before")
    @classmethod
    def trim_strings(cls, value: object) -> object:
        if isinstance(value, str):
            stripped = value.strip()
            return stripped or None
        return value

    @model_validator(mode="after")
    def validate_company_name(self) -> "CompanyProfileUpdate":
        if "company_name" in self.model_fields_set and not self.company_name:
            raise ValueError("Company Name is required.")
        return self


class CompanyProfileRead(BaseModel):
    id: UUID
    company_id: UUID
    company_name: str
    legal_name: str | None
    phone: str | None
    email: str | None
    website: str | None
    physical_street_address: str | None
    physical_city: str | None
    physical_state: str | None
    physical_zip_code: str | None
    physical_country: str | None
    postal_street_address: str | None
    postal_city: str | None
    postal_state: str | None
    postal_zip_code: str | None
    postal_country: str | None
    tax_id: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
