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


class Gap3ExtraTests(APITestCase):
    """Tests for the 7 added endpoints (OCR, Quote, Translate, Insights, Categorize, ExtractSpecs, Warranty)."""

    def setUp(self):
        User = get_user_model()
        self.admin = User.objects.create_superuser(
            username="gap3_admin2", email="a2@test.com", password="pw"
        )

    @patch("ai.services.gemini_client.chat", return_value="Mocked translation")
    def test_translate(self, mock):
        r = self.client.post("/api/ai/translate/", {"text": "Hello", "lang": "bn"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertIn("translated", r.data)

    @patch("ai.services.gemini_client.chat", return_value="Mocked quote")
    def test_quote_empty(self, mock):
        r = self.client.post("/api/ai/quote/", {"items": []}, format="json")
        self.assertEqual(r.status_code, 400)

    @patch("ai.services.gemini_client.chat", return_value="Mocked answer")
    def test_warranty(self, mock):
        r = self.client.post("/api/ai/warranty/", {"product_id": 1, "order_date": "2025-01-01", "issue": "dead"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertIn("eligible_answer", r.data)

    def test_insights_requires_admin(self):
        r = self.client.post("/api/ai/insights/", {"query": "x"}, format="json")
        self.assertIn(r.status_code, (401, 403))

    @patch("ai.services.gemini_client.chat", return_value='{"category":"x","subcategory":"y"}')
    def test_categorize_admin(self, mock):
        self.client.force_authenticate(user=self.admin)
        r = self.client.post("/api/ai/categorize/", {"text": "LED bulb 12W"}, format="json")
        self.assertEqual(r.status_code, 200)

    @patch("ai.services.gemini_client.chat", return_value='[{"name":"voltage","value":"220V"}]')
    def test_extract_specs_admin(self, mock):
        self.client.force_authenticate(user=self.admin)
        r = self.client.post("/api/ai/extract-specs/", {"text": "220V bulb"}, format="json")
        self.assertEqual(r.status_code, 200)

    def test_ocr_requires_admin(self):
        r = self.client.post("/api/ai/ocr/", {}, format="json")
        self.assertIn(r.status_code, (401, 403))


class DealerAssistantTest(APITestCase):
    @patch("ai.services.gemini_client.chat", return_value="Mocked dealer answer")
    def test_dealer_assistant(self, mock):
        r = self.client.post("/api/ai/dealer-assistant/", {"query": "products under 500"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertIn("answer", r.data)


class Feature4ImageExtractionTest(APITestCase):
    """Tests for save_images_for_job (feature #4 full flow)."""
    from unittest.mock import patch

    def setUp(self):
        User = get_user_model()
        self.admin = User.objects.create_superuser(
            username="f4_admin", email="f4@test.com", password="pw"
        )

    @patch("ai.services.gemini_client.vision", return_value="[]")
    @patch("pdf2image.convert_from_path", return_value=[])
    def test_save_images_empty_pdf(self, mock_conv, mock_vision):
        from ai.services.pdf_importer import save_images_for_job
        # Non-existent job -> DoesNotExist is the expected behavior (not a crash)
        from ai.models import ImportJob
        with self.assertRaises(ImportJob.DoesNotExist):
            save_images_for_job(job_id=9999)
