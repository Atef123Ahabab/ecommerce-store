from rest_framework import viewsets, status
from rest_framework.views import APIView
from rest_framework.decorators import action
from rest_framework.response import Response
from django.conf import settings
from django.db import connection
from .models import (
    AIKnowledge,
    Document,
    DocumentChunk,
    ChatHistory,
    ImportJob,
    ImportProduct,
    AIRecommendation,
)
from .serializers import (
    AIKnowledgeSerializer,
    DocumentSerializer,
    ChatHistorySerializer,
    ImportJobSerializer,
    ImportProductSerializer,
    AIRecommendationSerializer,
)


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

        from .models import AIKnowledge
        from django.db.models import Q

        queryset = AIKnowledge.objects.filter(is_active=True)
        if source_type:
            queryset = queryset.filter(source_type=source_type)

        results = queryset.filter(
            Q(title__icontains=query) | Q(body__icontains=query)
        )[:10]

        from .serializers import AIKnowledgeSerializer
        serializer = AIKnowledgeSerializer(results, many=True)

        return Response({"results": serializer.data})


class EmbeddingTestView(APIView):
    """Test endpoint for embedding backend configuration."""

    def get(self, request):
        """Return current embedding backend info."""
        from .models import EMBEDDING_BACKEND

        return Response(
            {
                "embedding_backend": EMBEDDING_BACKEND,
                "db_vendor": connection.vendor,
            }
        )