from decimal import Decimal
from io import BytesIO
from uuid import UUID

from fastapi.testclient import TestClient
from pypdf import PdfReader
from sqlalchemy.orm import Session

from app.models.inventory import Inventory
from app.models.sales_order import SalesOrder
from app.models.shipping import ShippingRoute

COMPANY_ID = "00000000-0000-4000-8000-000000000001"
HEADERS = {"X-Company-Id": COMPANY_ID}


def create_customer(client: TestClient, name: str = "KATAE") -> dict:
    response = client.post("/api/customers", headers=HEADERS, json={"name": name})
    assert response.status_code == 201
    return response.json()


def create_product(client: TestClient, sku: str = "12015", price: str = "17.50") -> dict:
    response = client.post(
        "/api/products",
        headers=HEADERS,
        json={
            "sku": sku,
            "name": f"Product {sku}",
            "status": "active",
            "unit_type": "box",
            "units_per_box": 100,
            "selling_price": price,
        },
    )
    assert response.status_code == 201
    return response.json()


def create_sales_order(
    client: TestClient,
    customer_id: str,
    product_id: str,
    customer_po_number: str = "CPO-123",
) -> dict:
    response = client.post(
        "/api/sales-orders",
        headers=HEADERS,
        json={
            "customer_id": customer_id,
            "customer_po_number": customer_po_number,
            "order_date": "2026-07-10",
            "notes": None,
            "lines": [
                {
                    "product_id": product_id,
                    "quantity_ordered": "3",
                    "sales_price": "17.50",
                }
            ],
        },
    )
    assert response.status_code == 201
    return response.json()


def create_inventory_average_cost(
    db_session: Session,
    product_id: str,
    average_unit_cost: str,
) -> None:
    db_session.add(
        Inventory(
            company_id=UUID(COMPANY_ID),
            product_id=UUID(product_id),
            quantity_on_hand=Decimal("100"),
            average_unit_cost=Decimal(average_unit_cost),
        )
    )
    db_session.commit()


def create_route(client: TestClient, name: str = "Metro Route") -> dict:
    response = client.post(
        "/api/shipping/routes",
        headers=HEADERS,
        json={"route_name": name, "route_date": "2026-07-10", "notes": "Morning route"},
    )
    assert response.status_code == 201
    return response.json()


def test_shipping_empty_lists(client: TestClient) -> None:
    unassigned = client.get("/api/shipping/unassigned-sales-orders", headers=HEADERS)
    routes = client.get("/api/shipping/routes", headers=HEADERS)

    assert unassigned.status_code == 200
    assert unassigned.json() == {"items": [], "page": 1, "page_size": 50, "total": 0}
    assert routes.status_code == 200
    assert routes.json() == {"items": [], "page": 1, "page_size": 50, "total": 0}


def test_create_route_and_assign_open_sales_orders(
    client: TestClient,
    db_session: Session,
) -> None:
    customer = create_customer(client)
    product = create_product(client)
    create_inventory_average_cost(db_session, product["id"], "10.00")
    first_order = create_sales_order(client, customer["id"], product["id"], "CPO-123")
    second_order = create_sales_order(client, customer["id"], product["id"], "CPO-124")
    route = create_route(client)

    before_assign = client.get("/api/shipping/unassigned-sales-orders", headers=HEADERS)
    assigned = client.post(
        f"/api/shipping/routes/{route['id']}/assign",
        headers=HEADERS,
        json={"sales_order_ids": [first_order["id"], second_order["id"]]},
    )
    after_assign = client.get("/api/shipping/unassigned-sales-orders", headers=HEADERS)
    first_detail = client.get(f"/api/sales-orders/{first_order['id']}", headers=HEADERS)
    route_detail = client.get(f"/api/shipping/routes/{route['id']}", headers=HEADERS)

    assert before_assign.status_code == 200
    assert before_assign.json()["total"] == 2
    assert assigned.status_code == 200
    assert assigned.json()["assigned_order_count"] == 2
    assert assigned.json()["customers_in_route"] == 1
    assert assigned.json()["total_route_value"] == "105.0000"
    assert assigned.json()["total_route_profit"] == "45.000000"
    assert [order["sales_order_id"] for order in assigned.json()["sales_orders"]] == [
        "00001",
        "00002",
    ]
    assert assigned.json()["sales_orders"][0]["profit"] == "22.500000"
    assert assigned.json()["sales_orders"][0]["margin_percent"] == "42.86"
    assert assigned.json()["sales_orders"][0]["customer_id"] == customer["id"]
    assert after_assign.json()["total"] == 0
    assert first_detail.json()["status"] == "assigned_to_route"
    assert route_detail.json()["sales_orders"][0]["sequence"] == 1
    assert route_detail.json()["sales_orders"][1]["sequence"] == 2


