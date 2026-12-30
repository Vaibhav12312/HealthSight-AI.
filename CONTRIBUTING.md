# Contributing to HealthSight AI

## Branching Strategy
- `main`: Production-ready, tag-released code only (protected branch).
- `develop`: Active integration branch for verified features.
- `feature/<ticket>-<short-name>`: New features branched from `develop`.
- `bugfix/<ticket>-<short-name>`: Non-urgent fixes branched from `develop`.
- `hotfix/<ticket>-<short-name>`: Urgent production fixes branched from `main`, merged back to `main` and `develop`.
- `release/vX.Y.Z`: Release stabilization branch prior to tagging `main`.

## Conventional Commits
Use clear prefixes on every commit:
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation updates
- `test:` Automated tests
- `refactor:` Code restructuring without behavior change
- `build:` Docker, dependencies, or build changes
- `ci:` GitHub Actions or pipeline changes
- `chore:` Maintenance tasks
- `perf:` Performance improvements
- `security:` Security hardening or vulnerability remediation

## Pull Request Rules
1. Never commit `.env`, API keys, private keys, or real patient data (PHI).
2. Never import or introduce FAISS; ChromaDB is the exclusive vector database.
3. All Backend CI, Frontend CI, Docker Build, and Security Scan checks must pass before merge.
4. Require at least 1 peer code review approval before merging into `develop` or `main`.
