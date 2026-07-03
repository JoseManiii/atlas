from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.action import Action
from app.models.company import Company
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
from app.models.user import User
from app.models.vendor import Vendor
from app.models.warehouse import Warehouse
from app.repositories.base import BaseRepository


class DomainFoundationService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, model: type, data: dict[str, object]):
        entity = BaseRepository(self.db, model).create(data)
        self.db.commit()
        self.db.refresh(entity)
        return entity

    def seed_demo_company(self) -> dict[str, object]:
        company = BaseRepository(self.db, Company).create(
            {
                "name": "Atlas Demo Distribution",
                "industry": "Wholesale Distribution",
                "currency": "USD",
                "timezone": "America/Puerto_Rico",
            }
        )
        user = BaseRepository(self.db, User).create(
            {
                "company_id": company.id,
                "first_name": "Demo",
                "last_name": "Operator",
                "email": "demo@atlas.local",
                "password_hash": "demo-password-hash",
                "role": "admin",
                "status": "active",
            }
        )
        warehouse = BaseRepository(self.db, Warehouse).create(
            {
                "company_id": company.id,
                "name": "Demo Distribution Center",
                "code": "DEMO",
                "status": "active",
                "address_line1": "100 Atlas Way",
                "address_line2": None,
                "city": "Bayamon",
                "region": "PR",
                "postal_code": "00956",
                "country": "PR",
                "timezone": "America/Puerto_Rico",
                "created_by": user.id,
                "updated_by": user.id,
            }
        )
        product = BaseRepository(self.db, Product).create(
            {
                "company_id": company.id,
                "sku": "COF-001",
                "name": "Island Roast Coffee 12oz",
                "description": "Demo grocery product",
                "status": "active",
                "unit_of_measure": "case",
                "created_by": user.id,
                "updated_by": user.id,
            }
        )
        vendor = BaseRepository(self.db, Vendor).create(
            {
                "company_id": company.id,
                "name": "Harbor Demo Supply",
                "status": "active",
                "email": "orders@harbordemo.local",
                "phone": "+1-787-555-0100",
                "created_by": user.id,
                "updated_by": user.id,
            }
        )
        customer = BaseRepository(self.db, Customer).create(
            {
                "company_id": company.id,
                "name": "Northline Demo Foods",
                "status": "active",
                "email": "buyer@northlinedemo.local",
                "phone": "+1-787-555-0110",
                "created_by": user.id,
                "updated_by": user.id,
            }
        )
        product_vendor = BaseRepository(self.db, ProductVendor).create(
            {
                "company_id": company.id,
                "product_id": product.id,
                "vendor_id": vendor.id,
                "vendor_sku": "HDS-COF-001",
                "cost": Decimal("42.50"),
                "currency": "USD",
                "lead_time_days": 3,
                "is_primary": True,
                "created_by": user.id,
                "updated_by": user.id,
            }
        )
        inventory = BaseRepository(self.db, Inventory).create(
            {
                "company_id": company.id,
                "warehouse_id": warehouse.id,
                "product_id": product.id,
                "quantity_on_hand": Decimal("128.00"),
                "quantity_allocated": Decimal("24.00"),
                "reorder_point": Decimal("40.00"),
                "created_by": user.id,
                "updated_by": user.id,
            }
        )
        movement = BaseRepository(self.db, InventoryMovement).create(
            {
                "company_id": company.id,
                "inventory_id": inventory.id,
                "warehouse_id": warehouse.id,
                "product_id": product.id,
                "movement_type": "seed_receipt",
                "quantity": Decimal("128.00"),
                "reference_type": "seed",
                "created_by": user.id,
                "updated_by": user.id,
            }
        )
        purchase_order = BaseRepository(self.db, PurchaseOrder).create(
            {
                "company_id": company.id,
                "vendor_id": vendor.id,
                "warehouse_id": warehouse.id,
                "po_number": "PO-DEMO-001",
                "status": "open",
                "created_by": user.id,
                "updated_by": user.id,
            }
        )
        purchase_order_line = BaseRepository(self.db, PurchaseOrderLine).create(
            {
                "company_id": company.id,
                "purchase_order_id": purchase_order.id,
                "product_id": product.id,
                "quantity_ordered": Decimal("50.00"),
                "unit_cost": Decimal("42.50"),
                "created_by": user.id,
                "updated_by": user.id,
            }
        )
        sales_order = BaseRepository(self.db, SalesOrder).create(
            {
                "company_id": company.id,
                "customer_id": customer.id,
                "warehouse_id": warehouse.id,
                "order_number": "SO-DEMO-001",
                "status": "review",
                "created_by": user.id,
                "updated_by": user.id,
            }
        )
        sales_order_line = BaseRepository(self.db, SalesOrderLine).create(
            {
                "company_id": company.id,
                "sales_order_id": sales_order.id,
                "product_id": product.id,
                "quantity_ordered": Decimal("12.00"),
                "unit_price": Decimal("58.00"),
                "created_by": user.id,
                "updated_by": user.id,
            }
        )
        action = BaseRepository(self.db, Action).create(
            {
                "company_id": company.id,
                "title": "Review demo inventory position",
                "priority": "normal",
                "status": "open",
                "summary": "Demo inventory is above reorder point but has allocated demand.",
                "entity_type": "inventory",
                "entity_id": inventory.id,
                "created_by": user.id,
                "updated_by": user.id,
            }
        )
        event = BaseRepository(self.db, Event).create(
            {
                "company_id": company.id,
                "event_type": "demo.seeded",
                "entity_type": "company",
                "entity_id": company.id,
                "payload": {"source": "seed_demo_company"},
                "created_by": user.id,
                "updated_by": user.id,
            }
        )
        note = BaseRepository(self.db, Note).create(
            {
                "company_id": company.id,
                "entity_type": "action",
                "entity_id": action.id,
                "body": "Seeded demo action for workflow testing.",
                "created_by": user.id,
                "updated_by": user.id,
            }
        )
        document = BaseRepository(self.db, Document).create(
            {
                "company_id": company.id,
                "entity_type": "purchase_order",
                "entity_id": purchase_order.id,
                "file_name": "PO-DEMO-001.pdf",
                "content_type": "application/pdf",
                "uri": "demo://documents/PO-DEMO-001.pdf",
                "status": "available",
                "created_by": user.id,
                "updated_by": user.id,
            }
        )

        self.db.commit()

        return {
            "action": action,
            "company": company,
            "customer": customer,
            "document": document,
            "event": event,
            "inventory": inventory,
            "movement": movement,
            "note": note,
            "product": product,
            "product_vendor": product_vendor,
            "purchase_order": purchase_order,
            "purchase_order_line": purchase_order_line,
            "sales_order": sales_order,
            "sales_order_line": sales_order_line,
            "user": user,
            "vendor": vendor,
            "warehouse": warehouse,
        }
