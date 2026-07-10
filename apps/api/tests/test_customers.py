from uuid import UUID

from fastapi.testclient import TestClient

COMPANY_ID = "00000000-0000-4000-8000-000000000001"
HEADERS = {"X-Company-Id": COMPANY_ID}


def valid_customer_payload(**overrides: object) -> dict[str, object]:
    payload: dict[str, object] = {
        "name": "KATAE",
        "tax_id": "66-1111111",
        "payment_terms": "Net 30",
        "credit_limit": "2500.00",
        "status": "active",
        "contact_name": "Iris Rivera",
        "phone": "787-555-0101",
        "email": "iris@example.com",
        "billing_street": "100 Billing Ave",
        "billing_city": "San Juan",
        "billing_state": "PR",
        "billing_zip_code": "00901",
        "billing_country": "US",
        "shipping_street": "200 Shipping Ave",
        "shipping_city": "Bayamon",
        "shipping_state": "PR",
        "shipping_zip_code": "00959",
        "shipping_country": "US",
        "notes": "Wholesale account",
    }
    payload.update(overrides)
    return payload


def test_list_customers_empty(client: TestClient) -> None:
    response = client.get("/api/customers", headers=HEADERS)

    assert response.status_code == 200
    assert response.json() == {"items": [], "page": 1, "page_size": 50, "total": 0}


def test_create_customers_assigns_sequential_customer_ids(client: TestClient) -> None:
    first = client.post("/api/customers", headers=HEADERS, json=valid_customer_payload())
    second = client.post(
        "/api/customers",
        headers=HEADERS,
        json=valid_customer_payload(name="PLASTIFAR", email="contact@plastifar.example"),
    )

    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json()["customer_id"] == "00001"
    assert second.json()["customer_id"] == "00002"
    assert UUID(first.json()["id"])


def test_failed_customer_create_does_not_consume_customer_id(client: TestClient) -> None:
    invalid = client.post("/api/customers", headers=HEADERS, json={"phone": "787-555-0199"})
    valid = client.post("/api/customers", headers=HEADERS, json=valid_customer_payload())

    assert invalid.status_code == 422
    assert valid.status_code == 201
    assert valid.json()["customer_id"] == "00001"


def test_customer_name_and_status_are_required(client: TestClient) -> None:
    missing_name = client.post("/api/customers", headers=HEADERS, json={"status": "active"})
    missing_status = client.post(
        "/api/customers",
        headers=HEADERS,
        json=valid_customer_payload(status=None),
    )

    assert missing_name.status_code == 422
    assert missing_status.status_code == 422


def test_read_update_and_filter_customers(client: TestClient) -> None:
    created = client.post("/api/customers", headers=HEADERS, json=valid_customer_payload())
    assert created.status_code == 201
    customer_id = created.json()["id"]

    detail = client.get(f"/api/customers/{customer_id}", headers=HEADERS)
    assert detail.status_code == 200
    assert detail.json()["customer_id"] == "00001"
    assert detail.json()["credit_limit"] == "2500.00"

    updated = client.patch(
        f"/api/customers/{customer_id}",
        headers=HEADERS,
        json={"status": "inactive", "payment_terms": "Net 60", "credit_limit": "1500.00"},
    )
    invalid_update = client.patch(
        f"/api/customers/{customer_id}",
        headers=HEADERS,
        json={"name": " "},
    )
    assert updated.status_code == 200
    assert updated.json()["status"] == "inactive"
    assert updated.json()["payment_terms"] == "Net 60"
    assert updated.json()["credit_limit"] == "1500.00"
    assert invalid_update.status_code == 422

    by_search = client.get("/api/customers?search=Iris", headers=HEADERS)
    assert by_search.status_code == 200
    assert by_search.json()["total"] == 1

    by_phone = client.get("/api/customers?search=787-555", headers=HEADERS)
    assert by_phone.status_code == 200
    assert by_phone.json()["total"] == 1

    by_status = client.get("/api/customers?status=active", headers=HEADERS)
    assert by_status.status_code == 200
    assert by_status.json()["total"] == 0

    by_terms = client.get("/api/customers?payment_terms=Net%2060", headers=HEADERS)
    assert by_terms.status_code == 200
    assert by_terms.json()["total"] == 1
