# DevSecOps & Healthcare Security Posture

- **Static & Dependency Analysis:** Bandit (Python SAST), `pip-audit`, `npm audit`, Trivy (filesystem, IaC, secrets, Docker images), GitHub CodeQL, and weekly Dependabot PRs.
- **Container Hardening:** Multi-stage builds, minimal Alpine/slim images, non-root `appuser` execution in both backend and frontend containers, internal-only Docker network (`internal_net`) for PostgreSQL, Redis, and ChromaDB.
- **Application Security:** PBKDF2 hashing, JWT rotation + blacklisting, account lockout, 7-role RBAC + object-level patient access checks, append-only immutable `AuditLog`, PHI/PII regex masking, and privacy k-anonymity suppression.
- **Compliance Governance:** Before processing real patient data in production, complete a formal jurisdictional compliance assessment (e.g., HIPAA safeguards/BAA, India DPDP Act, GDPR) including disk-level encryption at rest, KMS secret management, and legal review.
