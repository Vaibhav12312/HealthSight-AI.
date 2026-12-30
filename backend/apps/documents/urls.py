from django.urls import path
from .views import DocumentDetailView, DocumentListView, DocumentReindexView, DocumentUploadView
urlpatterns = [
    path("upload/", DocumentUploadView.as_view(), name="documents-upload"),
    path("", DocumentListView.as_view(), name="documents-list"),
    path("<uuid:pk>/", DocumentDetailView.as_view(), name="documents-detail"),
    path("<uuid:pk>/reindex/", DocumentReindexView.as_view(), name="documents-reindex"),
]
