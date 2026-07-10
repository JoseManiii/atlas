from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.company import Company
from app.models.product import Product
from app.repositories.products import ProductRepository
from app.schemas.product import ProductCreate, ProductUpdate


class ProductService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.products = ProductRepository(db)

    def list_products(
        self,
        *,
        brand: str | None = None,
        category: str | None = None,
        company_id: UUID,
        page: int,
        page_size: int,
        search: str | None = None,
        status: str | None = None,
        unit_type: str | None = None,
    ) -> tuple[list[Product], int]:
        return self.products.list(
            brand=brand,
            category=category,
            company_id=company_id,
            page=page,
            page_size=page_size,
            search=search,
            status=status,
            unit_type=unit_type,
        )

    def get_product(self, *, company_id: UUID, product_id: UUID) -> Product:
        product = self.products.get(product_id)
        if product is None or product.company_id != company_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
        return product

    def create_product(self, *, company_id: UUID, product_in: ProductCreate) -> Product:
        self._ensure_company(company_id)
        product_number = self.products.next_product_number(company_id)
        data = product_in.model_dump()
        data["company_id"] = company_id
        data["product_number"] = product_number
        data["product_id"] = f"{product_number:05d}"

        try:
            product = self.products.create(data)
            self.db.commit()
            self.db.refresh(product)
            return product
        except IntegrityError as exc:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="SKU or barcode already exists.",
            ) from exc

    def update_product(
        self,
        *,
        company_id: UUID,
        product_id: UUID,
        product_in: ProductUpdate,
    ) -> Product:
        product = self.get_product(company_id=company_id, product_id=product_id)
        data = product_in.model_dump(exclude_unset=True)
        if not data:
            return product

        unit_type = data.get("unit_type", product.unit_type)
        units_per_box = data.get("units_per_box", product.units_per_box)
        boxes_per_master = data.get("boxes_per_master", product.boxes_per_master)
        if unit_type in {"box", "master"} and units_per_box is None:
            raise HTTPException(status_code=422, detail="Units per Box is required.")
        if unit_type == "master" and boxes_per_master is None:
            raise HTTPException(status_code=422, detail="Boxes per Master is required.")

        try:
            product = self.products.update(product, data)
            self.db.commit()
            self.db.refresh(product)
            return product
        except IntegrityError as exc:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="SKU or barcode already exists.",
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
