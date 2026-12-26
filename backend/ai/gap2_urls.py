from django.urls import path
from ai import gap2_views as v

urlpatterns = [
    path("describe/", v.DescribeProductView.as_view(), name="ai-describe"),
    path("compare/", v.CompareProductsView.as_view(), name="ai-compare"),
    path("recommend/<int:product_id>/", v.RecommendProductView.as_view(), name="ai-recommend"),
    path("import/upload/", v.ImportUploadView.as_view(), name="ai-import-upload"),
    path("import/<int:job_id>/", v.ImportJobDetailView.as_view(), name="ai-import-detail"),
    path("import/<int:pk>/edit/", v.ImportProductEditView.as_view(), name="ai-import-edit"),
    path("import/<int:job_id>/approve/", v.ImportApproveView.as_view(), name="ai-import-approve"),
]
