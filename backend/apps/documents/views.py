from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from common.permissions import IsClinicalStaff, IsSuperOrHospitalAdmin
from .models import MedicalDocument
from .serializers import MedicalDocumentSerializer, MedicalDocumentUploadSerializer
from .services import DocumentService

class DocumentUploadView(APIView):
    permission_classes = [IsClinicalStaff]
    parser_classes = [MultiPartParser, FormParser]
    def post(self, request):
        s = MedicalDocumentUploadSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        d = s.validated_data
        doc = DocumentService.upload_and_queue(uploaded_file=d["file"], title=d["title"], category=d["category"], description=d["description"], version=d["version"], user=request.user, request=request)
        doc.refresh_from_db()
        return Response({"success": True, "document": MedicalDocumentSerializer(doc).data}, status=status.HTTP_201_CREATED)

class DocumentListView(generics.ListAPIView):
    serializer_class = MedicalDocumentSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["file_type", "category", "ingestion_status"]
    search_fields = ["title", "description", "category"]
    def get_queryset(self):
        return MedicalDocument.objects.select_related("uploaded_by").all()

class DocumentDetailView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request, pk):
        return Response(MedicalDocumentSerializer(get_object_or_404(MedicalDocument, id=pk)).data)
    def delete(self, request, pk):
        if not IsSuperOrHospitalAdmin().has_permission(request, self):
            return Response({"success": False, "error": {"message": "Admin permission required."}}, status=403)
        DocumentService.delete_document(doc=get_object_or_404(MedicalDocument, id=pk), user=request.user, request=request)
        return Response(status=status.HTTP_204_NO_CONTENT)

class DocumentReindexView(APIView):
    permission_classes = [IsClinicalStaff]
    def post(self, request, pk):
        doc = get_object_or_404(MedicalDocument, id=pk)
        DocumentService.reindex_document(doc=doc, user=request.user, request=request)
        doc.refresh_from_db()
        return Response({"success": True, "document": MedicalDocumentSerializer(doc).data})
