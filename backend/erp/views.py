from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum
from .models import Warehouse, StockLedger, Supplier, PurchaseOrder, Quotation, FinanceEntry, Employee, ApprovalRequest

def role_of(user):
    return getattr(getattr(user, "profile", None), "role", "") or ("ADMIN" if user.is_superuser else "CUSTOMER")

ALLOWED = {
    "INVENTORY_MANAGER": {"inventory","warehouse"},
    "WAREHOUSE_STAFF": {"inventory"},
    "PURCHASE_MANAGER": {"purchase","inventory"},
    "FINANCE_MANAGER": {"finance"},
    "HR_MANAGER": {"hr"},
    "SALES_MANAGER": {"sales"},
    "ADMIN": {"inventory","purchase","finance","hr","sales","warehouse","approvals"},
    "SUPER_ADMIN": {"inventory","purchase","finance","hr","sales","warehouse","approvals"},
}

def can(user, module):
    r = role_of(user)
    return module in ALLOWED.get(r, set())

class InventoryListView(APIView):
    permission_classes=[IsAuthenticated]
    def get(self, request):
        if not can(request.user,"inventory"): return Response({"detail":"Forbidden"},status=403)
        items=list(StockLedger.objects.values())
        total_qty=StockLedger.objects.aggregate(q=Sum("quantity"))["q"] or 0
        low=list(StockLedger.objects.filter(quantity__lte=10).values("sku","quantity"))
        return Response({"items":items,"total_quantity":total_qty,"low_stock":low})

class PurchaseListView(APIView):
    permission_classes=[IsAuthenticated]
    def get(self, request):
        if not can(request.user,"purchase"): return Response({"detail":"Forbidden"},status=403)
        return Response({"purchase_orders":list(PurchaseOrder.objects.values()), "suppliers":list(Supplier.objects.values())})

class FinanceListView(APIView):
    permission_classes=[IsAuthenticated]
    def get(self, request):
        if not can(request.user,"finance"): return Response({"detail":"Forbidden"},status=403)
        rec=FinanceEntry.objects.filter(entry_type="RECEIVABLE").aggregate(s=Sum("amount"))["s"] or 0
        pay=FinanceEntry.objects.filter(entry_type="PAYABLE").aggregate(s=Sum("amount"))["s"] or 0
        exp=FinanceEntry.objects.filter(entry_type="EXPENSE").aggregate(s=Sum("amount"))["s"] or 0
        rev=FinanceEntry.objects.filter(entry_type="REVENUE").aggregate(s=Sum("amount"))["s"] or 0
        return Response({"receivables":rec,"payables":pay,"expenses":exp,"revenue":rev,"entries":list(FinanceEntry.objects.values()[:50])})

class HrListView(APIView):
    permission_classes=[IsAuthenticated]
    def get(self, request):
        if not can(request.user,"hr"): return Response({"detail":"Forbidden"},status=403)
        return Response({"employees":list(Employee.objects.values())})

class ApprovalsListView(APIView):
    permission_classes=[IsAuthenticated]
    def get(self, request):
        if not can(request.user,"approvals"): return Response({"detail":"Forbidden"},status=403)
        return Response({"approvals":list(ApprovalRequest.objects.values()[:50])})


from rest_framework import status

def _audit(user, action, entity, entity_id="", detail=""):
    try:
        from users.models import AuditLog
        AuditLog.objects.create(user=user, action=action, entity=entity, entity_id=str(entity_id), detail=detail)
    except Exception:
        pass

class StockAdjustView(APIView):
    permission_classes=[IsAuthenticated]
    def post(self, request):
        if not can(request.user,"inventory"): return Response({"detail":"Forbidden"},status=403)
        sku = request.data.get("sku")
        qty = int(request.data.get("quantity", 0))
        wh_id = request.data.get("warehouse_id")
        name = request.data.get("product_name", "")
        if not sku: return Response({"detail":"sku required"}, status=400)
        wh = Warehouse.objects.filter(id=wh_id).first() if wh_id else Warehouse.objects.first()
        if not wh:
            wh = Warehouse.objects.create(name="Main Warehouse", location="Dhaka")
        obj, _ = StockLedger.objects.get_or_create(warehouse=wh, sku=sku, defaults={"product_name": name, "quantity": 0})
        obj.quantity += qty
        obj.save()
        _audit(request.user, "STOCK_ADJUST", "StockLedger", obj.id, f"{sku}: {qty:+d}")
        return Response({"sku": obj.sku, "quantity": obj.quantity, "warehouse": wh.name})

