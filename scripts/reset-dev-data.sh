#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
API_DIR="$ROOT_DIR/apps/api"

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

"$PYTHON_BIN" -m alembic upgrade head
"$PYTHON_BIN" -m app.db.reset_dev_data
