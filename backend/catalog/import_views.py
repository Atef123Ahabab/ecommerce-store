import csv
import io
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status
from django.db import transaction
from .models import Category, Brand, Product, ProductVariant
from .views import IsAdminRole


class BulkProductImportView(APIView):
    permission_classes = [IsAdminRole]

    def post(self, request):
        file = request.FILES.get("file")
        if not file:
            return Response({"detail": "No file uploaded"}, status=400)

        name = (file.name or "").lower()
        rows = []
        try:
            if name.endswith(".csv"):
                text = file.read().decode("utf-8-sig")
                rows = list(csv.DictReader(io.StringIO(text)))
            elif name.endswith(".xlsx"):
                from openpyxl import load_workbook
                wb = load_workbook(file, read_only=True)
                ws = wb.active
                headers = [c.value for c in next(ws.iter_rows(min_row=1, max_row=1))]
                for row in ws.iter_rows(min_row=2, values_only=True):
                    rows.append(dict(zip(headers, row)))
            else:
                return Response({"detail": "Only .csv or .xlsx supported"}, status=400)
        except Exception as e:
            return Response({"detail": f"Parse error: {e}"}, status=400)

        created = 0
        errors = []
        with transaction.atomic():
            for idx, row in enumerate(rows, start=2):
                try:
                    cat_name = str(row.get("category") or "").strip()
                    sub_name = str(row.get("subcategory") or "").strip() or None
                    brand_name = str(row.get("brand") or "").strip() or None
                    sku = str(row.get("sku") or "").strip()
                    name_ = str(row.get("name") or "").strip()
                    if not cat_name or not name_:
                        errors.append(f"Row {idx}: missing category/name")
                        continue
                    cat, _ = Category.objects.get_or_create(name=cat_name)
                    sub = None
                    if sub_name:
                        sub, _ = Category.objects.get_or_create(name=sub_name, parent=cat)
                    brand = None
                    if brand_name:
                        brand, _ = Brand.objects.get_or_create(name=brand_name)
                    product, _ = Product.objects.update_or_create(
                        sku=sku or f"LM-{idx}",
                        defaults={
                            "category": cat,
                            "subcategory": sub,
                            "brand": brand,
                            "name": name_,
                            "description": str(row.get("description") or ""),
                            "warranty": str(row.get("warranty") or ""),
                            "features": [f.strip() for f in str(row.get("features") or "").split("|") if f.strip()],
                            "status": "PENDING",
                        },
                    )
                    ProductVariant.objects.update_or_create(
                        product=product,
                        sku=f"{product.sku}-V1",
                        defaults={
                            "watt": str(row.get("watt") or ""),
                            "voltage": str(row.get("voltage") or ""),
                            "color": str(row.get("color") or ""),
                            "pole": str(row.get("pole") or ""),
                            "size": str(row.get("size") or ""),
                            "capacity": str(row.get("capacity") or ""),
                            "price": row.get("price") or 0,
                            "dealer_price": row.get("dealer_price") or None,
                            "stock": row.get("stock") or 0,
                        },
                    )
                    created += 1
                except Exception as e:
                    errors.append(f"Row {idx}: {e}")
        return Response({"created": created, "errors": errors})
