from django.urls import path
from .views import ChromaCollectionStatsView, RAGEnhancedQueryView, RAGHistoryView, RAGQueryView
urlpatterns = [
    path("query/", RAGQueryView.as_view(), name="rag-query"),
    path("enhanced-query/", RAGEnhancedQueryView.as_view(), name="rag-enhanced-query"),
    path("history/", RAGHistoryView.as_view(), name="rag-history"),
    path("stats/", ChromaCollectionStatsView.as_view(), name="rag-stats"),
]
