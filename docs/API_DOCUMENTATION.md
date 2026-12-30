# REST API Reference (`/api/v1/`)
Interactive Swagger UI is served at `/api/v1/docs/` and ReDoc at `/api/v1/redoc/`.
- Auth: `POST /auth/register/`, `/auth/login/`, `/auth/logout/`, `/auth/refresh/`, `GET/PATCH /auth/me/`, `/auth/password-reset/`
- Patients: CRUD `/patients/`, `GET /patients/{id}/activity/`
- Records: CRUD `/medical-records/`, `/medical-records/vitals/`, `/allergies/`, `/medications/`
- Analytics: `GET /analytics/dashboard/`, `/population/trends/`, `/risk-distribution/`, `/department-statistics/`, `/data-quality/`
- Risk & Triage: `POST /assessments/risk/`, `GET /assessments/`, `POST /triage/assess/`, `POST /triage/{id}/approve/`, `GET /triage/history/`
- RAG & Documents: `POST /rag/query/`, `/rag/enhanced-query/`, `GET /rag/history/`, `GET /rag/stats/`, `POST /documents/upload/`, `POST /documents/{id}/reindex/`
- Reports & Governance: `POST /reports/patient-summary/`, `/risk-report/`, `/emergency-report/`, `/analytics-report/`, `/export-csv/`, `GET /reports/{id}/download/`, `GET /audit/logs/`, `GET /system/health/`, `GET /system/status/`
