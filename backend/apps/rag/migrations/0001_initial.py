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
            name="RAGQueryHistory",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("conversation_id", models.UUIDField(db_index=True, default=uuid.uuid4)),
                ("query_text", models.TextField()),
                ("sanitized_query", models.TextField(blank=True, default="")),
                ("response_text", models.TextField()),
                ("retrieved_sources", models.JSONField(default=list)),
                ("relevance_scores", models.JSONField(default=list)),
                ("model_used", models.CharField(default="mock", max_length=120)),
                ("embedding_model", models.CharField(default="all-MiniLM-L6-v2", max_length=120)),
                ("latency_ms", models.FloatField(default=0.0)),
                ("safety_flags", models.JSONField(default=list)),
                ("is_enhanced", models.BooleanField(default=False)),
                ("user", models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="rag_queries", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-created_at"]},
        ),
    ]
