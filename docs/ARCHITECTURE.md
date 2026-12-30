# System Architecture
HealthSight AI implements a 4-tier layered architecture:
1. **React + Vite SPA:** Responsive enterprise UI with lazy-loaded routes, Axios JWT interceptor, and light/dark design tokens.
2. **Django REST Framework API (`/api/v1/`):** Versioned views delegating all domain rules to dedicated service classes.
3. **Domain Service Layer:** `PatientService`, `AssessmentService` + `ExplainableRiskEngine`, `TriageService` + `ConfigurableTriageEngine`, `AnalyticsService` + `DataQualityEngine`, `ChromaService`, `RAGPipeline`, `ReportService`, `AuditService`.
4. **Data & Infrastructure:** PostgreSQL (transactional EHR/analytics/audit), ChromaDB (medical knowledge vectors only), Redis + Celery (async ingestion & reporting), Nginx reverse proxy.
