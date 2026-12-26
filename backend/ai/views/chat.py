"""AI views — chat"""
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


class ChatView(APIView):
    """Custom chat endpoint with Gemini integration."""

    def post(self, request):
        """Chat endpoint — uses gemini_client.chat so tests can mock it."""
        from ai.services import gemini_client
        from ai.services.gemini_client import GeminiError
        from ai.models import ChatHistory

        message = request.data.get("message", "")
        session_id = request.data.get("session_id", None) or "default"
        if not message:
            return Response({"error": "message required"}, status=status.HTTP_400_BAD_REQUEST)

        context = []
        try:
            for m in ChatHistory.objects.filter(session_id=session_id).order_by("created_at")[:10]:
                context.append(f"{m.role}: {m.content}")
        except Exception:
            pass

        lines = context + [f"user: {message}"]
        full_prompt = "\n".join(lines)

        try:
            answer = gemini_client.chat(full_prompt)
        except GeminiError as e:
            return Response(
                {"error": "AI service temporarily unavailable", "detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except Exception as e:
            return Response(
                {"error": "AI service error", "detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            ChatHistory.objects.create(session_id=session_id, role="user", content=message)
            ChatHistory.objects.create(session_id=session_id, role="assistant", content=str(answer))
        except Exception:
            pass

        return Response({
            "answer": str(answer),
            "citations": [],
            "session_id": session_id,
        })
