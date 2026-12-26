"""
Luxmate AI Layer — data models.

Models:
    AIKnowledge      — company knowledge base (FAQ, policies, manuals)
    Document         — uploaded PDFs / docs for RAG
    DocumentChunk    — chunked text + embedding vector (pgvector or JSON fallback)
    ChatHistory      — conversation log for RAG chat
    ImportJob        — PDF catalogue import job
    ImportProduct    — one row in an import preview (editable before save)
    AIRecommendation — per-user product recommendations
"""

from django.conf import settings
from django.db import models


# ---------------------------------------------------------------------------
# Embedding field: pgvector if available, JSON fallback for SQLite dev
# ---------------------------------------------------------------------------
try:
    from pgvector.django import VectorField

    def _embedding_field():
        return VectorField(dimensions=768, null=True, blank=True)
    EMBEDDING_BACKEND = "pgvector"
except Exception:  # pgvector not installed or not on PostgreSQL
    def _embedding_field():
        return models.JSONField(null=True, blank=True)
    EMBEDDING_BACKEND = "json"


class AIKnowledge(models.Model):
    SOURCE_TYPES = [
        ("FAQ", "FAQ"),
        ("POLICY", "Policy"),
        ("MANUAL", "Manual"),
        ("DOCUMENT", "Document"),
        ("OTHER", "Other"),
    ]

    title = models.CharField(max_length=255)
    source_type = models.CharField(max_length=20, choices=SOURCE_TYPES, default="FAQ")
    body = models.TextField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        indexes = [
            models.Index(fields=["source_type", "is_active"]),
        ]

    def __str__(self):
        return f"[{self.source_type}] {self.title}"


class Document(models.Model):
    STATUS = [
        ("PENDING", "Pending"),
        ("PROCESSING", "Processing"),
        ("READY", "Ready"),
        ("FAILED", "Failed"),
    ]

    title = models.CharField(max_length=255)
    file = models.FileField(upload_to="ai/documents/", blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS, default="PENDING")
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ai_documents",
    )
    error_message = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} ({self.status})"


class DocumentChunk(models.Model):
    document = models.ForeignKey(
        Document, on_delete=models.CASCADE, related_name="chunks"
    )
    chunk_index = models.PositiveIntegerField()
    content = models.TextField()
    embedding = _embedding_field()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["document_id", "chunk_index"]
        unique_together = ("document", "chunk_index")
        indexes = [
            models.Index(fields=["document"]),
        ]

    def __str__(self):
        return f"Chunk {self.chunk_index} of {self.document_id}"


class ChatHistory(models.Model):
    ROLES = [
        ("user", "User"),
        ("assistant", "Assistant"),
        ("system", "System"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ai_chat_history",
    )
    session_id = models.CharField(max_length=64, db_index=True)
    role = models.CharField(max_length=16, choices=ROLES)
    content = models.TextField()
    citations = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
        indexes = [
            models.Index(fields=["session_id", "created_at"]),
            models.Index(fields=["user", "created_at"]),
        ]

    def __str__(self):
        return f"{self.role} @ {self.session_id[:8]}"


class ImportJob(models.Model):
    STATUS = [
        ("PENDING", "Pending"),
        ("RUNNING", "Running"),
        ("PREVIEW", "Preview"),
        ("SAVED", "Saved"),
        ("FAILED", "Failed"),
    ]

    file = models.FileField(upload_to="ai/imports/")
    original_filename = models.CharField(max_length=255, blank=True, default="")
    status = models.CharField(max_length=20, choices=STATUS, default="PENDING")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ai_import_jobs",
    )
    error_message = models.TextField(blank=True, default="")
    page_count = models.PositiveIntegerField(default=0)
    product_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"ImportJob #{self.pk} ({self.status})"


class ImportProduct(models.Model):
    STATUS = [
        ("PENDING", "Pending"),
        ("APPROVED", "Approved"),
        ("REJECTED", "Rejected"),
    ]

    job = models.ForeignKey(
        ImportJob, on_delete=models.CASCADE, related_name="products"
    )
    raw = models.JSONField(default=dict)       # what Gemini returned
    edited = models.JSONField(default=dict)    # admin edits in preview
    status = models.CharField(max_length=20, choices=STATUS, default="PENDING")
    page_number = models.PositiveIntegerField(default=0)
    image_url = models.URLField(blank=True, default="")
    product = models.ForeignKey(
        "catalog.Product",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ai_imports",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["job_id", "page_number", "id"]
        indexes = [
            models.Index(fields=["job", "status"]),
        ]

    def __str__(self):
        sku = (self.edited or self.raw or {}).get("sku", "")
        return f"ImportProduct #{self.pk} ({sku or 'no-sku'})"


class AIRecommendation(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="ai_recommendations",
    )
    product = models.ForeignKey(
        "catalog.Product",
        on_delete=models.CASCADE,
        related_name="ai_recommendations",
    )
    score = models.FloatField(default=0.0)
    reason = models.CharField(max_length=255, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-score", "-created_at"]
        unique_together = ("user", "product")
        indexes = [
            models.Index(fields=["user", "-score"]),
        ]

    def __str__(self):
        return f"{self.user_id} -> {self.product_id} ({self.score:.2f})"
