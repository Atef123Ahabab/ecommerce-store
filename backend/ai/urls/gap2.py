from django.urls import path
from ai.views import gap2 as v

urlpatterns = [
    path("describe/", v.DescribeProductView.as_view(), name="ai-describe"),
    path("compare/", v.CompareProductsView.as_view(), name="ai-compare"),
    path("recommend/<int:product_id>/", v.RecommendProductView.as_view(), name="ai-recommend"),
    path("import/upload/", v.ImportUploadView.as_view(), name="ai-import-upload"),
    path("import/<int:job_id>/", v.ImportJobDetailView.as_view(), name="ai-import-detail"),
    path("import/<int:pk>/edit/", v.ImportProductEditView.as_view(), name="ai-import-edit"),
    path("import/<int:job_id>/approve/", v.ImportApproveView.as_view(), name="ai-import-approve"),
]

from django.urls import path as _p
from ai.views import gap2 as _v

urlpatterns += [
    _p("ocr/", _v.OCRView.as_view(), name="ai-ocr"),
    _p("quote/", _v.QuoteView.as_view(), name="ai-quote"),
    _p("translate/", _v.TranslateView.as_view(), name="ai-translate"),
    _p("insights/", _v.InsightsView.as_view(), name="ai-insights"),
    _p("categorize/", _v.CategorizeView.as_view(), name="ai-categorize"),
    _p("extract-specs/", _v.ExtractSpecsView.as_view(), name="ai-extract-specs"),
    _p("warranty/", _v.WarrantyView.as_view(), name="ai-warranty"),
]

from django.urls import path as _p
from ai.views import gap2 as _v
urlpatterns += [_p("dealer-assistant/", _v.DealerAssistantView.as_view(), name="ai-dealer-assistant")]
