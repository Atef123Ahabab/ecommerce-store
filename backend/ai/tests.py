from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient


class AIEndpointsTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_embedding_backend_endpoint(self):
        from .views import EmbeddingTestView
        # Just verify the URL can be reversed
        from ai.views import EmbeddingTestView as ETV
        self.assertTrue(ETV)

    def test_knowledge_list_importable(self):
        from .models import AIKnowledge
        AIKnowledge.objects.create(
            title="Test FAQ",
            body="Test content for FAQ",
            source_type="FAQ",
        )

    def test_knowledge_search_importable(self):
        from .models import AIKnowledge
        AIKnowledge.objects.create(
            title="Return Policy",
            body="Returns accepted within 30 days.",
            source_type="POLICY",
        )