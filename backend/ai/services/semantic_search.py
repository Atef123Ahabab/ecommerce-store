import logging
from typing import List, Dict, Any, Optional

from django.db.models import Q, Count

from catalog.models import Product

logger = logging.getLogger(__name__)


def search(query: str, limit: int = 12) -> List[Dict[str, Any]]:
    """Hybrid semantic + keyword search over approved Products.

    Scoring: 0.7 * cosine_similarity + 0.3 * keyword_match

    Args:
        query: The search query text.
        limit: Maximum number of results to return.

    Returns:
        List of dicts with {product_id, name, slug, score, reason}
    """
    if not query or not query.strip():
        return []

    query_lower = query.lower().strip()

    # Build candidate pool: up to 200 approved products
    candidates = Product.objects.filter(
        status="APPROVED"
    )[:200]

    # Get embeddings for query
    from ai.services.gemini_client import embed

    try:
        query_vec = embed(query)
        if not query_vec:
            query_vec = [0.0] * 768
    except Exception:
        query_vec = [0.0] * 768

    scored_products = []

    for product in candidates:
        # Semantic score (cosine similarity with product description/features)
        semantic_score = 0.0
        try:
            # Use product's features + name + description for semantic matching
            desc_parts = []
            if product.name:
                desc_parts.append(product.name)
            if product.features:
                desc_parts.extend(product.features)
            if product.description:
                desc_parts.append(product.description)

            desc_text = " ".join(desc_parts)
            if desc_text.strip():
                # Embed the combined product text
                product_vec = embed(desc_text)
                if product_vec:
                    # Cosine similarity approximation
                    dot = sum(a * b for a, b in zip(query_vec, product_vec))
                    q_mag = sum(a ** 2 for a in query_vec) ** 0.5
                    p_mag = sum(b ** 2 for b in product_vec) ** 0.5
                    if q_mag > 0 and p_mag > 0:
                        semantic_score = dot / (q_mag * p_mag)
                    semantic_score = max(semantic_score, 0.0)  # clamp to [0, 1]
                else:
                    semantic_score = 0.0
            else:
                semantic_score = 0.0
        except Exception:
            semantic_score = 0.0

        # Keyword score
        keyword_score = 0.0
        if query_lower:
            # Check name
            name_match = query_lower in (product.name or "").lower()
            # Check SKU
            sku_match = query_lower in (product.sku or "").lower()
            # Check features
            features_match = any(
                query_lower in f.lower() for f in (product.features or [])
            )

            if name_match:
                keyword_score += 0.5
            if sku_match:
                keyword_score += 0.3
            if features_match:
                keyword_score += 0.2

        # Combined score: 0.7 * semantic + 0.3 * keyword
        combined_score = round(0.7 * semantic_score + 0.3 * keyword_score, 4)

        if combined_score > 0:
            # Build reason string
            reasons = []
            if name_match:
                reasons.append(f"matches name '{product.name}'")
            if sku_match:
                reasons.append(f"matches SKU '{product.sku}'")
            if features_match:
                reasons.append("feature match")

            reason = "; ".join(reasons) if reasons else "relevant product"

            scored_products.append({
                "product_id": product.pk,
                "name": product.name or "Unknown",
                "slug": product.slug or "",
                "score": combined_score,
                "reason": reason,
            })

    # Sort by score descending
    scored_products.sort(key=lambda x: x["score"], reverse=True)

    return scored_products[:limit]