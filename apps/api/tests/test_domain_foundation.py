from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.seed import seed_demo_data
from app.models.action import Action
from app.models.customer import Customer
from app.models.document import Document
from app.models.event import Event
from app.models.inventory import Inventory
from app.models.inventory_movement import InventoryMovement
from app.models.note import Note
from app.models.product import Product
from app.models.product_vendor import ProductVendor
from app.models.purchase_order import PurchaseOrder
from app.models.purchase_order_line import PurchaseOrderLine
from app.models.sales_order import SalesOrder
from app.models.sales_order_line import SalesOrderLine
from app.models.vendor import Vendor
from app.models.warehouse import Warehouse
from app.repositories.base import BaseRepository
from app.services.domain_foundation import DomainFoundationService


def test_domain_foundation_seed_loads_all_entities(db_session: Session) -> None:
    result = seed_demo_data(db_session)
    company = result["company"]

    assert result["created"] is True
    assert company.id
    assert company.created_at
    assert company.updated_at

    for model in (
        Action,
        Customer,
        Document,
        Event,
        Inventory,
        InventoryMovement,
        Note,
        Product,
        ProductVendor,
        PurchaseOrder,
        PurchaseOrderLine,
        SalesOrder,
        SalesOrderLine,
        Vendor,
        Warehouse,
    ):
        entity = db_session.scalar(select(model).where(model.company_id == company.id))
        assert entity is not None
        assert entity.company_id == company.id
        assert entity.created_at
        assert entity.updated_at

    second_result = seed_demo_data(db_session)
    assert second_result["created"] is False


def test_domain_relationships(db_session: Session) -> None:
    seeded = DomainFoundationService(db_session).seed_demo_company()
    company = seeded["company"]
    product = seeded["product"]
    vendor = seeded["vendor"]
    product_vendor = seeded["product_vendor"]
    inventory = seeded["inventory"]
    purchase_order = seeded["purchase_order"]
    sales_order = seeded["sales_order"]

    db_session.refresh(company)
    db_session.refresh(product)
    db_session.refresh(vendor)
    db_session.refresh(inventory)
    db_session.refresh(purchase_order)
    db_session.refresh(sales_order)

    assert product.company == company
    assert vendor.company == company
    assert product_vendor.product == product
    assert product_vendor.vendor == vendor
    assert inventory.product == product
    assert inventory.warehouse == seeded["warehouse"]
    assert purchase_order.vendor == vendor
    assert purchase_order.lines[0].product == product
    assert sales_order.customer == seeded["customer"]
    assert sales_order.lines[0].product == product


def test_repository_and_service_basic_crud(db_session: Session) -> None:
    seeded = DomainFoundationService(db_session).seed_demo_company()
    company = seeded["company"]

    product_repo = BaseRepository(db_session, Product)
    product = product_repo.create(
        {
            "company_id": company.id,
            "sku": "TEA-001",
            "name": "Mountain Tea 24ct",
            "description": "Demo tea product",
            "status": "active",
            "unit_of_measure": "case",
            "created_by": seeded["user"].id,
            "updated_by": seeded["user"].id,
        }
    )
    product_repo.update(product, {"status": "inactive"})
    db_session.commit()
    db_session.refresh(product)

    assert product.id
    assert product.status == "inactive"
    assert product.company_id == company.id

    inventory = BaseRepository(db_session, Inventory).create(
        {
            "company_id": company.id,
            "warehouse_id": seeded["warehouse"].id,
            "product_id": product.id,
            "quantity_on_hand": Decimal("15.00"),
            "quantity_allocated": Decimal("2.00"),
            "reorder_point": Decimal("8.00"),
        }
    )
    db_session.commit()
    db_session.refresh(inventory)

    assert inventory.quantity_on_hand == Decimal("15.00")
    assert inventory.product == product
