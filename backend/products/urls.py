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

from django.urls import path
from .views import ProductImageUploadView, ProductImageDeleteView

urlpatterns += [
    path("products/<int:product_id>/upload-image/", ProductImageUploadView.as_view(), name="product-image-upload"),
]

from django.urls import path as _p
urlpatterns += [
    _p("products/<int:product_id>/images/<int:image_id>/",
       ProductImageDeleteView.as_view(),
       name="product-image-delete"),
]