class PurchaseCreateView(APIView):
    permission_classes=[IsAuthenticated]
    def post(self, request):
        if not can(request.user,"purchase"): return Response({"detail":"Forbidden"},status=403)
        supplier, _ = Supplier.objects.get_or_create(name=request.data.get("supplier","Default Supplier"))
        po = PurchaseOrder.objects.create(
            supplier=supplier,
            total=request.data.get("total",0),
            created_by=request.user,
            status="REQUESTED",
        )
        _audit(request.user, "PURCHASE_REQUEST", "PurchaseOrder", po.id, str(po.total))
        return Response({"id": po.id, "status": po.status, "supplier": supplier.name})

class PurchaseStatusView(APIView):
    permission_classes=[IsAuthenticated]
    def patch(self, request, pk):
        role = role_of(request.user)
        if role not in ("ADMIN","SUPER_ADMIN"):
            return Response({"detail":"Only admin can approve/receive"}, status=403)
        po = PurchaseOrder.objects.filter(id=pk).first()
        if not po: return Response({"detail":"Not found"}, status=404)
        new_status = request.data.get("status")
        if new_status not in ("APPROVED","RECEIVED"):
            return Response({"detail":"Invalid status"}, status=400)
        po.status = new_status
        po.save()
        _audit(request.user, f"PURCHASE_{new_status}", "PurchaseOrder", po.id, "")
        return Response({"id": po.id, "status": po.status})

class FinanceEntryCreateView(APIView):
    permission_classes=[IsAuthenticated]
    def post(self, request):
        if not can(request.user,"finance"): return Response({"detail":"Forbidden"},status=403)
        etype = request.data.get("entry_type","EXPENSE")
        amount = request.data.get("amount",0)
        entry = FinanceEntry.objects.create(entry_type=etype, amount=amount, description=request.data.get("description",""))
        _audit(request.user, "FINANCE_ENTRY", "FinanceEntry", entry.id, f"{etype} {amount}")
        return Response({"id": entry.id, "entry_type": entry.entry_type, "amount": str(entry.amount)})

class HrEmployeeCreateView(APIView):
    permission_classes=[IsAuthenticated]
    def post(self, request):
        if not can(request.user,"hr"): return Response({"detail":"Forbidden"},status=403)
        emp = Employee.objects.create(
            department=request.data.get("department",""),
            designation=request.data.get("designation",""),
            salary=request.data.get("salary",0),
        )
        _audit(request.user, "HR_CREATE_EMPLOYEE", "Employee", emp.id, emp.designation)
        return Response({"id": emp.id, "department": emp.department, "designation": emp.designation})

class ApprovalCreateView(APIView):
    permission_classes=[IsAuthenticated]
    def post(self, request):
        ar = ApprovalRequest.objects.create(
            entity=request.data.get("entity",""),
            entity_id=str(request.data.get("entity_id","")),
            requested_by=request.user,
            reason=request.data.get("reason",""),
        )
        return Response({"id": ar.id, "status": ar.status})

class ApprovalDecisionView(APIView):
    permission_classes=[IsAuthenticated]
    def patch(self, request, pk):
        role = role_of(request.user)
        if role not in ("ADMIN","SUPER_ADMIN"):
            return Response({"detail":"Only admin can decide"}, status=403)
        ar = ApprovalRequest.objects.filter(id=pk).first()
        if not ar: return Response({"detail":"Not found"}, status=404)
        decision = request.data.get("status","APPROVED")
        if decision not in ("APPROVED","REJECTED"):
            return Response({"detail":"Invalid"}, status=400)
        ar.status = decision
        ar.save()
        _audit(request.user, f"APPROVAL_{decision}", "ApprovalRequest", ar.id, ar.entity)
        return Response({"id": ar.id, "status": ar.status})
