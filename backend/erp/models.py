from django.db import models
from django.conf import settings

class Warehouse(models.Model):
    name = models.CharField(max_length=120)
    location = models.CharField(max_length=255, blank=True)
    is_active = models.BooleanField(default=True)

class StockLedger(models.Model):
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name="stock")
    sku = models.CharField(max_length=64)
    product_name = models.CharField(max_length=255, blank=True)
    quantity = models.IntegerField(default=0)
    reorder_level = models.IntegerField(default=10)
    updated_at = models.DateTimeField(auto_now=True)

class Supplier(models.Model):
    name = models.CharField(max_length=150)
    contact = models.CharField(max_length=150, blank=True)
    email = models.EmailField(blank=True)

class PurchaseOrder(models.Model):
    STATUS = [("DRAFT","Draft"),("REQUESTED","Requested"),("APPROVED","Approved"),("RECEIVED","Received")]
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS, default="DRAFT")
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class Quotation(models.Model):
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    note = models.TextField(blank=True)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=20, default="PENDING")
    created_at = models.DateTimeField(auto_now_add=True)

class FinanceEntry(models.Model):
    TYPE = [("RECEIVABLE","Receivable"),("PAYABLE","Payable"),("EXPENSE","Expense"),("REVENUE","Revenue")]
    entry_type = models.CharField(max_length=20, choices=TYPE)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class Employee(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    department = models.CharField(max_length=80, blank=True)
    designation = models.CharField(max_length=80, blank=True)
    joined_on = models.DateField(null=True, blank=True)
    salary = models.DecimalField(max_digits=12, decimal_places=2, default=0)

class ApprovalRequest(models.Model):
    entity = models.CharField(max_length=64)
    entity_id = models.CharField(max_length=64)
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=20, default="PENDING")
    reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
