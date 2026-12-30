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
            name="TriageAssessment",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("is_deleted", models.BooleanField(db_index=True, default=False)),
                ("deleted_at", models.DateTimeField(blank=True, null=True)),
                ("chief_complaint", models.CharField(max_length=255)),
                ("symptoms", models.JSONField(default=list)),
                ("vitals_snapshot", models.JSONField(default=dict)),
                ("clinical_observations", models.TextField(blank=True, default="")),
                ("protocol_name", models.CharField(default="Configurable 5-Tier Triage Template (Demo)", max_length=120)),
                ("protocol_version", models.CharField(default="1.0-configurable", max_length=40)),
                ("algorithmic_suggestion", models.CharField(choices=[("LEVEL_1_IMMEDIATE", "Level 1 - Immediate Resuscitation Alert"), ("LEVEL_2_EMERGENT", "Level 2 - Emergent / High Acuity"), ("LEVEL_3_URGENT", "Level 3 - Urgent"), ("LEVEL_4_LESS_URGENT", "Level 4 - Less Urgent"), ("LEVEL_5_NON_URGENT", "Level 5 - Non-Urgent")], db_index=True, max_length=30)),
                ("clinician_approved_level", models.CharField(blank=True, choices=[("LEVEL_1_IMMEDIATE", "Level 1 - Immediate Resuscitation Alert"), ("LEVEL_2_EMERGENT", "Level 2 - Emergent / High Acuity"), ("LEVEL_3_URGENT", "Level 3 - Urgent"), ("LEVEL_4_LESS_URGENT", "Level 4 - Less Urgent"), ("LEVEL_5_NON_URGENT", "Level 5 - Non-Urgent")], db_index=True, default="", max_length=30)),
                ("clinician_approved_at", models.DateTimeField(blank=True, null=True)),
                ("escalation_required", models.BooleanField(db_index=True, default=False)),
                ("escalation_warnings", models.JSONField(default=list)),
                ("risk_indicators", models.JSONField(default=list)),
                ("explanation", models.TextField()),
                ("clinician_reviewer", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="approved_triages", to=settings.AUTH_USER_MODEL)),
                ("created_by", models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="created_triages", to=settings.AUTH_USER_MODEL)),
                ("patient", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="triage_assessments", to="patients.patient")),
            ],
            options={"ordering": ["-created_at"]},
        ),
    ]
