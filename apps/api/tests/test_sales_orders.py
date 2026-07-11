from decimal import Decimal
from uuid import UUID

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.inventory import Inventory
from app.models.sales_order import SalesOrder

COMPANY_ID = "00000000-0000-4000-8000-000000000001"
HEADERS = {"X-Company-Id": COMPANY_ID}


def create_customer(client: TestClient, name: str = "KATAE") -> dict:
    response = client.post("/api/customers", headers=HEADERS, json={"name": name})
    assert response.status_code == 201
    return response.json()


def create_product(
    client: TestClient,
    sku: str = "12015",
    name: str = "BANDEJA 8X8 SD 2/100",
    price: str = "17.50",
) -> dict:
    response = client.post(
        "/api/products",
        headers=HEADERS,
        json={
            "sku": sku,
            "name": name,
            "status": "active",
            "unit_type": "box",
            "units_per_box": 100,
            "selling_price": price,
        },
    )
    assert response.status_code == 201
    return response.json()


def sales_order_payload(
    customer_id: str,
    product_id: str,
    **overrides: object,
) -> dict[str, object]:
    payload: dict[str, object] = {
        "customer_id": customer_id,
        "customer_po_number": "CPO-123",
        "order_date": "2026-07-10",
        "notes": "Deliver later",
        "lines": [
            {
                "product_id": product_id,
                "quantity_ordered": "3",
                "sales_price": "17.50",
            }
        ],
    }
    payload.update(overrides)
    return payload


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


def test_list_sales_orders_empty(client: TestClient) -> None:
    response = client.get("/api/sales-orders", headers=HEADERS)

    assert response.status_code == 200
    assert response.json() == {"items": [], "page": 1, "page_size": 50, "total": 0}


def test_create_sales_orders_assigns_numbers_and_does_not_update_inventory(
    client: TestClient,
) -> None:
    customer = create_customer(client)
    product = create_product(client)

    first = client.post(
        "/api/sales-orders",
        headers=HEADERS,
        json=sales_order_payload(customer["id"], product["id"]),
    )
    second = client.post(
        "/api/sales-orders",
        headers=HEADERS,
        json=sales_order_payload(customer["id"], product["id"], customer_po_number="CPO-124"),
    )
    inventory = client.get("/api/inventory", headers=HEADERS)

    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json()["sales_order_id"] == "00001"
    assert second.json()["sales_order_id"] == "00002"
    assert first.json()["status"] == "open"
    assert first.json()["total"] == "52.5000"
    assert first.json()["lines"][0]["sku"] == "12015"
    assert UUID(first.json()["id"])
    assert inventory.status_code == 200
    assert inventory.json()["total"] == 0


def test_sales_order_profitability_uses_inventory_average_unit_cost(
    client: TestClient,
    db_session: Session,
) -> None:
    customer = create_customer(client)
    product = create_product(client, price="15.00")
    create_inventory_average_cost(db_session, product["id"], "10.00")

    created = client.post(
        "/api/sales-orders",
        headers=HEADERS,
        json=sales_order_payload(
            customer["id"],
            product["id"],
            lines=[
                {
                    "product_id": product["id"],
                    "quantity_ordered": "10",
                    "sales_price": "15.00",
                }
            ],
        ),
    )

    assert created.status_code == 201
    body = created.json()
    assert body["total"] == "150.0000"
    assert body["estimated_cost"] == "100.000000"
    assert body["profit"] == "50.000000"
    assert body["margin_percent"] == "33.33"
    assert body["lines"][0]["average_unit_cost"] == "10.0000"
    assert body["lines"][0]["line_profit"] == "50.000000"


def test_failed_sales_order_create_does_not_consume_number(client: TestClient) -> None:
    customer = create_customer(client)
    product = create_product(client)

    invalid = client.post(
        "/api/sales-orders",
        headers=HEADERS,
        json=sales_order_payload(customer["id"], product["id"], lines=[]),
    )
    valid = client.post(
        "/api/sales-orders",
        headers=HEADERS,
        json=sales_order_payload(customer["id"], product["id"]),
    )

    assert invalid.status_code == 422
    assert valid.status_code == 201
    assert valid.json()["sales_order_id"] == "00001"


