"""AI views — search"""
from rest_framework import viewsets, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.decorators import action
from django.shortcuts import get_object_or_404
from django.db import connection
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


class KnowledgeSearchView(APIView):
    """Search the AI knowledge base."""

    def post(self, request):
        """Search AIKnowledge by query text."""
        query = request.data.get("query", "")
        source_type = request.data.get("source_type", None)

        if not query:
            return Response(
                {"error": "Query is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        from ai.models import AIKnowledge
        from django.db.models import Q

        queryset = AIKnowledge.objects.filter(is_active=True)
        if source_type:
            queryset = queryset.filter(source_type=source_type)

        results = queryset.filter(
            Q(title__icontains=query) | Q(body__icontains=query)
        )[:10]

        from ai.serializers import AIKnowledgeSerializer
        serializer = AIKnowledgeSerializer(results, many=True)

        return Response({"results": serializer.data})


class EmbeddingTestView(APIView):
    """Test endpoint for embedding backend configuration."""

    def get(self, request):
        """Return current embedding backend info."""
        from ai.models import EMBEDDING_BACKEND

        return Response(
            {
                "embedding_backend": EMBEDDING_BACKEND,
                "db_vendor": connection.vendor,
            }
        )
