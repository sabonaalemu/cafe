from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class Expense(models.Model):
    date = models.DateField(default=timezone.localdate)
    category = models.CharField(max_length=12, choices=[
        ("rent", "Rent"), ("salary", "Salaries"), ("utilities", "Utilities"),
        ("maintenance", "Maintenance"), ("other", "Other")])
    description = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=12, decimal_places=2,
                                 validators=[MinValueValidator(Decimal("0.01"))])

    class Meta:
        ordering = ["-date", "-pk"]

    def __str__(self):
        return f"{self.description} ({self.amount})"
