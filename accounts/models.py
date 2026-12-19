from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "admin", "Admin"
        MANAGER = "manager", "Manager"
        CASHIER = "cashier", "Cashier"
        WAITER = "waiter", "Waiter"

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.WAITER)

    @property
    def effective_role(self):
        return "admin" if self.is_superuser else self.role

    @property
    def is_admin_role(self):
        return self.effective_role == "admin"

    @property
    def is_manager_up(self):
        return self.effective_role in ("admin", "manager")

    @property
    def can_take_payment(self):
        return self.effective_role in ("admin", "manager", "cashier")
