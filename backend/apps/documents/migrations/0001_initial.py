import uuid

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="MedicalDocument",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("is_deleted", models.BooleanField(db_index=True, default=False)),
                ("deleted_at", models.DateTimeField(blank=True, null=True)),
                ("title", models.CharField(db_index=True, max_length=255)),
                ("description", models.TextField(blank=True, default="")),
                ("category", models.CharField(db_index=True, default="General Clinical Reference", max_length=100)),
                ("file", models.FileField(upload_to="uploads/medical_documents/%Y/%m/")),
                ("file_type", models.CharField(db_index=True, max_length=16)),
                ("file_size_bytes", models.BigIntegerField(default=0)),
                ("sha256_hash", models.CharField(db_index=True, max_length=64)),
                ("version", models.CharField(default="1.0", max_length=32)),
                ("is_educational_demo", models.BooleanField(default=True)),
                ("ingestion_status", models.CharField(choices=[("PENDING", "Pending"), ("PROCESSING", "Processing"), ("INDEXED", "Indexed"), ("FAILED", "Failed")], db_index=True, default="PENDING", max_length=20)),
                ("chunk_count", models.PositiveIntegerField(default=0)),
                ("error_message", models.TextField(blank=True, default="")),
                ("uploaded_by", models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="uploaded_documents", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-created_at"]},
        ),
    ]
