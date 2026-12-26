"""
Compare multiple products by attributes.
Only reads fields that exist on catalog.Product and ProductVariant.
"""
import logging
from typing import Dict, Any, List

from catalog.models import Product

logger = logging.getLogger(__name__)


def _first_variant(product):
    try:
        return list(product.variants.all())[:1][0] if product.variants.exists() else None
    except Exception:
        return None


def _v_price(v):
    if v and getattr(v, "price", None) is not None:
        return float(v.price)
    return 0.0


def _v_dealer(v):
    if v and getattr(v, "dealer_price", None) is not None:
        return float(v.dealer_price)
    return 0.0


def _v_stock(v):
    if v and getattr(v, "stock", None) is not None:
        return int(v.stock)
    return 0


def compare(product_ids: List[int]) -> Dict[str, Any]:
    if not product_ids:
        return {"columns": [], "rows": []}

    products = Product.objects.filter(pk__in=product_ids).select_related("category", "brand")

    by_id = {}
    for p in products:
        v = _first_variant(p)
        by_id[p.pk] = {
            "name": getattr(p, "name", ""),
            "sku": getattr(p, "sku", ""),
            "price": _v_price(v),
            "dealer_price": _v_dealer(v),
            "stock": _v_stock(v),
            "category": getattr(getattr(p, "category", None), "name", ""),
            "brand": getattr(getattr(p, "brand", None), "name", ""),
            "description": getattr(p, "description", "") or "",
        }

    columns = ["name", "sku", "price", "dealer_price", "stock", "category", "brand", "description"]
    rows = []
    for pid in product_ids:
        d = by_id.get(pid, {})
        rows.append([str(d.get(c, "")) for c in columns])

    return {"columns": columns, "rows": rows}
