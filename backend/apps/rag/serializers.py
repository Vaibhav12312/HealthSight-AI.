from rest_framework import serializers
from .models import RAGQueryHistory

class RAGQueryRequestSerializer(serializers.Serializer):
    query = serializers.CharField(min_length=2, max_length=2000)
    conversation_id = serializers.UUIDField(required=False, allow_null=True)
    top_k = serializers.IntegerField(required=False, min_value=1, max_value=12, default=5)
    relevance_threshold = serializers.FloatField(required=False, min_value=0.0, max_value=1.0, default=0.15)
    source_type = serializers.CharField(required=False, allow_blank=True)

class RAGQueryHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = RAGQueryHistory
        fields = ["id", "conversation_id", "query_text", "sanitized_query", "response_text", "retrieved_sources", "relevance_scores", "model_used", "embedding_model", "latency_ms", "safety_flags", "is_enhanced", "created_at"]
