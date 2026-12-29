import json
import logging
from typing import List, Dict, Any, Optional

from ai.models import AIKnowledge, Document, DocumentChunk, EMBEDDING_BACKEND
from ai.services.gemini_client import embed, GeminiError

logger = logging.getLogger(__name__)


def chunk_text(text: str, size: int = 800, overlap: int = 100) -> List[str]:
    """Chunk long text into overlapping segments.

    Args:
        text: The text to chunk.
        size: Maximum chunk size in tokens/characters.
        overlap: Number of characters to overlap between chunks.

    Returns:
        List of text chunks.
    """
    if not text:
        return []

    # Simple character-based chunking
    chunks = []
    start = 0
    text_len = len(text)

    while start < text_len:
        end = min(start + size, text_len)
        chunk = text[start:end]
        chunks.append(chunk)

        if end == text_len:
            break

        # Move start forward with overlap
        start = end - overlap
        if start <= 0:
            start = end  # No overlap at the beginning

    # If text is smaller than chunk size, return as-is
    if len(chunks) == 1 and len(chunks[0]) <= size:
        return [text] if text else []

    return chunks


def _get_embedding_vector(text: str) -> List[float]:
    """Get an embedding vector for a single text.

    Uses the current EMBEDDING_BACKEND (pgvector or JSON fallback).
    """
    from ai.services.gemini_client import embed

    try:
        vec = embed(text)
        if isinstance(vec, list) and len(vec) > 0:
            return vec
        return [0.0] * 768  # default dimension
    except GeminiError:
        logger.warning("Embedding failed, returning zero vector")
        return [0.0] * 768


def _store_chunk(document_id: int, chunk_index: int, content: str, embedding: List[float]) -> None:
    """Store a document chunk in the database, respecting the embedding backend."""
    from ai.models import DocumentChunk

    if EMBEDDING_BACKEND == "pgvector":
        from pgvector.django import VectorField
        chunk, created = DocumentChunk.objects.get_or_create(
            document_id=document_id,
            chunk_index=chunk_index,
            defaults={
                "content": content,
                "embedding": embedding,
            },
        )
        if not created:
            chunk.content = content
            chunk.embedding = VectorField(dimensions=768)
            chunk.save()
    else:
        # JSON fallback
        chunk, created = DocumentChunk.objects.get_or_create(
            document_id=document_id,
            chunk_index=chunk_index,
            defaults={
                "content": content,
                "embedding": embedding,
            },
        )
        if not created:
            chunk.content = content
            chunk.embedding = embedding
            chunk.save()


def embed_and_store(document) -> int:
    """Extract, chunk, embed, and store a Document's content.

    Args:
        document: A Document model instance.

    Returns:
        Number of chunks created.
    """
    import pdf2image
    from io import BytesIO

    try:
        # Extract text from document file
        file_path = document.file.path
        with open(file_path, "rb") as f:
            pdf_bytes = f.read()

        # Convert PDF to images and extract text
        images = pdf2image.convert_from_bytes(pdf_bytes)
        total_chunks = 0

        for i, image in enumerate(images):
            # Use Gemini Vision to extract text from each page
            from ai.services.gemini_client import vision

            try:
                # Convert PIL image to bytes
                from io import BytesIO
                img_buffer = BytesIO()
                image.save(img_buffer, format="PNG")
                img_bytes = img_buffer.getvalue()

                # Extract text using vision
                prompt = "Extract all text from this page. Return only the text, no analysis."
                text = vision(prompt, img_bytes, model="gemini-1.5-flash")

                if text.strip():
                    chunks = chunk_text(text, size=800, overlap=100)
                    for chunk_idx, chunk in enumerate(chunks):
                        embedding = _get_embedding_vector(chunk)
                        _store_chunk(document.id, chunk_idx + (i * 100), chunk, embedding)
                        total_chunks += 1
            except Exception as e:
                logger.warning(f"Failed to process page {i}: {e}")
                continue

        # Update document status
        document.status = "READY" if total_chunks > 0 else "FAILED"
        document.save(update_fields=["status", "updated_at"])

        return total_chunks

    except Exception as e:
        logger.error(f"embed_and_store failed for document {document.id}: {e}")
        document.status = "FAILED"
        document.error_message = str(e)
        document.save(update_fields=["status", "error_message", "updated_at"])
        return 0


def embed_knowledge(knowledge) -> int:
    """Embed and store AIKnowledge body text under a backing Document."""
    from ai.models import Document

    try:
        body = knowledge.body or ""
        if not body.strip():
            return 0

        # Create a Document row for this knowledge item if missing
        document = Document.objects.filter(title=f"Knowledge: {knowledge.title}").first()
        if document is None:
            # Try nullable file first
            try:
                document = Document.objects.create(
                    title=f"Knowledge: {knowledge.title}",
                    file=None,
                )
            except Exception:
                # file is required — create a tiny in-memory text file
                from django.core.files.base import ContentFile
                document = Document.objects.create(
                    title=f"Knowledge: {knowledge.title}",
                    file=ContentFile(b"", name=f"knowledge-{knowledge.pk}.txt"),
                )

        chunks = chunk_text(body, size=800, overlap=100)
        total_chunks = 0
        for chunk_idx, chunk in enumerate(chunks):
            embedding = _get_embedding_vector(chunk)
            _store_chunk(
                document_id=document.pk,
                chunk_index=chunk_idx,
                content=chunk,
                embedding=embedding,
            )
            total_chunks += 1

        knowledge.save(update_fields=["updated_at"])
        return total_chunks
    except Exception as e:
        logger.error(f"embed_knowledge failed for knowledge {knowledge.id}: {e}")
        return 0



