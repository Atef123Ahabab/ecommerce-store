from django.urls import path
from .views import (
    WishlistView,
    WishlistDeleteView,
    ReviewListCreateView,
    UploadDatasheetView,
    CategoryListView,
    ProductListView,
    ProductDetailView,
    ProductCreateView,
    ModerateProductView,
    PendingProductListView,
)

urlpatterns = [
    path("catalog/products/<int:pk>/upload-datasheet/", UploadDatasheetView.as_view(), name="catalog-upload-datasheet"),
    path("catalog/categories/", CategoryListView.as_view(), name="category-list"),
    path("catalog/products/", ProductListView.as_view(), name="catalog-product-list"),
    path("catalog/products/create/", ProductCreateView.as_view(), name="catalog-product-create"),
    path("catalog/products/<slug:slug>/", ProductDetailView.as_view(), name="catalog-product-detail"),
    path("catalog/products/<int:pk>/moderate/", ModerateProductView.as_view(), name="catalog-product-moderate"),
    path("catalog/admin/products/pending/", PendingProductListView.as_view(), name="catalog-pending-products"),
    path("catalog/wishlist/", WishlistView.as_view(), name="wishlist-list"),
    path("catalog/wishlist/<int:pk>/", WishlistDeleteView.as_view(), name="wishlist-delete"),
    path("catalog/products/<int:product_id>/reviews/", ReviewListCreateView.as_view(), name="review-list"),
]

from .import_views import BulkProductImportView
urlpatterns += [
    path("catalog/admin/products/import/", BulkProductImportView.as_view(), name="catalog-product-import"),
]
