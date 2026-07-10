# Atlas API

FastAPI backend for Atlas.

## Local Development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cd ../..
./scripts/dev-backend.sh
```

The health check is available at `GET /health`.

For backend tests, run:

```bash
cd ../..
./scripts/test-backend.sh
```

The helper scripts create `apps/api/.env` only if it is missing and validate that
`CORS_ORIGINS` uses JSON format:

```bash
CORS_ORIGINS=["http://localhost:3000","http://127.0.0.1:3000"]
```

## Foundation Routes

The clean foundation keeps only health, company, and user plumbing active.

Key endpoints:

- `GET /companies`
- `POST /companies`
- `GET /companies/{company_id}`
- `PATCH /companies/{company_id}`
- `GET /companies/{company_id}/users`
- `GET /companies/{company_id}/users/{user_id}`
- `PATCH /companies/{company_id}/users/{user_id}`
- `POST /users`

## Seed Data

Normal local development starts with a clean operational database. `python -m
app.db.seed` is intentionally a no-op in foundation mode and does not create
demo records.
