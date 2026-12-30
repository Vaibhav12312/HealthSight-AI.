import uuid

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ("accounts", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Patient",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("is_deleted", models.BooleanField(db_index=True, default=False)),
                ("deleted_at", models.DateTimeField(blank=True, null=True)),
                ("mrn", models.CharField(db_index=True, max_length=32, unique=True)),
                ("first_name", models.CharField(db_index=True, max_length=100)),
                ("last_name", models.CharField(db_index=True, max_length=100)),
                ("date_of_birth", models.DateField(db_index=True)),
                ("gender", models.CharField(choices=[("MALE", "Male"), ("FEMALE", "Female"), ("OTHER", "Other"), ("UNKNOWN", "Prefer not to say")], db_index=True, default="UNKNOWN", max_length=16)),
                ("blood_group", models.CharField(choices=[("A+", "A+"), ("A-", "A-"), ("B+", "B+"), ("B-", "B-"), ("AB+", "AB+"), ("AB-", "AB-"), ("O+", "O+"), ("O-", "O-"), ("UNKNOWN", "Unknown")], default="UNKNOWN", max_length=10)),
                ("phone_number", models.CharField(blank=True, default="", max_length=30)),
                ("email", models.EmailField(blank=True, default="", max_length=254)),
                ("address", models.TextField(blank=True, default="")),
                ("emergency_contact_name", models.CharField(blank=True, default="", max_length=150)),
                ("emergency_contact_phone", models.CharField(blank=True, default="", max_length=30)),
                ("primary_diagnosis_category", models.CharField(blank=True, db_index=True, default="General Medicine", max_length=120)),
                ("status", models.CharField(choices=[("ACTIVE", "Active"), ("ADMITTED", "Admitted"), ("DISCHARGED", "Discharged"), ("CRITICAL", "Critical"), ("INACTIVE", "Inactive")], db_index=True, default="ACTIVE", max_length=20)),
                ("smoking_status", models.CharField(blank=True, default="UNKNOWN", max_length=30)),
                ("height_cm", models.FloatField(blank=True, null=True)),
                ("weight_kg", models.FloatField(blank=True, null=True)),
                ("is_synthetic", models.BooleanField(db_index=True, default=False)),
                ("assigned_nurses", models.ManyToManyField(blank=True, related_name="assigned_patients", to=settings.AUTH_USER_MODEL)),
                ("department", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="patients", to="accounts.department")),
                ("primary_physician", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="primary_patients", to=settings.AUTH_USER_MODEL)),
            ],
            options={
                "ordering": ["-created_at"],
                "indexes": [
                    models.Index(fields=["last_name", "first_name"], name="patients_name_idx"),
                    models.Index(fields=["department", "status"], name="patients_dept_status_idx"),
                ],
            },
        ),
    ]
