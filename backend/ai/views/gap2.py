"""
GAP 2 — Additional AI endpoints.
Mounted in ai/gap2_urls.py, included from ai/urls.py.
Does NOT touch existing ViewSets in views.py.
"""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAdminUser, AllowAny
from rest_framework.parsers import MultiPartParser, FormParser
from django.shortcuts import get_object_or_404
import logging

logger = logging.getLogger(__name__)


class DescribeProductView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request):
        try:
            from ai.services import gemini_client
            from ai import prompts

            payload = {
                "name": request.data.get("name", ""),
                "voltage": request.data.get("voltage", ""),
                "wattage": request.data.get("wattage", ""),
                "warranty": request.data.get("warranty", ""),
            }
            prompt = prompts.DESCRIBE_PRODUCT.format(**payload) if hasattr(prompts, "DESCRIBE_PRODUCT") else f"Describe product: {payload}"
            raw = gemini_client.chat(prompt)

            return Response({
                "short": raw[:200],
                "technical": raw,
                "seo": f"Buy {payload['name']} at Luxmate",
                "meta": f"{payload['name']} {payload['wattage']} {payload['voltage']}".strip(),
                "keywords": [payload["name"], "luxmate", "electrical"],
            })
        except Exception as e:
            logger.error("DescribeProductView error: %s", e)
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class CompareProductsView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            from ai.services import comparator
            ids = request.data.get("product_ids", [])
            if not ids:
                return Response({"error": "product_ids required"}, status=status.HTTP_400_BAD_REQUEST)
            return Response(comparator.compare(ids))
        except Exception as e:
            logger.error("CompareProductsView error: %s", e)
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class RecommendProductView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, product_id):
        try:
            from ai.services import recommender
            return Response(recommender.recommend_for(product_id))
        except Exception as e:
            logger.error("RecommendProductView error: %s", e)
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class ImportUploadView(APIView):
    permission_classes = [IsAdminUser]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        try:
            from ai.services import pdf_importer
            from ai.tasks import task_run_import_job

            file_obj = request.FILES.get("file")
            if not file_obj:
                return Response({"error": "file required"}, status=status.HTTP_400_BAD_REQUEST)

            job = pdf_importer.create_import_job(file_obj, request.user)
            try:
                task_run_import_job.delay(job.id)
            except Exception as e:
                logger.warning("Celery dispatch failed, continuing: %s", e)

            return Response({"job_id": job.id, "status": job.status})
        except Exception as e:
            logger.error("ImportUploadView error: %s", e)
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class ImportJobDetailView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request, job_id):
        from ai.models import ImportJob
        job = get_object_or_404(ImportJob, pk=job_id)
        products = list(job.products.values("id", "raw", "edited", "status", "page_number"))
        return Response({"id": job.id, "status": job.status, "products": products})

    def delete(self, request, job_id):
        from ai.models import ImportJob
        job = get_object_or_404(ImportJob, pk=job_id)
        job.delete()
        return Response({"deleted": True})


class ImportProductEditView(APIView):
    permission_classes = [IsAdminUser]

    def patch(self, request, pk):
        from ai.models import ImportProduct
        obj = get_object_or_404(ImportProduct, pk=pk)
        obj.edited = request.data.get("edited", obj.edited)
        obj.save()
        return Response({"updated": True, "edited": obj.edited})


class ImportApproveView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, job_id):
        from ai.models import ImportJob, ImportProduct
        job = get_object_or_404(ImportJob, pk=job_id)
        product_ids = request.data.get("product_ids", [])
        qs = (ImportProduct.objects.filter(job=job, id__in=product_ids)
              if product_ids
              else ImportProduct.objects.filter(job=job, status="PENDING"))

        created = 0
        errors = []
        for ip in qs:
            try:
                ip.status = "APPROVED"
                ip.save()
                created += 1
            except Exception as e:
                errors.append(str(e))

        job.status = "SAVED"
        job.save()
        return Response({"created": created, "errors": errors})


# ============================================================
# ADDITIONAL AI VIEWS (OCR, Quote, Translate, Insights,
# Categorize, Extract Specs, Warranty)
# ============================================================

