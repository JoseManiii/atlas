from fastapi.testclient import TestClient


def create_company(client: TestClient, name: str = "Caribe Wholesale") -> dict:
    response = client.post(
        "/companies",
        json={
            "name": name,
            "industry": "Wholesale Distribution",
            "currency": "USD",
            "timezone": "America/Puerto_Rico",
        },
    )
    assert response.status_code == 201
    return response.json()


def create_user(client: TestClient, company_id: str, email: str = "ana@example.com") -> dict:
    response = client.post(
        "/users",
        json={
            "company_id": company_id,
            "first_name": "Ana",
            "last_name": "Rivera",
            "email": email,
            "password_hash": "hashed-password",
            "role": "admin",
            "status": "active",
        },
    )
    assert response.status_code == 201
    return response.json()


def create_warehouse(client: TestClient, company_id: str, code: str = "BAY") -> dict:
    response = client.post(
        f"/companies/{company_id}/warehouses",
        json={
            "name": "Bayamon Distribution Center",
            "code": code,
            "status": "active",
            "address_line1": "100 Industrial Ave",
            "address_line2": "Dock 4",
            "city": "Bayamon",
            "region": "PR",
            "postal_code": "00956",
            "country": "PR",
            "timezone": "America/Puerto_Rico",
        },
    )
    assert response.status_code == 201
    return response.json()


def test_company_crud_and_auditing(client: TestClient) -> None:
    company = create_company(client)

    assert company["id"]
    assert company["created_at"]
    assert company["updated_at"]

    get_response = client.get(f"/companies/{company['id']}")
    assert get_response.status_code == 200
    assert get_response.json()["name"] == "Caribe Wholesale"

    update_response = client.patch(
        f"/companies/{company['id']}",
        json={"name": "Caribe Wholesale Group"},
    )
    assert update_response.status_code == 200
    assert update_response.json()["name"] == "Caribe Wholesale Group"

    list_response = client.get("/companies")
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1


def test_user_management_is_company_scoped_and_audited(client: TestClient) -> None:
    company = create_company(client)
    other_company = create_company(client, name="Metro Supply")
    user = create_user(client, company["id"])

    assert user["company_id"] == company["id"]
    assert user["created_at"]
    assert user["updated_at"]

    scoped_response = client.get(f"/companies/{company['id']}/users")
    assert scoped_response.status_code == 200
    assert len(scoped_response.json()) == 1

    cross_tenant_response = client.get(f"/companies/{other_company['id']}/users/{user['id']}")
    assert cross_tenant_response.status_code == 404

    update_response = client.patch(
        f"/companies/{company['id']}/users/{user['id']}",
        json={"status": "invited"},
    )
    assert update_response.status_code == 200
    assert update_response.json()["status"] == "invited"


def test_duplicate_user_email_conflicts(client: TestClient) -> None:
    company = create_company(client)
    create_user(client, company["id"])

    response = client.post(
        "/users",
        json={
            "company_id": company["id"],
            "first_name": "Ana",
            "last_name": "Rivera",
            "email": "ana@example.com",
            "password_hash": "hashed-password",
            "role": "operator",
            "status": "active",
        },
    )

    assert response.status_code == 409


def test_warehouse_management_is_company_scoped_and_audited(client: TestClient) -> None:
    company = create_company(client)
    other_company = create_company(client, name="Metro Supply")
    warehouse = create_warehouse(client, company["id"])

    assert warehouse["company_id"] == company["id"]
    assert warehouse["created_at"]
    assert warehouse["updated_at"]

    list_response = client.get(f"/companies/{company['id']}/warehouses")
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1

    cross_tenant_response = client.get(
        f"/companies/{other_company['id']}/warehouses/{warehouse['id']}"
    )
    assert cross_tenant_response.status_code == 404

    update_response = client.patch(
        f"/companies/{company['id']}/warehouses/{warehouse['id']}",
        json={"status": "maintenance"},
    )
    assert update_response.status_code == 200
    assert update_response.json()["status"] == "maintenance"


def test_duplicate_warehouse_code_conflicts_within_company(client: TestClient) -> None:
    company = create_company(client)
    create_warehouse(client, company["id"], code="BAY")

    response = client.post(
        f"/companies/{company['id']}/warehouses",
        json={
            "name": "Backup Bayamon Distribution Center",
            "code": "BAY",
            "status": "active",
            "address_line1": "200 Industrial Ave",
            "address_line2": None,
            "city": "Bayamon",
            "region": "PR",
            "postal_code": "00956",
            "country": "PR",
            "timezone": "America/Puerto_Rico",
        },
    )

    assert response.status_code == 409
