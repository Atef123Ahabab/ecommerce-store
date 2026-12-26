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
