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
