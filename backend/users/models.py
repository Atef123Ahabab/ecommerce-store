from django.contrib.auth.models import User
from django.db import models


class UserRole(models.TextChoices):
    ADMIN = 'ADMIN', 'Admin'
    DEALER = 'DEALER', 'Dealer'
    DISTRIBUTOR = 'DISTRIBUTOR', 'Distributor'
    SALES_REP = 'SALES_REP', 'Sales Representative'
    SELLER = 'SELLER', 'Seller'
    CUSTOMER = 'CUSTOMER', 'Retail Customer'

class Profile(models.Model):
    role = models.CharField(max_length=32, choices=UserRole.choices, default=UserRole.CUSTOMER)
    ROLE_CHOICES = [
        ('ADMIN', 'Admin'),
        ('SELLER', 'Seller'),
        ('CUSTOMER', 'Customer'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=32, choices=ROLE_CHOICES, default='CUSTOMER')

    def __str__(self):
        return f"{self.user.username} - {self.role}"


ROLE_CHOICES = [
    ("SUPER_ADMIN", "Super Admin / Company Owner"),
    ("ADMIN", "Admin / ERP Administrator"),
    ("SALES_MANAGER", "Sales Manager"),
    ("INVENTORY_MANAGER", "Inventory Manager"),
    ("DEALER_MANAGER", "Dealer Manager"),
    ("DISTRIBUTION_MANAGER", "Distribution Manager"),
    ("FINANCE_MANAGER", "Finance Manager"),
    ("PURCHASE_MANAGER", "Purchase Manager"),
    ("HR_MANAGER", "HR Manager"),
    ("SUPPORT_MANAGER", "Support Manager"),
    ("WAREHOUSE_STAFF", "Warehouse Staff"),
    ("DEALER", "Dealer"),
    ("DISTRIBUTOR", "Distributor"),
    ("SALES_REP", "Sales Representative"),
    ("SELLER", "Seller"),
    ("CUSTOMER", "Customer"),
]


class RolePermission(models.Model):
    role = models.CharField(max_length=32)
    permission_code = models.CharField(max_length=64)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("role", "permission_code")

class AuditLog(models.Model):
    user = models.ForeignKey("auth.User", on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=64)
    entity = models.CharField(max_length=64)
    entity_id = models.CharField(max_length=64, blank=True)
    detail = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
