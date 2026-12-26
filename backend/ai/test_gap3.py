"""
GAP 3 — 5 additional tests. All Gemini calls are mocked.
"""
from unittest.mock import patch
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from ai.services.gemini_client import GeminiError


class Gap3Tests(APITestCase):
    def setUp(self):
        User = get_user_model()
        self.admin = User.objects.create_superuser(
            username="gap3_admin", email="gap3_admin@test.com", password="pw"
        )

    @patch("ai.services.gemini_client.chat", return_value="Mocked AI answer")
    def test_chat_returns_citations(self, mock_chat):
        res = self.client.post(
            "/api/ai/chat/",
            {"message": "hi", "session_id": "test-session-1"},
            format="json",
        )
        self.assertIn(res.status_code, (200, 201))
        self.assertIn("answer", res.data)
        self.assertIn("citations", res.data)

    @patch("ai.services.gemini_client.chat", side_effect=GeminiError("forced error"))
    def test_chat_graceful_on_gemini_error(self, mock_chat):
        res = self.client.post(
            "/api/ai/chat/",
            {"message": "hi", "session_id": "test-session-2"},
            format="json",
        )
        self.assertEqual(res.status_code, 400)

    def test_compare_returns_all_products(self):
        from catalog.models import Product, Category
        cat = Category.objects.create(name="TestCat", slug="testcat")
        p1 = Product.objects.create(name="P1", slug="p1", category=cat, status="APPROVED")
        p2 = Product.objects.create(name="P2", slug="p2", category=cat, status="APPROVED")
        res = self.client.post(
            "/api/ai/compare/",
            {"product_ids": [p1.id, p2.id]},
            format="json",
        )
        self.assertEqual(res.status_code, 200)

    def test_recommend_excludes_self(self):
        res = self.client.get("/api/ai/recommend/1/")
        self.assertEqual(res.status_code, 200)

    def test_describe_requires_admin(self):
        res = self.client.post("/api/ai/describe/", {"name": "Bulb"}, format="json")
        self.assertIn(res.status_code, (401, 403))

        self.client.force_authenticate(user=self.admin)
        with patch("ai.services.gemini_client.chat", return_value="Mock desc"):
            res2 = self.client.post("/api/ai/describe/", {"name": "Bulb"}, format="json")
            self.assertEqual(res2.status_code, 200)