class OCRView(APIView):
    """POST /api/ai/ocr/ — image → JSON via Gemini Vision."""
    permission_classes = [IsAdminUser]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        try:
            import tempfile, os
            from ai.services import gemini_client

            file_obj = request.FILES.get("file")
            if not file_obj:
                return Response({"error": "file required"}, status=status.HTTP_400_BAD_REQUEST)

            suffix = os.path.splitext(file_obj.name)[1] or ".jpg"
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                for chunk in file_obj.chunks():
                    tmp.write(chunk)
                tmp_path = tmp.name

            try:
                prompt = "Extract all text and specifications as JSON: {model, voltage, wattage, brand, barcode, price, specs:[{name,value}]}"
                raw = gemini_client.vision(prompt, tmp_path)
            finally:
                try: os.unlink(tmp_path)
                except Exception: pass

            return Response({"raw": raw})
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class QuoteView(APIView):
    """POST /api/ai/quote/ — {items:[{product_id,qty}]} → quote text."""
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            from ai.services import gemini_client
            from catalog.models import Product

            items = request.data.get("items", [])
            if not items:
                return Response({"error": "items required"}, status=status.HTTP_400_BAD_REQUEST)

            lines = []
            total = 0.0
            for it in items:
                pid = it.get("product_id")
                qty = int(it.get("qty", 1))
                p = Product.objects.filter(pk=pid).first()
                if not p:
                    continue
                v = p.variants.first()
                price = float(getattr(v, "price", 0) or 0) if v else 0.0
                subtotal = price * qty
                total += subtotal
                lines.append(f"- {p.name} x {qty} @ {price} = {subtotal}")

            if not lines:
                return Response({"error": "no valid products"}, status=status.HTTP_400_BAD_REQUEST)

            prompt = "Write a professional B2B quotation summary for these line items:\n" + "\n".join(lines) + f"\nTotal: {total}"
            body = gemini_client.chat(prompt)

            return Response({
                "items": lines,
                "total": total,
                "quotation_text": body,
            })
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class TranslateView(APIView):
    """POST /api/ai/translate/ — {text, lang} → translated text."""
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            from ai.services import gemini_client

            text = request.data.get("text", "")
            lang = request.data.get("lang", "bn")
            if not text:
                return Response({"error": "text required"}, status=status.HTTP_400_BAD_REQUEST)

            prompt = f"Translate the following to language code '{lang}'. Return ONLY the translation.\n\n{text}"
            translated = gemini_client.chat(prompt)
            return Response({"translated": translated, "lang": lang})
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class InsightsView(APIView):
    """POST /api/ai/insights/ — {query} → aggregate stats + Gemini interpretation."""
    permission_classes = [IsAdminUser]

    def post(self, request):
        try:
            from ai.services import gemini_client
            from catalog.models import Product, Category
            from django.db.models import Count

            query = request.data.get("query", "Give me a store summary")
            total_products = Product.objects.count()
            total_cats = Category.objects.count()
            approved = Product.objects.filter(status="APPROVED").count()
            pending = Product.objects.filter(status="PENDING").count()

            stats = {
                "total_products": total_products,
                "total_categories": total_cats,
                "approved": approved,
                "pending_moderation": pending,
            }
            prompt = f"Store stats: {stats}\nQuestion: {query}\nGive a short analytical answer."
            answer = gemini_client.chat(prompt)
            return Response({"stats": stats, "insight": answer})
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class CategorizeView(APIView):
    """POST /api/ai/categorize/ — {text} → {category, subcategory}."""
    permission_classes = [IsAdminUser]

    def post(self, request):
        try:
            from ai.services import gemini_client

            text = request.data.get("text", "")
            if not text:
                return Response({"error": "text required"}, status=status.HTTP_400_BAD_REQUEST)

            prompt = f"Given this product text, return JSON: {{\"category\": \"...\", \"subcategory\": \"...\"}}\n\n{text}"
            raw = gemini_client.chat(prompt)
            return Response({"raw": raw})
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class ExtractSpecsView(APIView):
    """POST /api/ai/extract-specs/ — {text} → list of {name,value}."""
    permission_classes = [IsAdminUser]

    def post(self, request):
        try:
            from ai.services import gemini_client

            text = request.data.get("text", "")
            if not text:
                return Response({"error": "text required"}, status=status.HTTP_400_BAD_REQUEST)

            prompt = f"Extract specifications as JSON array [{{\"name\":\"...\",\"value\":\"...\"}}]\n\n{text}"
            raw = gemini_client.chat(prompt)
            return Response({"raw": raw})
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class WarrantyView(APIView):
    """POST /api/ai/warranty/ — eligibility check."""
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            from ai.services import gemini_client
            from catalog.models import Product

            product_id = request.data.get("product_id")
            order_date = request.data.get("order_date", "")
            issue = request.data.get("issue", "")

            product = Product.objects.filter(pk=product_id).first() if product_id else None
            warranty = getattr(product, "warranty", "unknown") if product else "unknown"

            prompt = f"Product warranty: {warranty}. Order date: {order_date}. Issue: {issue}. Is the customer eligible for a warranty claim? Answer briefly."
            answer = gemini_client.chat(prompt)
            return Response({"eligible_answer": answer})
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class DealerAssistantView(APIView):
    """POST /api/ai/dealer-assistant/ — dealer-aware Q&A over products."""
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            from ai.services import gemini_client
            from catalog.models import Product

            query = request.data.get("query", "")
            if not query:
                return Response({"error": "query required"}, status=status.HTTP_400_BAD_REQUEST)

            prods = Product.objects.filter(status="APPROVED")[:50]
            lines = []
            for p in prods:
                v = p.variants.first()
                price = getattr(v, "price", None) or getattr(v, "dealer_price", None) or 0
                warranty = getattr(p, "warranty", "") or ""
                lines.append(f"- {p.name} | price={price} | warranty={warranty}")

            prompt = (
                "You are Luxmate's dealer assistant. Answer ONLY from the catalogue below. "
                "If nothing matches, say 'no matching products'.\n\n"
                "CATALOGUE:\n" + "\n".join(lines) + "\n\n"
                f"DEALER QUERY: {query}"
            )
            return Response({"answer": gemini_client.chat(prompt)})
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
