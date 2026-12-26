"""AI views — viewsets"""
from rest_framework import viewsets, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.decorators import action
from django.shortcuts import get_object_or_404
import logging

from ai.models import (
    AIKnowledge, Document, DocumentChunk, ChatHistory,
    ImportJob, ImportProduct, AIRecommendation,
)
from ai.serializers import (
    AIKnowledgeSerializer, DocumentSerializer, ChatHistorySerializer,
    ImportJobSerializer, ImportProductSerializer, AIRecommendationSerializer,
)
from ai.services import (
    gemini_client, rag, semantic_search, pdf_importer,
    comparator, recommender,
)
from ai.services.gemini_client import GeminiError

logger = logging.getLogger(__name__)


class AIKnowledgeViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for AIKnowledge - company knowledge base queries."""

    queryset = AIKnowledge.objects.filter(is_active=True)
    serializer_class = AIKnowledgeSerializer
    filterset_fields = ["source_type", "is_active"]
    search_fields = ["title", "body"]

    def get_queryset(self):
        return AIKnowledge.objects.filter(is_active=True)


class DocumentViewSet(viewsets.ModelViewSet):
    """ViewSet for Document - uploaded PDFs/docs for RAG."""

    queryset = Document.objects.all()
    serializer_class = DocumentSerializer
    filterset_fields = ["status", "uploaded_by"]
    search_fields = ["title"]

    def perform_create(self, serializer):
        serializer.save(uploaded_by=self.request.user if self.request.user.is_authenticated else None)


class ChatHistoryViewSet(viewsets.ModelViewSet):
    """ViewSet for ChatHistory - conversation log for RAG chat."""

    queryset = ChatHistory.objects.all()
    serializer_class = ChatHistorySerializer
    filterset_fields = ["role", "session_id", "user"]
    search_fields = ["session_id", "content"]

    def get_queryset(self):
        user = self.request.user if self.request.user.is_authenticated else None
        if user:
            return ChatHistory.objects.filter(user=user)
        session_id = self.request.query_params.get("session_id")
        if session_id:
            return ChatHistory.objects.filter(session_id=session_id)
        return ChatHistory.objects.none()


class ImportJobViewSet(viewsets.ModelViewSet):
    """ViewSet for ImportJob - PDF catalogue import job."""

    queryset = ImportJob.objects.all()
    serializer_class = ImportJobSerializer
    filterset_fields = ["status", "created_by"]
    search_fields = ["original_filename"]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user if self.request.user.is_authenticated else None)


class ImportProductViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for ImportProduct - editable preview rows."""

    queryset = ImportProduct.objects.all()
    serializer_class = ImportProductSerializer
    filterset_fields = ["job", "status"]
    search_fields = ["raw", "edited"]

    def get_queryset(self):
        job_id = self.request.query_params.get("job")
        if job_id:
            return ImportProduct.objects.filter(job_id=job_id)
        return ImportProduct.objects.none()


class AIRecommendationViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for AIRecommendation - per-user product recommendations."""

    queryset = AIRecommendation.objects.all()
    serializer_class = AIRecommendationSerializer
    filterset_fields = ["user", "product", "score"]
    search_fields = ["reason"]

    def get_queryset(self):
        user_id = self.request.query_params.get("user_id")
        if user_id:
            return AIRecommendation.objects.filter(user_id=user_id)
        return AIRecommendation.objects.none()


# Custom action endpoints
