import uuid
from django.conf import settings
from django.db import models
from common.models import TimeStampedModel

class RAGQueryHistory(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="rag_queries")
    conversation_id = models.UUIDField(default=uuid.uuid4, db_index=True)
    query_text = models.TextField()
    sanitized_query = models.TextField(blank=True, default="")
    response_text = models.TextField()
    retrieved_sources = models.JSONField(default=list)
    relevance_scores = models.JSONField(default=list)
    model_used = models.CharField(max_length=120, default="mock")
    embedding_model = models.CharField(max_length=120, default="all-MiniLM-L6-v2")
    latency_ms = models.FloatField(default=0.0)
    safety_flags = models.JSONField(default=list)
    is_enhanced = models.BooleanField(default=False)
    class Meta:
        ordering = ["-created_at"]
