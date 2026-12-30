import uuid

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ("patients", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="ClinicalAssessment",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("is_deleted", models.BooleanField(db_index=True, default=False)),
                ("deleted_at", models.DateTimeField(blank=True, null=True)),
                ("chief_complaint", models.CharField(max_length=255)),
                ("clinical_summary", models.TextField(blank=True, default="")),
                ("structured_inputs", models.JSONField(default=dict)),
                ("status", models.CharField(choices=[("PENDING", "Pending Review"), ("COMPLETED", "Completed"), ("REVIEWED", "Clinician Reviewed")], db_index=True, default="PENDING", max_length=20)),
                ("reviewed_at", models.DateTimeField(blank=True, null=True)),
                ("assessor", models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="clinical_assessments", to=settings.AUTH_USER_MODEL)),
                ("patient", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="clinical_assessments", to="patients.patient")),
                ("reviewed_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="reviewed_assessments", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-created_at"]},
        ),
        migrations.CreateModel(
            name="RiskAssessment",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("is_deleted", models.BooleanField(db_index=True, default=False)),
                ("deleted_at", models.DateTimeField(blank=True, null=True)),
                ("model_name", models.CharField(default="HealthSight-Educational-Risk-Model", max_length=150)),
                ("model_version", models.CharField(default="1.0.0-simulated", max_length=40)),
                ("is_validated_clinical_tool", models.BooleanField(default=False)),
                ("risk_score", models.FloatField()),
                ("risk_category", models.CharField(choices=[("LOW", "Low Risk"), ("MODERATE", "Moderate Risk"), ("HIGH", "High Risk"), ("CRITICAL", "Critical Risk")], db_index=True, max_length=20)),
                ("data_completeness_ratio", models.FloatField(default=1.0)),
                ("uncertainty_note", models.TextField(default="")),
                ("contributing_factors", models.JSONField(default=list)),
                ("missing_data_indicators", models.JSONField(default=list)),
                ("explanation", models.TextField()),
                ("limitations", models.TextField()),
                ("evidence_references", models.JSONField(default=list)),
                ("input_snapshot", models.JSONField(default=dict)),
                ("assessed_by", models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="risk_assessments", to=settings.AUTH_USER_MODEL)),
                ("clinical_assessment", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="risk_assessments", to="assessments.clinicalassessment")),
                ("patient", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="risk_assessments", to="patients.patient")),
            ],
            options={"ordering": ["-created_at"]},
        ),
        migrations.CreateModel(
            name="RiskHistory",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("risk_score", models.FloatField()),
                ("risk_category", models.CharField(db_index=True, max_length=20)),
                ("delta_from_previous", models.FloatField(blank=True, null=True)),
                ("patient", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="risk_history", to="patients.patient")),
                ("risk_assessment", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="history_entries", to="assessments.riskassessment")),
            ],
            options={"ordering": ["-created_at"]},
        ),
    ]
