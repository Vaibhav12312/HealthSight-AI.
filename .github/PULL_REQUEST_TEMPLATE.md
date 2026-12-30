## Description
Summarize the changes in this pull request and reference related issue(s).

## Type of Change
- [ ] `feat:` New feature
- [ ] `fix:` Bug fix
- [ ] `security:` Security hardening or vulnerability fix
- [ ] `ci:` / `build:` DevOps, Docker, or CI/CD change
- [ ] `docs:` Documentation update
- [ ] `test:` Automated test additions

## Verification Checklist
- [ ] Backend Pytest suite passes (`pytest --cov=apps`)
- [ ] Frontend Vitest suite & Vite build pass (`npm run test -- --run && npm run build`)
- [ ] Linters & security scans pass (`ruff`, `bandit`, `eslint`, `prettier`)
- [ ] No secrets, `.env` files, real PHI, or FAISS imports introduced
- [ ] Database migrations generated and verified (if models changed)
