from datetime import datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

ProductStatus = Literal["active", "inactive"]
UnitType = Literal["unit", "box", "master"]


class ProductBase(BaseModel):
    sku: str = Field(min_length=1, max_length=80)
    name: str = Field(min_length=1, max_length=255)
    description: str | None = None
    status: ProductStatus = "active"
    brand: str | None = Field(default=None, max_length=120)
    category: str | None = Field(default=None, max_length=120)
    unit_type: UnitType = "box"
    units_per_box: int | None = Field(default=None, ge=1)
    boxes_per_master: int | None = Field(default=None, ge=1)
    cost: Decimal | None = Field(default=None, ge=0)
    selling_price: Decimal | None = Field(default=None, ge=0)
    barcode: str | None = Field(default=None, max_length=120)

    @field_validator(
        "barcode",
        "brand",
        "category",
        "description",
        "sku",
        "name",
        mode="before",
    )
    @classmethod
    def trim_strings(cls, value: object) -> object:
        if isinstance(value, str):
            trimmed = value.strip()
            return trimmed or None
        return value

    @model_validator(mode="after")
    def validate_units(self) -> "ProductBase":
        if self.unit_type in {"box", "master"} and self.units_per_box is None:
            raise ValueError("Units per Box is required.")
        if self.unit_type == "master" and self.boxes_per_master is None:
            raise ValueError("Boxes per Master is required.")
        return self


class ProductCreate(ProductBase):
    status: ProductStatus = "active"


class ProductUpdate(BaseModel):
    sku: str | None = Field(default=None, min_length=1, max_length=80)
    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    status: ProductStatus | None = None
    brand: str | None = Field(default=None, max_length=120)
    category: str | None = Field(default=None, max_length=120)
    unit_type: UnitType | None = None
    units_per_box: int | None = Field(default=None, ge=1)
    boxes_per_master: int | None = Field(default=None, ge=1)
    cost: Decimal | None = Field(default=None, ge=0)
    selling_price: Decimal | None = Field(default=None, ge=0)
    barcode: str | None = Field(default=None, max_length=120)

    @field_validator("barcode", "brand", "category", "description", "sku", "name", mode="before")
    @classmethod
    def trim_strings(cls, value: object) -> object:
        if isinstance(value, str):
            trimmed = value.strip()
            return trimmed or None
        return value


class ProductRead(ProductBase):
    id: UUID
    company_id: UUID
    product_id: str
    product_number: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ProductPage(BaseModel):
    items: list[ProductRead]
    page: int
    page_size: int
    total: int
