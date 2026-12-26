import logging
from typing import Dict, Any, List, Optional

from django.core.files.base import File
from django.db import transaction

from ai.models import ImportJob, ImportProduct
from ai.services.gemini_client import vision, chat, GeminiError
from ai.services.rag import embed_and_store
from catalog.models import Product

logger = logging.getLogger(__name__)


def extract_pdf(file_path: str) -> Dict[str, Any]:
    """Extract pages and product data from a PDF catalogue using Gemini Vision.

    Args:
        file_path: Path to the PDF file on disk.

    Returns:
        Dict with {
            "page_count": int,
            "products": [
                {
                    "name": str,
                    "sku": str | None,
                    "description": str | None,
                    "image_url": str | None,  # Cloudinary URL or base64
                    "confidence": float  # Gemini confidence score
                }
            ]
        }
    """
    import pdf2image

    try:
        # Convert PDF to images
        with open(file_path, "rb") as f:
            pdf_bytes = f.read()

        images = pdf2image.convert_from_bytes(pdf_bytes)
        page_count = len(images)
        products = []

        for i, image in enumerate(images):
            # Convert PIL image to bytes
            from io import BytesIO
            img_buffer = BytesIO()
            image.save(img_buffer, format="JPEG", quality=85)
            img_bytes = img_buffer.getvalue()

            # Use Gemini Vision to extract product info
            prompt = """Extract product information from this catalogue page.
            Look for products with SKU, name, and description.
            Return a JSON array with fields: name, sku (or null), description (or null).
            If no products found, return [].
            Be precise - only include actual products, not headers, prices, or decorations.
            """

            try:
                result_text = vision(prompt, img_bytes, model="gemini-1.5-flash")

                # Try to parse as JSON
                import json
                try:
                    extracted = json.loads(result_text)
                    if isinstance(extracted, list):
                        for prod in extracted:
                            products.append({
                                "name": prod.get("name", "").strip() or None,
                                "sku": prod.get("sku", None),
                                "description": prod.get("description", None),
                                "page": i + 1,
                                "confidence": prod.get("confidence", 0.8),
                            })
                except (json.JSONDecodeError, ValueError):
                    # Fallback: try to extract basic info with regex
                    logger.warning(f"Failed to parse Gemini vision output as JSON: {result_text[:100]}")
                    # Simple fallback - just mark the page
                    products.append({
                        "name": f"Page {i+1} product",
                        "sku": None,
                        "description": None,
                        "page": i + 1,
                        "confidence": 0.5,
                    })

            except GeminiError as e:
                logger.warning(f"Gemini vision failed on page {i+1}: {e}")
                # Continue without adding products from this page
                continue

        return {
            "page_count": page_count,
            "products": products,
        }

    except Exception as e:
        logger.error(f"PDF extraction failed for {file_path}: {e}")
        return {
            "page_count": 0,
            "products": [],
        }


def create_import_job(file_obj, user) -> ImportJob:
    """Create an ImportJob for a uploaded PDF catalogue file.

    Args:
        file_obj: Django File object (UploadedFile).
        user: The user creating the import job.

    Returns:
        The created ImportJob instance.
    """
    try:
        job = ImportJob.objects.create(
            file=file_obj,
            original_filename=file_obj.name,
            status="PENDING",
            created_by=user if user else None,
        )
        return job
    except Exception as e:
        logger.error(f"Failed to create import job: {e}")
        raise


def run_import_job(job_id: int) -> int:
    """Run the full import job: extract PDF, create ImportProduct rows.

    Args:
        job_id: The ImportJob primary key.

    Returns:
        Number of ImportProduct rows created.
    """
    from ai.tasks import task_embed_import_products

    try:
        job = ImportJob.objects.get(pk=job_id)
        job.status = "RUNNING"
        job.save(update_fields=["status", "updated_at"])

        # Extract PDF data
        extraction = extract_pdf(job.file.path)

        # Create ImportProduct rows (status="PENDING" only, no catalog.Product creation)
        product_count = 0
        with transaction.atomic():
            for prod_data in extraction.get("products", []):
                # Skip if no name
                if not prod_data.get("name"):
                    continue

                import_product, created = ImportProduct.objects.get_or_create(
                    job=job,
                    raw={},  # Will be populated with Gemini output
                    edited={
                        "name": prod_data["name"],
                        "sku": prod_data.get("sku"),
                        "description": prod_data.get("description"),
                        "page": prod_data.get("page", 1),
                    },
                    defaults={
                        "status": "PENDING",
                        "page_number": prod_data.get("page", 1),
                        "image_url": None,
                    },
                )

                if created:
                    product_count += 1

        # Update job status
        job.product_count = product_count
        job.status = "SAVED" if product_count > 0 else "FAILED"
        job.save(update_fields=["product_count", "status", "updated_at"])

        # Trigger async embedding for the newly created products
        task_embed_import_products.delay(job_id)

        return product_count

    except ImportJob.DoesNotExist:
        logger.error(f"Import job {job_id} not found")
        return 0
    except Exception as e:
        logger.error(f"Import job {job_id} failed: {e}")
        try:
            job = ImportJob.objects.get(pk=job_id)
            job.status = "FAILED"
            job.error_message = str(e)
            job.save(update_fields=["status", "error_message", "updated_at"])
        except Exception:
            pass
        return 0

def extract_page_images(pdf_path, job_id):
    """Render each PDF page as image, ask Gemini Vision to identify image URLs.
    Currently a scaffold — full implementation requires downloading and saving."""
    try:
        from pdf2image import convert_from_path
        from ai.services import gemini_client
        import tempfile, os

        images = convert_from_path(pdf_path, dpi=150, first_page=1, last_page=10)
        results = []
        for idx, img in enumerate(images, start=1):
            with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp:
                img.save(tmp, format="PNG")
                tmp_path = tmp.name
            try:
                prompt = "Identify any product images on this page and describe what SKU they belong to. Return JSON."
                raw = gemini_client.vision(prompt, tmp_path)
                results.append({"page": idx, "raw": raw})
            finally:
                try: os.unlink(tmp_path)
                except Exception: pass
        return results
    except Exception as e:
        return [{"error": str(e)}]