def test_sales_order_requires_active_customer_and_product(client: TestClient) -> None:
    active_customer = create_customer(client)
    inactive_customer = create_customer(client, name="PLASTIFAR")
    product = create_product(client)
    inactive_product = create_product(client, sku="12016", name="Inactive Product")
    client.patch(
        f"/api/customers/{inactive_customer['id']}",
        headers=HEADERS,
        json={"status": "inactive"},
    )
    client.patch(
        f"/api/products/{inactive_product['id']}",
        headers=HEADERS,
        json={"status": "inactive"},
    )

    inactive_customer_response = client.post(
        "/api/sales-orders",
        headers=HEADERS,
        json=sales_order_payload(inactive_customer["id"], product["id"]),
    )
    inactive_product_response = client.post(
        "/api/sales-orders",
        headers=HEADERS,
        json=sales_order_payload(active_customer["id"], inactive_product["id"]),
    )

    assert inactive_customer_response.status_code == 422
    assert inactive_product_response.status_code == 422


def test_update_open_sales_order_replaces_header_and_lines(client: TestClient) -> None:
    customer = create_customer(client)
    second_customer = create_customer(client, name="PLASTIFAR")
    product = create_product(client)
    second_product = create_product(client, sku="012040", name="CUP 10OZ", price="9.25")
    created = client.post(
        "/api/sales-orders",
        headers=HEADERS,
        json=sales_order_payload(customer["id"], product["id"]),
    ).json()

    updated = client.patch(
        f"/api/sales-orders/{created['id']}",
        headers=HEADERS,
        json={
            "customer_id": second_customer["id"],
            "customer_po_number": "UPDATED-PO",
            "order_date": "2026-07-11",
            "notes": "Updated before assignment",
            "lines": [
                {
                    "product_id": second_product["id"],
                    "quantity_ordered": "2",
                    "sales_price": "9.25",
                },
                {
                    "product_id": product["id"],
                    "quantity_ordered": "1",
                    "sales_price": "16.00",
                },
            ],
        },
    )
    inventory = client.get("/api/inventory", headers=HEADERS)

    assert updated.status_code == 200
    assert updated.json()["sales_order_id"] == "00001"
    assert updated.json()["customer_name"] == "PLASTIFAR"
    assert updated.json()["customer_po_number"] == "UPDATED-PO"
    assert updated.json()["order_date"] == "2026-07-11"
    assert updated.json()["status"] == "open"
    assert updated.json()["total"] == "34.5000"
    assert [line["sku"] for line in updated.json()["lines"]] == ["012040", "12015"]
    assert inventory.json()["total"] == 0


def test_update_and_cancel_lock_non_open_sales_orders(
    client: TestClient,
    db_session: Session,
) -> None:
    customer = create_customer(client)
    product = create_product(client)
    created = client.post(
        "/api/sales-orders",
        headers=HEADERS,
        json=sales_order_payload(customer["id"], product["id"]),
    ).json()
    order = db_session.get(SalesOrder, UUID(created["id"]))
    assert order is not None
    order.status = "assigned_to_route"
    db_session.commit()

    update_response = client.patch(
        f"/api/sales-orders/{created['id']}",
        headers=HEADERS,
        json=sales_order_payload(customer["id"], product["id"]),
    )
    cancel_response = client.post(f"/api/sales-orders/{created['id']}/cancel", headers=HEADERS)

    assert update_response.status_code == 409
    assert update_response.json()["detail"] == "Only Open sales orders can be edited."
    assert cancel_response.status_code == 409
    assert cancel_response.json()["detail"] == "Only Open sales orders can be cancelled."


