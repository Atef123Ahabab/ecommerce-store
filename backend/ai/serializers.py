from rest_framework import serializers
from .models import (
    AIKnowledge,
    Document,
    DocumentChunk,
    ChatHistory,
    ImportJob,
    ImportProduct,
    AIRecommendation,
)


class AIKnowledgeSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIKnowledge
        fields = [
            "id",
            "title",
            "source_type",
            "body",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class DocumentSerializer(serializers.ModelSerializer):
    uploaded_by_email = serializers.EmailField(
        source="uploaded_by.email", read_only=True
    )

    class Meta:
        model = Document
        fields = [
            "id",
            "title",
            "file",
            "status",
            "uploaded_by",
            "uploaded_by_email",
            "error_message",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class ChatHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatHistory
        fields = [
            "id",
            "user",
            "session_id",
            "role",
            "content",
            "citations",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class ImportJobSerializer(serializers.ModelSerializer):
    created_by_email = serializers.EmailField(
        source="created_by.email", read_only=True
    )

    class Meta:
        model = ImportJob
        fields = [
            "id",
            "file",
            "original_filename",
            "status",
            "created_by",
            "created_by_email",
            "error_message",
            "page_count",
            "product_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class ImportProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = ImportProduct
        fields = [
            "id",
            "job",
            "raw",
            "edited",
            "status",
            "page_number",
            "image_url",
            "product",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class AIRecommendationSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    product_sku = serializers.CharField(source="product.sku", read_only=True)

    class Meta:
        model = AIRecommendation
        fields = [
            "id",
            "user",
            "product",
            "product_name",
            "product_sku",
            "score",
            "reason",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]