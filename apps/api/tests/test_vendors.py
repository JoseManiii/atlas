from uuid import UUID

from fastapi.testclient import TestClient

COMPANY_ID = "00000000-0000-4000-8000-000000000001"
HEADERS = {"X-Company-Id": COMPANY_ID}


def test_list_vendors_empty(client: TestClient) -> None:
    response = client.get("/api/vendors", headers=HEADERS)

    assert response.status_code == 200
    assert response.json() == {"items": [], "page": 1, "page_size": 50, "total": 0}


def test_create_vendors_assigns_sequential_vendor_ids(client: TestClient) -> None:
    first = client.post("/api/vendors", headers=HEADERS, json={"name": "Harbor Supply"})
    second = client.post("/api/vendors", headers=HEADERS, json={"name": "North Coast Paper"})

    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json()["vendor_id"] == "00001"
    assert second.json()["vendor_id"] == "00002"
    assert UUID(first.json()["id"])


def test_vendor_name_is_required(client: TestClient) -> None:
    response = client.post("/api/vendors", headers=HEADERS, json={"phone": "555-0100"})

    assert response.status_code == 422


def test_read_update_and_filter_vendors(client: TestClient) -> None:
    created = client.post(
        "/api/vendors",
        headers=HEADERS,
        json={
            "name": "Magic Paper Supply",
            "contact_name": "Iris Rivera",
            "payment_terms": "Net 30",
            "phone": "787-555-0101",
        },
    )
    assert created.status_code == 201
    vendor_id = created.json()["id"]

    detail = client.get(f"/api/vendors/{vendor_id}", headers=HEADERS)
    assert detail.status_code == 200
    assert detail.json()["vendor_id"] == "00001"

    updated = client.patch(
        f"/api/vendors/{vendor_id}",
        headers=HEADERS,
        json={"status": "inactive", "payment_terms": "Net 60"},
    )
    assert updated.status_code == 200
    assert updated.json()["status"] == "inactive"
    assert updated.json()["payment_terms"] == "Net 60"

    by_search = client.get("/api/vendors?search=Iris", headers=HEADERS)
    assert by_search.status_code == 200
    assert by_search.json()["total"] == 1

    by_status = client.get("/api/vendors?status=active", headers=HEADERS)
    assert by_status.status_code == 200
    assert by_status.json()["total"] == 0

    by_terms = client.get("/api/vendors?payment_terms=Net%2060", headers=HEADERS)
    assert by_terms.status_code == 200
    assert by_terms.json()["total"] == 1
