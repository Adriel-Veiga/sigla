#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cleanup() {
  trap - INT TERM EXIT
  jobs -p | xargs -r kill 2>/dev/null || true
}
trap cleanup INT TERM EXIT

echo "API:      http://127.0.0.1:8000/docs"
echo "Frontend: http://127.0.0.1:5173"
echo

(cd "$ROOT_DIR/backend" && .venv/bin/uvicorn app.main:app --reload) &
(cd "$ROOT_DIR/frontend" && npm run dev) &

wait
