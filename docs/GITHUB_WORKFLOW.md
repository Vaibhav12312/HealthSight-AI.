# GitHub Repository Management & Governance

## Recommended Branch Protection Rules (`main` and `develop`)
1. Require a pull request before merging (minimum 1 approving review, dismiss stale approvals on new pushes).
2. Require status checks to pass before merging:
   - `backend-quality-and-tests`
   - `frontend-quality-and-build`
   - `docker-ci`
   - `python-and-js-security`
3. Require conversation resolution and linear or squash history.
4. Restrict direct force pushes and branch deletions.

## GitHub Environments & Secrets
Create two GitHub Environments (`staging` and `production`), enabling **Required Reviewers** on `production`:
- **Secrets:** `STAGING_SSH_KEY`, `STAGING_USER`, `STAGING_HOST`, `PROD_SSH_KEY`, `PROD_USER`, `PROD_HOST`
- **Variables:** `STAGING_URL`, `PRODUCTION_URL`
- Container publishing uses scoped `GITHUB_TOKEN` with `packages: write`.
