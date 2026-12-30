# Production Deployment Guide (Linux + Docker Compose + Nginx + TLS)

## 1. Server Provisioning
- Ubuntu 22.04/24.04 LTS with Docker Engine + Docker Compose plugin, UFW firewall allowing only ports `22`, `80`, `443`.
- Place repository in `/opt/healthsight-ai`, create `.env` from `.env.example` with strong random `SECRET_KEY`, `POSTGRES_PASSWORD`, `DEBUG=False`, `ALLOWED_HOSTS=yourdomain.com`, and `SECURE_SSL_REDIRECT=True`.

## 2. TLS / HTTPS Configuration
- Terminate HTTPS using Certbot / Let's Encrypt or an upstream cloud load balancer, mounting certificates into Nginx port `443` and redirecting port `80` -> `443`.

## 3. Deploying a Release
```bash
IMAGE_TAG=v1.0.0 bash scripts/deploy.sh production
```
The deployment script takes a pre-deploy backup, pulls immutable GHCR images, applies non-destructive Django migrations, updates containers, and verifies `/api/v1/system/health/`.

## 4. Rollback Procedure
```bash
IMAGE_TAG=v0.9.0 docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```
If a migration requires data restoration, restore the pre-deployment PostgreSQL snapshot via `scripts/restore_database.sh`.
