# CI/CD Pipeline Architecture (GitHub Actions)

HealthSight AI splits automation into 5 least-privilege workflows under `.github/workflows/`:
1. **`backend-ci.yml`:** Starts PostgreSQL 16 + Redis 7 services, blocks FAISS imports, runs Ruff lint/format, MyPy, Bandit, `manage.py check`, `makemigrations --check`, and Pytest with an 80% minimum coverage gate; uploads JUnit XML & HTML coverage.
2. **`frontend-ci.yml`:** Runs `npm ci`, ESLint (`--max-warnings=0`), Prettier check, Vitest coverage, and Vite production build; uploads `dist/` and `coverage/`.
3. **`docker-build.yml`:** Validates both dev and prod Compose files, builds multi-stage images with Buildx GHA cache, scans PR images with Trivy, and pushes tagged images to `ghcr.io` on `main` and `v*.*.*` tags.
4. **`security-scan.yml`:** Runs Bandit, `pip-audit`, `npm audit`, Trivy filesystem/IaC/secret scan, and GitHub CodeQL (`python`, `javascript-typescript`), archiving all reports as CI artifacts.
5. **`deploy.yml`:** Deploys to `staging`, runs health smoke checks, and requires explicit **GitHub Environment approval** before deploying to `production`.
