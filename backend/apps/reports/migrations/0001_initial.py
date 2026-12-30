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
            name="Report",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("is_deleted", models.BooleanField(db_index=True, default=False)),
                ("deleted_at", models.DateTimeField(blank=True, null=True)),
                ("report_type", models.CharField(choices=[("PATIENT_SUMMARY", "Patient Summary"), ("CLINICAL_ASSESSMENT", "Clinical Assessment"), ("RISK_ASSESSMENT", "Risk Assessment"), ("EMERGENCY_TRIAGE", "Emergency Triage"), ("POPULATION_ANALYTICS", "Population Analytics"), ("DATA_QUALITY", "Data Quality"), ("CSV_EXPORT", "CSV Export")], db_index=True, max_length=40)),
                ("title", models.CharField(max_length=255)),
                ("file_format", models.CharField(default="PDF", max_length=10)),
                ("file_path", models.CharField(blank=True, default="", max_length=500)),
                ("status", models.CharField(default="READY", max_length=20)),
                ("parameters", models.JSONField(blank=True, default=dict)),
                ("download_count", models.PositiveIntegerField(default=0)),
                ("generated_by", models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="generated_reports", to=settings.AUTH_USER_MODEL)),
                ("patient", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="reports", to="patients.patient")),
            ],
            options={"ordering": ["-created_at"]},
        ),
    ]
