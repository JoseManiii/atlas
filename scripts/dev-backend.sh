#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
API_DIR="$ROOT_DIR/apps/api"
REQUIRED_CORS='CORS_ORIGINS=["http://localhost:3000","http://127.0.0.1:3000"]'

cd "$API_DIR"

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created apps/api/.env from .env.example."
fi

if [ -f .venv/bin/activate ]; then
  # shellcheck source=/dev/null
  source .venv/bin/activate
else
  echo "No apps/api/.venv found; using the current Python environment."
fi

PYTHON_BIN="$(command -v python || command -v python3 || true)"
if [ -z "$PYTHON_BIN" ]; then
  echo "Python was not found. Install Python 3.12 or create apps/api/.venv first." >&2
  exit 1
fi

"$PYTHON_BIN" - <<'PY'
import json
import sys
from pathlib import Path

required = 'CORS_ORIGINS=["http://localhost:3000","http://127.0.0.1:3000"]'
env_path = Path(".env")

cors_line = None
for line in env_path.read_text().splitlines():
    stripped = line.strip()
    if stripped and not stripped.startswith("#") and stripped.startswith("CORS_ORIGINS="):
        cors_line = stripped
        break

if cors_line is None:
    print("Invalid apps/api/.env: CORS_ORIGINS is missing.", file=sys.stderr)
    print(f"Use this exact value:\n{required}", file=sys.stderr)
    sys.exit(1)

value = cors_line.split("=", 1)[1].strip()
try:
    origins = json.loads(value)
except json.JSONDecodeError:
    print("Invalid apps/api/.env: CORS_ORIGINS must be a JSON array.", file=sys.stderr)
    print(f"Use this exact value:\n{required}", file=sys.stderr)
    sys.exit(1)

if not isinstance(origins, list) or not all(isinstance(origin, str) for origin in origins):
    print("Invalid apps/api/.env: CORS_ORIGINS must be a JSON array of strings.", file=sys.stderr)
    print(f"Use this exact value:\n{required}", file=sys.stderr)
    sys.exit(1)
PY

"$PYTHON_BIN" -m alembic upgrade head
echo "Skipping seed: clean foundation mode does not create demo data."
"$PYTHON_BIN" -m pytest tests/test_health.py tests/test_clean_foundation.py tests/test_company_profiles.py tests/test_vendors.py tests/test_products.py tests/test_purchase_orders.py tests/test_customers.py tests/test_sales_orders.py tests/test_shipping.py
"$PYTHON_BIN" -m uvicorn app.main:app --reload
