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
            name="Allergy",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("is_deleted", models.BooleanField(db_index=True, default=False)),
                ("deleted_at", models.DateTimeField(blank=True, null=True)),
                ("allergen", models.CharField(max_length=150)),
                ("reaction", models.CharField(max_length=255)),
                ("severity", models.CharField(choices=[("MILD", "Mild"), ("MODERATE", "Moderate"), ("SEVERE", "Severe"), ("LIFE_THREATENING", "Life-Threatening")], default="MODERATE", max_length=20)),
                ("is_active", models.BooleanField(default=True)),
                ("patient", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="allergies", to="patients.patient")),
                ("verified_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
            ],
            options={"abstract": False},
        ),
        migrations.CreateModel(
            name="Medication",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("is_deleted", models.BooleanField(db_index=True, default=False)),
                ("deleted_at", models.DateTimeField(blank=True, null=True)),
                ("name", models.CharField(max_length=150)),
                ("dosage", models.CharField(max_length=100)),
                ("frequency", models.CharField(max_length=100)),
                ("route", models.CharField(default="Oral", max_length=50)),
                ("start_date", models.DateField()),
                ("end_date", models.DateField(blank=True, null=True)),
                ("prescribing_clinician", models.CharField(blank=True, default="", max_length=150)),
                ("is_active", models.BooleanField(db_index=True, default=True)),
                ("notes", models.TextField(blank=True, default="")),
                ("patient", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="medications", to="patients.patient")),
            ],
            options={"abstract": False},
        ),
        migrations.CreateModel(
            name="PatientMedicalRecord",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("is_deleted", models.BooleanField(db_index=True, default=False)),
                ("deleted_at", models.DateTimeField(blank=True, null=True)),
                ("record_type", models.CharField(choices=[("CONSULTATION", "Consultation"), ("LAB_RESULT", "Laboratory Result"), ("DISCHARGE_SUMMARY", "Discharge Summary"), ("IMAGING", "Imaging Report"), ("PROGRESS_NOTE", "Progress Note")], db_index=True, default="CONSULTATION", max_length=30)),
                ("encounter_date", models.DateTimeField(db_index=True)),
                ("diagnosis_code", models.CharField(blank=True, default="", max_length=40)),
                ("diagnosis_summary", models.CharField(max_length=255)),
                ("clinical_notes", models.TextField(blank=True, default="")),
                ("lab_metrics", models.JSONField(blank=True, default=dict)),
                ("patient", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="medical_records", to="patients.patient")),
                ("recorded_by", models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="recorded_medical_records", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-encounter_date"]},
        ),
        migrations.CreateModel(
            name="VitalSign",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("is_deleted", models.BooleanField(db_index=True, default=False)),
                ("deleted_at", models.DateTimeField(blank=True, null=True)),
                ("recorded_at", models.DateTimeField(db_index=True)),
                ("systolic_bp", models.PositiveSmallIntegerField(blank=True, null=True)),
                ("diastolic_bp", models.PositiveSmallIntegerField(blank=True, null=True)),
                ("heart_rate", models.PositiveSmallIntegerField(blank=True, null=True)),
                ("respiratory_rate", models.PositiveSmallIntegerField(blank=True, null=True)),
                ("temperature_c", models.FloatField(blank=True, null=True)),
                ("oxygen_saturation", models.FloatField(blank=True, null=True)),
                ("blood_glucose_mg_dl", models.FloatField(blank=True, null=True)),
                ("pain_score", models.PositiveSmallIntegerField(blank=True, null=True)),
                ("notes", models.TextField(blank=True, default="")),
                ("patient", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="vital_signs", to="patients.patient")),
                ("recorded_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-recorded_at"]},
        ),
    ]
