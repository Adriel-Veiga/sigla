#!/usr/bin/env bash
set -euo pipefail

DB_PATH="${SIGLA_DB_PATH:-/opt/sigla/backend/sigla.db}"
BACKUP_DIR="${SIGLA_BACKUP_DIR:-/var/backups/sigla}"
RETENTION_DAYS="${SIGLA_BACKUP_RETENTION_DAYS:-14}"
PYTHON="${SIGLA_PYTHON:-/opt/sigla/backend/.venv/bin/python}"

if [[ ! -f "$DB_PATH" ]]; then
  echo "Banco não encontrado: $DB_PATH" >&2
  exit 1
fi

install -d -m 700 "$BACKUP_DIR"
timestamp="$(date -u +%Y%m%dT%H%M%SZ)"
destination="$BACKUP_DIR/sigla-$timestamp.db"

"$PYTHON" - "$DB_PATH" "$destination" <<'PY'
import sqlite3
import sys

source, destination = sys.argv[1], sys.argv[2]
with sqlite3.connect(source) as origin, sqlite3.connect(destination) as target:
    origin.backup(target)
PY

find "$BACKUP_DIR" -type f -name 'sigla-*.db' -mtime +"$RETENTION_DAYS" -delete
echo "Backup criado: $destination"
