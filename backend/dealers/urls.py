from django.urls import path
from .views import (
    DealerApplicationCreateView,
    DealerApplicationListView,
    DealerApplicationDecisionView,
)

urlpatterns = [
    path("dealers/apply/", DealerApplicationCreateView.as_view(), name="dealer-apply"),
    path("dealers/applications/", DealerApplicationListView.as_view(), name="dealer-applications"),
    path("dealers/applications/<int:pk>/decision/", DealerApplicationDecisionView.as_view(), name="dealer-decision"),
]
