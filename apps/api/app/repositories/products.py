from uuid import UUID
from zlib import crc32

from sqlalchemy import func, or_, select, text
from sqlalchemy.orm import Session

from app.models.product import Product

PRODUCT_ID_LOCK_NAMESPACE = 4242


class ProductRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, product_id: UUID) -> Product | None:
        return self.db.get(Product, product_id)

    def list(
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
        filters = [Product.company_id == company_id]
        if search:
            pattern = f"%{search.strip()}%"
            filters.append(
                or_(
                    Product.product_id.ilike(pattern),
                    Product.sku.ilike(pattern),
                    Product.name.ilike(pattern),
                    Product.barcode.ilike(pattern),
                )
            )
        if brand:
            filters.append(Product.brand == brand)
        if category:
            filters.append(Product.category == category)
        if status:
            filters.append(Product.status == status)
        if unit_type:
            filters.append(Product.unit_type == unit_type)

        total = self.db.scalar(select(func.count()).select_from(Product).where(*filters)) or 0
        statement = (
            select(Product)
            .where(*filters)
            .order_by(Product.product_number)
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        return list(self.db.scalars(statement)), total

    def next_product_number(self, company_id: UUID) -> int:
        if self.db.bind and self.db.bind.dialect.name == "postgresql":
            lock_key = signed_crc32(str(company_id))
            self.db.execute(
                text("SELECT pg_advisory_xact_lock(:namespace, :lock_key)"),
                {"lock_key": lock_key, "namespace": PRODUCT_ID_LOCK_NAMESPACE},
            )

        current = self.db.scalar(
            select(func.max(Product.product_number)).where(Product.company_id == company_id)
        )
        return int(current or 0) + 1

    def create(self, data: dict[str, object]) -> Product:
        product = Product(**data)
        self.db.add(product)
        self.db.flush()
        return product

    def update(self, product: Product, data: dict[str, object]) -> Product:
        for field, value in data.items():
            setattr(product, field, value)
        self.db.flush()
        return product


def signed_crc32(value: str) -> int:
    checksum = crc32(value.encode("utf-8"))
    if checksum >= 2**31:
        return checksum - 2**32
    return checksum