def retrieve(query: str, top_k: int = 5) -> List[Dict[str, Any]]:
    """Retrieve: word-overlap keyword match on AIKnowledge first, then vector."""
    from django.db.models import Q
    from ai.models import DocumentChunk, Document, AIKnowledge

    STOP = {
        "what", "is", "are", "do", "does", "you", "have", "the", "a", "an",
        "of", "for", "to", "and", "or", "i", "we", "can", "tell", "me",
        "about", "how", "many", "there", "any", "which", "your", "our",
    }

    def _norm(w):
        w = w.lower().strip("?.,!;:")
        if not w or w in STOP:
            return ""
        return w.rstrip("s") if len(w) > 3 else w

    # PATH 1: word-overlap on AIKnowledge (plural/singular safe)
    try:
        q_words = set(_norm(w) for w in query.split())
        q_words.discard("")
        if q_words:
            matches = []
            for k in AIKnowledge.objects.all()[:200]:
                text = f"{k.title} {k.body or ''}"
                t_words = set(_norm(w) for w in text.split())
                t_words.discard("")
                overlap = q_words & t_words
                if overlap:
                    matches.append({
                        "source": k.title,
                        "content": text[:800],
                        "score": round(len(overlap) / len(q_words), 3),
                        "ref_id": k.pk,
                        "_n": len(overlap),
                    })
            if matches:
                matches.sort(key=lambda x: (x["_n"], x["score"]), reverse=True)
                for m in matches:
                    m.pop("_n", None)
                return matches[:top_k]
    except Exception as e:
        logger.warning(f"AIKnowledge keyword lookup failed: {e}")

    # PATH 2: vector search
    try:
        query_vec = _get_embedding_vector(query)

        if EMBEDDING_BACKEND == "pgvector":
            from pgvector.django import CosineDistance
            results = (
                DocumentChunk.objects.annotate(
                    distance=CosineDistance("embedding", query_vec),
                )
                .filter(distance__lt=0.8)
                .order_by("distance")[:top_k]
                .values("content", "document_id", "document__title")
            )
            enriched = []
            for r in results:
                enriched.append({
                    "source": r.get("document__title", "unknown"),
                    "content": r.get("content", ""),
                    "score": 1.0 - float(r.get("distance", 1.0)),
                    "ref_id": r.get("document_id"),
                })
            return enriched

        chunks = DocumentChunk.objects.all()[:200]
        scored = []
        for chunk in chunks:
            ks = 0.5 if _norm(query) in _norm(chunk.content) else 0.0
            vec = _get_embedding_vector(chunk.content)
            vs = 0.0
            if vec and query_vec:
                try:
                    dot = sum(a * b for a, b in zip(vec, query_vec))
                    na = sum(a ** 2 for a in vec) ** 0.5
                    nb = sum(b ** 2 for b in query_vec) ** 0.5
                    vs = dot / (na * nb) if (na and nb) else 0.0
                except Exception:
                    vs = 0.0
            total = min(ks + vs, 1.0)
            if total > 0:
                scored.append({
                    "source": chunk.document.title if chunk.document else "unknown",
                    "content": chunk.content,
                    "score": total,
                    "ref_id": chunk.document_id,
                })
        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:top_k]
    except Exception as e:
        logger.error(f"Retrieve failed for query '{query}': {e}")
        return []



def answer(query: str, history: Optional[List[str]] = None) -> Dict[str, Any]:
    """Answer a query using RAG with Gemini.

    Args:
        query: The user question.
        history: Optional conversation history.

    Returns:
        Dict with {answer, citations} where citations is a list of {source, page, content}.
    """
    from ai.services.gemini_client import chat

    # Retrieve relevant chunks
    chunks = retrieve(query, top_k=5)

    if not chunks:
        return {
            "answer": "I couldn't find any relevant information in the knowledge base.",
            "citations": [],
        }

    # Build context from retrieved chunks
    context_parts = []
    citations = []
    for i, chunk in enumerate(chunks):
        ctx = f"[Source {i+1}: {chunk.get('source', 'unknown')}] {chunk.get('content', '')}"
        context_parts.append(ctx)
        citations.append({
            "source": chunk.get("source", "unknown"),
            "content": chunk.get("content", ""),
            "score": chunk.get("score", 0.0),
        })

    full_context = "\n".join(context_parts)

    # Use Gemini to synthesize answer
    system_prompt = """You are a helpful assistant for an e-commerce store.
    Use the provided context to answer the user's question.
    If the context doesn't contain the answer, say so clearly.
    Provide citations after each relevant point, referencing the source title.
    Keep answers concise and practical.
    """

    user_prompt = f"""Context:
{full_context}

Question: {query}

Instructions:
- Answer based on the context above
- Cite your sources using [Source N] format
- If the answer isn't in the context, state that clearly
- Be helpful and concise
"""

    try:
        answer_text = chat(user_prompt, system=system_prompt)
    except GeminiError:
        return {
            "answer": "AI service temporarily unavailable. Please try again later.",
            "citations": citations[:3],
        }

    return {
        "answer": answer_text,
        "citations": citations,
    }