# Backup & Disaster Recovery Procedure

Running Docker named volumes (`postgres_data`, `chroma_data`) is **not** a backup strategy.
- **Automated Backups:** Schedule `scripts/backup_database.sh` via cron/systemd timer (e.g., daily at 02:00 UTC) and sync encrypted archives off-host (S3/GCS with SSE-KMS).
- **PostgreSQL Restore:** Run `bash scripts/restore_database.sh backups/healthsight_pg_<timestamp>.sql.gz` (requires explicit `RESTORE` confirmation).
- **ChromaDB Recovery:** Restore `healthsight_chroma_<timestamp>.tar.gz` into the Chroma persistence volume OR trigger `POST /api/v1/documents/{id}/reindex/` for every active `MedicalDocument` record stored in PostgreSQL.
- **Quarterly DR Drill:** Restore backups into an isolated staging environment, run `python manage.py check`, query `/api/v1/rag/stats/`, and verify record counts.
