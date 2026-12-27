from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("users.urls")),
    path("api/erp/", include("erp.urls")),
    path("api/", include("products.urls")),
    path("api/", include("catalog.urls")),
    path("api/", include("dealers.urls")),
    path("api/", include("billing.urls")), # Added by django-react-jollof
    path("api/ai/", include("ai.urls")),
]
