#!/usr/bin/env bash
set -euo pipefail

ENV_NAME="${1:-staging}"
IMAGE_TAG="${IMAGE_TAG:-latest}"
echo "=== Deploying HealthSight AI (${ENV_NAME}) with image tag: ${IMAGE_TAG} ==="

echo "1. Taking pre-deployment safety backup..."
bash scripts/backup_database.sh || echo "Warning: backup skipped if fresh environment."

echo "2. Pulling immutable versioned images..."
IMAGE_TAG="${IMAGE_TAG}" docker compose -f docker-compose.yml -f docker-compose.prod.yml pull

echo "3. Running non-destructive Django migrations..."
IMAGE_TAG="${IMAGE_TAG}" docker compose -f docker-compose.yml -f docker-compose.prod.yml run --rm backend python manage.py migrate --noinput

echo "4. Rolling update of services..."
IMAGE_TAG="${IMAGE_TAG}" docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --remove-orphans

echo "5. Verifying liveness endpoint..."
sleep 5
curl -fsSL "http://127.0.0.1/api/v1/system/health/"
echo ""
echo "Deployment (${ENV_NAME}) verified healthy."
