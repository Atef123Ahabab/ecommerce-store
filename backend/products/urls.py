from django.urls import path
from products.views import (
    ProductListView,
    ProductCreateView,
    ModerateProductView,
    PendingProductListView,
)

urlpatterns = [
    # All product routes moved to catalog/urls.py
    # (see /api/catalog/products/ etc.)
    # REMOVED:
#     path("products/", ProductListView.as_view(), name="product-list"),
#     path("products/create/", ProductCreateView.as_view(), name="product-create"),
#     path("products/<uuid:pk>/moderate/", ModerateProductView.as_view(), name="product-moderate"),
#     path("admin/products/pending/", PendingProductListView.as_view(), name="pending-products"),
]
