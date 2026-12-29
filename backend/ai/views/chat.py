"""AI views — chat (RAG-grounded)."""
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
import logging

from ai.models import ChatHistory
from ai.services import gemini_client, rag
from ai.services.gemini_client import GeminiError

logger = logging.getLogger(__name__)


class ChatView(APIView):
    """Chat endpoint — grounded via rag.answer() with raw-chat fallback."""

    def post(self, request):
        message = request.data.get("message", "")
        session_id = request.data.get("session_id", None) or "default"
        if not message:
            return Response(
                {"error": "message required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        context = []
        try:
            for m in ChatHistory.objects.filter(
                session_id=session_id
            ).order_by("created_at")[:10]:
                context.append(f"{m.role}: {m.content}")
        except Exception:
            pass

        # Grounded path first
        citations = []
        try:
            rag_result = rag.answer(message, history=context)
            answer = rag_result.get("answer", "")
            citations = rag_result.get("citations", [])
        except Exception as e:
            logger.warning(f"RAG answer failed, falling back to raw chat: {e}")
            lines = context + [f"user: {message}"]
            full_prompt = "\n".join(lines)
            try:
                answer = gemini_client.chat(full_prompt)
            except GeminiError as e2:
                return Response(
                    {"error": "AI service temporarily unavailable", "detail": str(e2)},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        try:
            ChatHistory.objects.create(
                session_id=session_id, role="user", content=message
            )
            ChatHistory.objects.create(
                session_id=session_id, role="assistant", content=str(answer)
            )
        except Exception:
            pass

        return Response({
            "answer": str(answer),
            "citations": citations,
            "session_id": session_id,
        })
