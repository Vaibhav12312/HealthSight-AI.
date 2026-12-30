import uuid

from django.conf import settings
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from apps.audit.services import AuditService

from .models import RAGQueryHistory
from .serializers import RAGQueryHistorySerializer, RAGQueryRequestSerializer
from .services.chroma_service import ChromaService
from .services.evaluation_service import RAGEvaluationService
from .services.rag_pipeline import RAGPipeline


class BaseRAGQueryView(APIView):
    permission_classes = [IsAuthenticated]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "rag"
    enhanced_mode = False

    def post(self, request):
        serializer = RAGQueryRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        cid = data.get("conversation_id") or uuid.uuid4()

        prior_turns = list(
            RAGQueryHistory.objects.filter(user=request.user, conversation_id=cid)
            .order_by("-created_at")[:3]
        )
        prior_turns.reverse()
        conv_history: list[dict[str, str]] = []
        for turn in prior_turns:
            conv_history.append({"role": "user", "content": turn.sanitized_query or turn.query_text})
            conv_history.append({"role": "assistant", "content": turn.response_text[:300]})

        metadata_filter = {"source_type": data["source_type"]} if data.get("source_type") else None
        result = RAGPipeline().run(
            query=data["query"],
            top_k=data["top_k"],
            relevance_threshold=data["relevance_threshold"],
            metadata_filter=metadata_filter,
            conversation_history=conv_history,
            enhanced=self.enhanced_mode,
        )
        evaluation = RAGEvaluationService.evaluate_response(
            answer=result["answer"], sources=result["sources"]
        )
        rec = RAGQueryHistory.objects.create(
            user=request.user,
            conversation_id=cid,
            query_text=data["query"],
            sanitized_query=result["sanitized_query"],
            response_text=result["answer"],
            retrieved_sources=result["sources"],
            relevance_scores=result["relevance_scores"],
            model_used=result["model_used"],
            embedding_model=settings.EMBEDDING_MODEL,
            latency_ms=result["latency_ms"],
            safety_flags=result["safety_flags"],
            is_enhanced=self.enhanced_mode,
        )
        AuditService.log(
            action="RAG_QUERY",
            resource_type="RAGQueryHistory",
            resource_id=str(rec.id),
            user=request.user,
            request=request,
            metadata={"enhanced": self.enhanced_mode, "source_count": len(result["sources"])},
        )
        return Response(
            {
                "success": True,
                "id": str(rec.id),
                "conversation_id": str(cid),
                "evaluation": evaluation,
                **result,
            }
        )


class RAGQueryView(BaseRAGQueryView):
    enhanced_mode = False


class RAGEnhancedQueryView(BaseRAGQueryView):
    enhanced_mode = True


class RAGHistoryView(generics.ListAPIView):
    serializer_class = RAGQueryHistorySerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["conversation_id", "is_enhanced"]

    def get_queryset(self):
        return RAGQueryHistory.objects.filter(user=self.request.user)


class ChromaCollectionStatsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            stats = ChromaService.get_instance().collection_stats()
            return Response({"success": True, **stats})
        except Exception as exc:
            return Response(
                {
                    "success": False,
                    "error": {"message": f"ChromaDB stats unavailable ({type(exc).__name__})."},
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
