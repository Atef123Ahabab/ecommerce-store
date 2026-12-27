from .erp_views import ErpPermissionsView, ErpSummaryView, AuditLogView
from django.urls import include, path
from users.views import (
    ChangeRoleView,
    RegisterView,
    LoginView,
    ProfileView,
    AdminOnlyView,
    UserOnlyView,
)

urlpatterns = [
    path("auth/login/", LoginView.as_view(), name="auth-login"),
    path("auth/register/", RegisterView.as_view(), name="auth-register"),
    path("erp/permissions/", ErpPermissionsView.as_view(), name="erp-permissions"),
    path("erp/summary/", ErpSummaryView.as_view(), name="erp-summary"),
    path("erp/audit/", AuditLogView.as_view(), name="erp-audit"),
    path("admin/users/<int:pk>/role/", ChangeRoleView.as_view(), name="change-role"),
    path("admin/", AdminOnlyView.as_view(), name="admin-only"),
    path("user/", UserOnlyView.as_view(), name="user-only"),
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", LoginView.as_view(), name="login"),
    path("profile/", ProfileView.as_view(), name="profile"),
]
