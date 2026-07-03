# Atlas API

FastAPI backend for Atlas.

## Local Development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
uvicorn app.main:app --reload
```

The health check is available at `GET /health`.

## Company Domain

The Company Domain includes companies, company-scoped users, and company-scoped warehouses.

Key endpoints:

- `GET /companies`
- `POST /companies`
- `GET /companies/{company_id}`
- `PATCH /companies/{company_id}`
- `GET /companies/{company_id}/users`
- `GET /companies/{company_id}/users/{user_id}`
- `PATCH /companies/{company_id}/users/{user_id}`
- `POST /users`
- `GET /companies/{company_id}/warehouses`
- `POST /companies/{company_id}/warehouses`
- `GET /companies/{company_id}/warehouses/{warehouse_id}`
- `PATCH /companies/{company_id}/warehouses/{warehouse_id}`

## Domain Foundation Seed

After applying migrations, load demo data with:

```bash
python -m app.db.seed
```

The seed creates one demo company with users, warehouse, products, vendors, customers, inventory, orders, actions, events, notes, and documents.
