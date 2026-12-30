#!/usr/bin/env bash
set -euo pipefail

TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_DIR="${BACKUP_DIR:-./backups}"
RETENTION_DAYS="${RETENTION_DAYS:-14}"
mkdir -p "$BACKUP_DIR"

echo "[1/3] Backing up PostgreSQL..."
if [ -n "${DATABASE_URL:-}" ]; then
  pg_dump "${DATABASE_URL}" | gzip > "${BACKUP_DIR}/healthsight_pg_${TIMESTAMP}.sql.gz"
else
  docker compose exec -T postgres pg_dump -U "${POSTGRES_USER:-healthsight_user}" "${POSTGRES_DB:-healthsight_db}" \
    | gzip > "${BACKUP_DIR}/healthsight_pg_${TIMESTAMP}.sql.gz"
fi

echo "[2/3] Backing up ChromaDB persistent storage..."
if [ -d "${CHROMA_PERSIST_DIRECTORY:-./backend/chroma_data}" ]; then
  tar -czf "${BACKUP_DIR}/healthsight_chroma_${TIMESTAMP}.tar.gz" "${CHROMA_PERSIST_DIRECTORY:-./backend/chroma_data}"
else
  docker run --rm -v healthsight-ai_chroma_data:/data -v "$(pwd)/${BACKUP_DIR}":/backup alpine \
    tar -czf "/backup/healthsight_chroma_${TIMESTAMP}.tar.gz" -C /data . || true
fi

echo "[3/3] Applying retention policy (${RETENTION_DAYS} days)..."
find "$BACKUP_DIR" -type f -name "healthsight_*.gz" -mtime "+${RETENTION_DAYS}" -delete

echo "Backup completed cleanly in ${BACKUP_DIR}."
