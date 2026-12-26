from django.contrib import admin
from .models import (
    AIKnowledge,
    Document,
    DocumentChunk,
    ChatHistory,
    ImportJob,
    ImportProduct,
    AIRecommendation,
)


@admin.register(AIKnowledge)
class AIKnowledgeAdmin(admin.ModelAdmin):
    list_display = ("title", "source_type", "is_active", "updated_at")
    list_filter = ("source_type", "is_active")
    search_fields = ("title", "body")


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ("title", "status", "uploaded_by", "created_at")
    list_filter = ("status",)
    search_fields = ("title",)


@admin.register(DocumentChunk)
class DocumentChunkAdmin(admin.ModelAdmin):
    list_display = ("document", "chunk_index", "created_at")
    list_filter = ("document",)
    search_fields = ("content",)


@admin.register(ChatHistory)
class ChatHistoryAdmin(admin.ModelAdmin):
    list_display = ("session_id", "role", "user", "created_at")
    list_filter = ("role",)
    search_fields = ("session_id", "content")


@admin.register(ImportJob)
class ImportJobAdmin(admin.ModelAdmin):
    list_display = ("id", "original_filename", "status", "page_count", "product_count", "created_at")
    list_filter = ("status",)
    search_fields = ("original_filename",)


@admin.register(ImportProduct)
class ImportProductAdmin(admin.ModelAdmin):
    list_display = ("id", "job", "status", "page_number", "product")
    list_filter = ("status", "job")
    search_fields = ("raw", "edited")


@admin.register(AIRecommendation)
class AIRecommendationAdmin(admin.ModelAdmin):
    list_display = ("user", "product", "score", "reason", "created_at")
    list_filter = ("score",)
    search_fields = ("reason",)
