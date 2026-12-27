from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum
from .models import Profile, RolePermission, AuditLog

ROLE_MODULES = {
    "SUPER_ADMIN": ["executive","users","products","inventory","dealer","sales","purchase","finance","hr","reports","security"],
    "ADMIN": ["executive","users","products","inventory","dealer","sales","purchase","finance","reports"],
    "SALES_MANAGER": ["sales","dealer","reports"],
    "INVENTORY_MANAGER": ["inventory","purchase"],
    "DEALER_MANAGER": ["dealer","sales"],
    "DISTRIBUTION_MANAGER": ["dealer","inventory"],
    "FINANCE_MANAGER": ["finance","reports"],
    "PURCHASE_MANAGER": ["purchase","inventory"],
    "HR_MANAGER": ["hr"],
    "SUPPORT_MANAGER": ["support"],
    "WAREHOUSE_STAFF": ["inventory"],
    "DEALER": ["dealer","sales"],
    "DISTRIBUTOR": ["dealer","inventory"],
    "SALES_REP": ["sales"],
    "SELLER": ["products"],
    "CUSTOMER": ["store"],
}

def get_role(user):
    return getattr(getattr(user, "profile", None), "role", "") or ("ADMIN" if user.is_superuser else "CUSTOMER")

class ErpPermissionsView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        role = get_role(request.user)
        modules = ROLE_MODULES.get(role, ["store"])
        return Response({"role": role, "modules": modules})

class ErpSummaryView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        # Safe demo metrics derived from existing models where possible
        from catalog.models import Product
        role = get_role(request.user)
        total_products = Product.objects.count()
        pending = Product.objects.filter(status="PENDING").count() if hasattr(Product, "status") else 0
        return Response({
            "role": role,
            "kpis": {
                "total_products": total_products,
                "pending_products": pending,
                "inventory_value": "৳ 4.1M",
                "monthly_revenue": "৳ 1.8M",
            },
            "modules": ROLE_MODULES.get(role, ["store"]),
        })

class AuditLogView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        role = get_role(request.user)
        if role not in ("SUPER_ADMIN", "ADMIN"):
            return Response({"detail": "Not authorised"}, status=403)
        logs = AuditLog.objects.order_by("-created_at")[:100].values(
            "id", "action", "entity", "entity_id", "detail", "created_at"
        )
        return Response(list(logs))