def test_shipping_assignment_rejects_non_open_sales_orders(
    client: TestClient,
    db_session: Session,
) -> None:
    customer = create_customer(client)
    product = create_product(client)
    order = create_sales_order(client, customer["id"], product["id"])
    route = create_route(client)
    sales_order = db_session.get(SalesOrder, UUID(order["id"]))
    assert sales_order is not None
    sales_order.status = "cancelled"
    db_session.commit()

    response = client.post(
        f"/api/shipping/routes/{route['id']}/assign",
        headers=HEADERS,
        json={"sales_order_ids": [order["id"]]},
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Only Open sales orders can be assigned to routes."


def test_shipping_assignment_rejects_closed_routes(
    client: TestClient,
    db_session: Session,
) -> None:
    customer = create_customer(client)
    product = create_product(client)
    order = create_sales_order(client, customer["id"], product["id"])
    route = create_route(client)
    shipping_route = db_session.get(ShippingRoute, UUID(route["id"]))
    assert shipping_route is not None
    shipping_route.status = "closed"
    db_session.commit()

    response = client.post(
        f"/api/shipping/routes/{route['id']}/assign",
        headers=HEADERS,
        json={"sales_order_ids": [order["id"]]},
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Only Open routes can receive sales orders."


def test_reorder_route_sales_orders_persists_sequence(client: TestClient) -> None:
    customer = create_customer(client)
    product = create_product(client)
    first_order = create_sales_order(client, customer["id"], product["id"], "CPO-123")
    second_order = create_sales_order(client, customer["id"], product["id"], "CPO-124")
    route = create_route(client)
    client.post(
        f"/api/shipping/routes/{route['id']}/assign",
        headers=HEADERS,
        json={"sales_order_ids": [first_order["id"], second_order["id"]]},
    )

    reordered = client.patch(
        f"/api/shipping/routes/{route['id']}/sequence",
        headers=HEADERS,
        json={"sales_order_ids": [second_order["id"], first_order["id"]]},
    )
    detail = client.get(f"/api/shipping/routes/{route['id']}", headers=HEADERS)

    assert reordered.status_code == 200
    assert [order["sales_order_id"] for order in reordered.json()["sales_orders"]] == [
        "00002",
        "00001",
    ]
    assert [order["sales_order_id"] for order in detail.json()["sales_orders"]] == [
        "00002",
        "00001",
    ]


def test_update_open_route_preserves_assignments(client: TestClient) -> None:
    customer = create_customer(client)
    product = create_product(client)
    order = create_sales_order(client, customer["id"], product["id"])
    route = create_route(client)
    client.post(
        f"/api/shipping/routes/{route['id']}/assign",
        headers=HEADERS,
        json={"sales_order_ids": [order["id"]]},
    )

    updated = client.patch(
        f"/api/shipping/routes/{route['id']}",
        headers=HEADERS,
        json={
            "route_name": "Carolina Route",
            "route_date": "2026-07-11",
            "status": "open",
            "notes": "Updated notes",
        },
    )

    assert updated.status_code == 200
    assert updated.json()["route_name"] == "Carolina Route"
    assert updated.json()["route_date"] == "2026-07-11"
    assert updated.json()["notes"] == "Updated notes"
    assert updated.json()["assigned_order_count"] == 1
    assert updated.json()["sales_orders"][0]["sales_order_id"] == "00001"


def test_update_locked_route_is_rejected(client: TestClient, db_session: Session) -> None:
    route = create_route(client)
    shipping_route = db_session.get(ShippingRoute, UUID(route["id"]))
    assert shipping_route is not None
    shipping_route.status = "closed"
    db_session.commit()

    response = client.patch(
        f"/api/shipping/routes/{route['id']}",
        headers=HEADERS,
        json={
            "route_name": "Closed Route",
            "route_date": "2026-07-11",
            "status": "closed",
            "notes": None,
        },
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Only Open routes can be edited."


def test_delete_route_returns_sales_orders_to_unassigned(client: TestClient) -> None:
    customer = create_customer(client)
    product = create_product(client)
    order = create_sales_order(client, customer["id"], product["id"])
    route = create_route(client)
    client.post(
        f"/api/shipping/routes/{route['id']}/assign",
        headers=HEADERS,
        json={"sales_order_ids": [order["id"]]},
    )

    deleted = client.delete(f"/api/shipping/routes/{route['id']}", headers=HEADERS)
    sales_order = client.get(f"/api/sales-orders/{order['id']}", headers=HEADERS)
    unassigned = client.get("/api/shipping/unassigned-sales-orders", headers=HEADERS)
    route_detail = client.get(f"/api/shipping/routes/{route['id']}", headers=HEADERS)

    assert deleted.status_code == 204
    assert sales_order.json()["status"] == "open"
    assert unassigned.json()["total"] == 1
    assert unassigned.json()["items"][0]["sales_order_id"] == "00001"
    assert route_detail.status_code == 404


def test_delete_cancelled_route_is_rejected(client: TestClient, db_session: Session) -> None:
    route = create_route(client)
    shipping_route = db_session.get(ShippingRoute, UUID(route["id"]))
    assert shipping_route is not None
    shipping_route.status = "cancelled"
    db_session.commit()

    response = client.delete(f"/api/shipping/routes/{route['id']}", headers=HEADERS)

    assert response.status_code == 409
    assert response.json()["detail"] == "Cancelled routes cannot be deleted."


def test_route_pdf_package_uses_route_sequence(client: TestClient) -> None:
    customer = create_customer(client)
    product = create_product(client)
    first_order = create_sales_order(client, customer["id"], product["id"], "CPO-123")
    second_order = create_sales_order(client, customer["id"], product["id"], "CPO-124")
    route = create_route(client)
    client.post(
        f"/api/shipping/routes/{route['id']}/assign",
        headers=HEADERS,
        json={"sales_order_ids": [first_order["id"], second_order["id"]]},
    )
    client.patch(
        f"/api/shipping/routes/{route['id']}/sequence",
        headers=HEADERS,
        json={"sales_order_ids": [second_order["id"], first_order["id"]]},
    )

    response = client.get(f"/api/shipping/routes/{route['id']}/pdf", headers=HEADERS)
    reader = PdfReader(BytesIO(response.content))
    first_page_text = reader.pages[0].extract_text()
    second_page_text = reader.pages[1].extract_text()

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.content.startswith(b"%PDF")
    assert len(reader.pages) == 2
    assert "00002" in first_page_text
    assert "00001" in second_page_text


def test_route_pdf_package_rejects_empty_and_cancelled_routes(
    client: TestClient,
    db_session: Session,
) -> None:
    empty_route = create_route(client, "Empty Route")
    cancelled_route = create_route(client, "Cancelled Route")
    shipping_route = db_session.get(ShippingRoute, UUID(cancelled_route["id"]))
    assert shipping_route is not None
    shipping_route.status = "cancelled"
    db_session.commit()

    empty_response = client.get(f"/api/shipping/routes/{empty_route['id']}/pdf", headers=HEADERS)
    cancelled_response = client.get(
        f"/api/shipping/routes/{cancelled_route['id']}/pdf",
        headers=HEADERS,
    )

    assert empty_response.status_code == 409
    assert empty_response.json()["detail"] == "Route has no sales orders to export."
    assert cancelled_response.status_code == 409
    assert cancelled_response.json()["detail"] == "Route PDF is not available for cancelled routes."
