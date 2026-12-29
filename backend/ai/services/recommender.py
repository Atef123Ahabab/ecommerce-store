import logging
from typing import List, Dict, Any, Optional

from django.db.models import Q, Count, Avg

from catalog.models import Product

logger = logging.getLogger(__name__)


def recommend_for(product_id: int, limit: int = 6) -> List[Dict[str, Any]]:
    """Recommend products similar to the given product.

    Uses a combination of:
    - Category/brand matching
    - Feature similarity
    - Rating/review score correlation

    Args:
        product_id: The product to base recommendations on.
        limit: Maximum number of recommendations.

    Returns:
        List of dicts with {product_id, name, slug, score, reason}
    """
    try:
        # Get the base product
        product = Product.objects.get(pk=product_id, status="APPROVED")
    except Product.DoesNotExist:
        return []

    # Build recommendation score for all approved products
    all_products = Product.objects.filter(status="APPROVED").exclude(pk=product_id)

    scored = []

    for p in all_products:
        score = 0.0
        reasons = []

        # Category match (high weight)
        if product.category == p.category:
            score += 0.4
            reasons.append("same category")

        # Brand match (medium weight)
        if product.brand == p.brand:
            score += 0.3
            reasons.append("same brand")

        # Feature overlap (lower weight)
        product_features = set(product.features or [])
        p_features = set(p.features or [])
        if product_features and p_features:
            overlap = len(product_features & p_features)
            if overlap > 0:
                score += 0.1 * min(overlap / max(len(product_features), 1), 1.0)
                reasons.append(f"{overlap} feature(s) overlap")

        # Price range similarity (closer prices = higher score)
        if product.price if hasattr(product, 'price') else (product.variants.first().price if product.variants.exists() else 0) and p.price if hasattr(p, 'price') else (p.variants.first().price if p.variants.exists() else 0):
            price_diff = abs(float(product.price if hasattr(product, 'price') else (product.variants.first().price if product.variants.exists() else 0)) - float(p.price if hasattr(p, 'price') else (p.variants.first().price if p.variants.exists() else 0)))
            if price_diff < 50:
                score += 0.1
                reasons.append("similar price range")
            elif price_diff < 200:
                score += 0.05
                reasons.append("moderate price difference")

        # New arrival / featured boost
        if p.is_new_arrival:
            score += 0.1
            reasons.append("new arrival")
        if p.is_featured:
            score += 0.05
            reasons.append("featured")

        if score > 0:
            scored.append({
                "product_id": p.pk,
                "name": p.name or "Unknown",
                "slug": p.slug or "",
                "score": round(score, 3),
                "reason": "; ".join(reasons) if reasons else "similar product",
            })

    # Sort by score descending and take top limit
    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:limit]


def recommend_for_user(user, limit: int = 6) -> List[Dict[str, Any]]:
    """Recommend products for a specific user based on their history.

    Uses:
    - User's import history (what they've looked at/approved)
    - Their interaction with AI recommendations
    - Category/brand preferences from their history

    Args:
        user: A Django user instance.
        limit: Maximum number of recommendations.

    Returns:
        List of dicts with {product_id, name, slug, score, reason}
    """
    from ai.models import ImportJob, ImportProduct, AIRecommendation

    scored = []

    # Strategy 1: Look at products from import jobs created by this user
    import_jobs = ImportJob.objects.filter(created_by=user).select_related(
        "created_by"
    )

    imported_products = ImportProduct.objects.filter(
        job__in=import_jobs,
        status="APPROVED"
    ).values("product").annotate(
        approval_count=Count("product")
    ).order_by("-approval_count")[:20]

    # Strategy 2: Look at existing AI recommendations for this user
    existing_recs = AIRecommendation.objects.filter(
        user=user
    ).select_related("product").order_by("-score")[:10]

    # Collect product IDs from both sources
    product_ids = set()
    rec_reasons = {}

    # Add from import history
    for ip in imported_products:
        pid = ip["product"]
        product_ids.add(pid)
        if pid not in rec_reasons:
            rec_reasons[pid] = "previously imported and approved"

    # Add from existing recommendations
    for rec in existing_recs:
        pid = rec.product_id
        product_ids.add(pid)
        reason = rec_reasons.get(pid, "")
        reason = f"{reason} AI rec" if reason else "AI recommendation"
        rec_reasons[pid] = reason

    # Build scores for these products
    if product_ids:
        all_products = Product.objects.filter(pk__in=product_ids).select_related(
            "category", "brand"
        )

        for p in all_products:
            base_score = 0.5  # base score for being in user's history
            reason = rec_reasons.get(p.pk, "user interest")

            # Boost based on import frequency
            import_count = ImportProduct.objects.filter(
                job__created_by=user,
                product=p.pk,
                status="APPROVED"
            ).count()
            if import_count > 0:
                base_score += min(import_count * 0.1, 0.3)
                reason = f"{reason} ({import_count} imports)"

            # Boost based on existing AI rec score
            existing_rec = AIRecommendation.objects.filter(
                user=user,
                product=p.pk
            ).first()
            if existing_rec:
                base_score = max(base_score, existing_rec.score)
                reason = f"{reason} (score {existing_rec.score:.2f})"

            scored.append({
                "product_id": p.pk,
                "name": p.name or "Unknown",
                "slug": p.slug or "",
                "score": round(base_score, 3),
                "reason": reason,
            })

    # Sort by score descending and take top limit
    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:limit]