def test_cancel_open_sales_order(client: TestClient) -> None:
    customer = create_customer(client)
    product = create_product(client)
    created = client.post(
        "/api/sales-orders",
        headers=HEADERS,
        json=sales_order_payload(customer["id"], product["id"]),
    ).json()

    cancelled = client.post(f"/api/sales-orders/{created['id']}/cancel", headers=HEADERS)

    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "cancelled"


def test_download_sales_order_pdf_for_open_and_assigned_to_route_orders(
    client: TestClient,
    db_session: Session,
) -> None:
    customer = create_customer(client)
    product = create_product(client)
    created = client.post(
        "/api/sales-orders",
        headers=HEADERS,
        json=sales_order_payload(customer["id"], product["id"]),
    ).json()

    open_pdf = client.get(f"/api/sales-orders/{created['id']}/pdf", headers=HEADERS)
    order = db_session.get(SalesOrder, UUID(created["id"]))
    assert order is not None
    order.status = "assigned_to_route"
    db_session.commit()
    assigned_pdf = client.get(f"/api/sales-orders/{created['id']}/pdf", headers=HEADERS)

    assert open_pdf.status_code == 200
    assert open_pdf.headers["content-type"] == "application/pdf"
    assert open_pdf.content.startswith(b"%PDF")
    assert assigned_pdf.status_code == 200
    assert assigned_pdf.content.startswith(b"%PDF")


def test_download_sales_order_pdf_blocks_invoiced_and_cancelled_orders(
    client: TestClient,
    db_session: Session,
) -> None:
    customer = create_customer(client)
    product = create_product(client)
    first = client.post(
        "/api/sales-orders",
        headers=HEADERS,
        json=sales_order_payload(customer["id"], product["id"]),
    ).json()
    second = client.post(
        "/api/sales-orders",
        headers=HEADERS,
        json=sales_order_payload(customer["id"], product["id"], customer_po_number="CPO-124"),
    ).json()

    invoiced_order = db_session.get(SalesOrder, UUID(first["id"]))
    assert invoiced_order is not None
    invoiced_order.status = "invoiced"
    db_session.commit()
    invoiced_pdf = client.get(f"/api/sales-orders/{first['id']}/pdf", headers=HEADERS)
    cancelled = client.post(f"/api/sales-orders/{second['id']}/cancel", headers=HEADERS)
    cancelled_pdf = client.get(f"/api/sales-orders/{second['id']}/pdf", headers=HEADERS)

    expected = "Sales Order PDF is only available for Open or Assigned to Route sales orders."
    assert cancelled.status_code == 200
    assert invoiced_pdf.status_code == 409
    assert invoiced_pdf.json()["detail"] == expected
    assert cancelled_pdf.status_code == 409
    assert cancelled_pdf.json()["detail"] == expected


def test_read_and_filter_sales_orders(client: TestClient) -> None:
    customer = create_customer(client)
    product = create_product(client)
    created = client.post(
        "/api/sales-orders",
        headers=HEADERS,
        json=sales_order_payload(customer["id"], product["id"]),
    ).json()

    detail = client.get(f"/api/sales-orders/{created['id']}", headers=HEADERS)
    by_number = client.get("/api/sales-orders?search=00001", headers=HEADERS)
    by_customer = client.get("/api/sales-orders?search=KATAE", headers=HEADERS)
    by_customer_po = client.get("/api/sales-orders?search=CPO-123", headers=HEADERS)
    by_status = client.get("/api/sales-orders?status=open", headers=HEADERS)
    by_date = client.get(
        "/api/sales-orders?date_from=2026-07-10&date_to=2026-07-10",
        headers=HEADERS,
    )

    assert detail.status_code == 200
    assert detail.json()["sales_order_id"] == "00001"
    assert by_number.json()["total"] == 1
    assert by_customer.json()["total"] == 1
    assert by_customer_po.json()["total"] == 1
    assert by_status.json()["total"] == 1
    assert by_date.json()["total"] == 1
