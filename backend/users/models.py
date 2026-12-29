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
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=UserRole.choices, default=UserRole.CUSTOMER)

    def __str__(self):
        return f"{self.user.username} - {self.role}"


class RolePermission(models.Model):
    role = models.CharField(max_length=32)
    permission_code = models.CharField(max_length=64)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [("role", "permission_code")]

    def __str__(self):
        return f"{self.role} :: {self.permission_code}"


class AuditLog(models.Model):
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    action = models.CharField(max_length=64)
    entity = models.CharField(max_length=64)
    entity_id = models.CharField(max_length=64, blank=True)
    detail = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user_id or 'anon'} :: {self.action}"
