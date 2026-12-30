#!/usr/bin/env bash
set -euo pipefail

if [ $# -lt 1 ]; then
  echo "Usage: $0 <path-to-healthsight_pg_TIMESTAMP.sql.gz>"
  exit 1
fi

BACKUP_FILE="$1"
if [ ! -f "$BACKUP_FILE" ]; then
  echo "Backup file not found: $BACKUP_FILE"
  exit 1
fi

echo "SAFETY CHECK: Restoring PostgreSQL from ${BACKUP_FILE}."
read -r -p "Type RESTORE to confirm non-production or approved DR restore: " CONFIRM
if [ "$CONFIRM" != "RESTORE" ]; then
  echo "Restore aborted."
  exit 1
fi

if [ -n "${DATABASE_URL:-}" ]; then
  gunzip -c "$BACKUP_FILE" | psql "${DATABASE_URL}"
else
  gunzip -c "$BACKUP_FILE" | docker compose exec -T postgres psql -U "${POSTGRES_USER:-healthsight_user}" "${POSTGRES_DB:-healthsight_db}"
fi
echo "PostgreSQL restore complete. Run 'python manage.py check' and verify ChromaDB health."
