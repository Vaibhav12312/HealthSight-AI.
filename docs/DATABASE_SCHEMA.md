# PostgreSQL Database Schema
19 normalized relational tables across 12 Django apps:
`User`, `Role`, `Permission`, `Department`, `Patient`, `PatientMedicalRecord`, `Allergy`, `Medication`, `VitalSign`, `ClinicalAssessment`, `RiskAssessment`, `RiskHistory`, `TriageAssessment`, `MedicalDocument`, `RAGQueryHistory`, `Report`, `AuditLog`, `Notification`, `SystemEvent`.
All clinical tables use UUID primary keys, `created_at`/`updated_at` timestamps, composite indexes, and soft deletion (`is_deleted`, `deleted_at`). `AuditLog` enforces append-only immutability at the ORM level.
