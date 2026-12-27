from django.urls import path
from .views import (InventoryListView, PurchaseListView, FinanceListView, HrListView, ApprovalsListView,
    StockAdjustView, PurchaseCreateView, PurchaseStatusView, FinanceEntryCreateView, HrEmployeeCreateView,
    ApprovalCreateView, ApprovalDecisionView)

urlpatterns = [
    path("inventory/", InventoryListView.as_view()),
    path("purchase/", PurchaseListView.as_view()),
    path("finance/", FinanceListView.as_view()),
    path("hr/", HrListView.as_view()),
    path("approvals/", ApprovalsListView.as_view()),
    path("inventory/adjust/", StockAdjustView.as_view()),
    path("purchase/create/", PurchaseCreateView.as_view()),
    path("purchase/<int:pk>/status/", PurchaseStatusView.as_view()),
    path("finance/create/", FinanceEntryCreateView.as_view()),
    path("hr/create/", HrEmployeeCreateView.as_view()),
    path("approvals/create/", ApprovalCreateView.as_view()),
    path("approvals/<int:pk>/decision/", ApprovalDecisionView.as_view()),
]
