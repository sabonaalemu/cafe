from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class Supplier(models.Model):
    name = models.CharField(max_length=100, unique=True)
    contact_person = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Ingredient(models.Model):
    name = models.CharField(max_length=100, unique=True)
    unit = models.CharField(max_length=5, choices=[("kg", "kg"), ("g", "g"), ("l", "litre"),
                                                   ("ml", "ml"), ("pcs", "pieces")])
    quantity = models.DecimalField("Stock quantity", max_digits=12, decimal_places=3, default=Decimal("0"))
    low_stock_level = models.DecimalField(max_digits=12, decimal_places=3, default=Decimal("0"),
                                          validators=[MinValueValidator(0)])
    purchase_price = models.DecimalField("Purchase price per unit", max_digits=10, decimal_places=2,
                                         validators=[MinValueValidator(0)])
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.unit})"

    @property
    def is_low(self):
        return self.quantity <= self.low_stock_level


class RecipeItem(models.Model):
    """How much of an ingredient one unit of a product consumes."""
    product = models.ForeignKey("products.Product", on_delete=models.CASCADE, related_name="recipe")
    ingredient = models.ForeignKey(Ingredient, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=10, decimal_places=3,
                                   validators=[MinValueValidator(Decimal("0.001"))])

    class Meta:
        constraints = [models.UniqueConstraint(fields=["product", "ingredient"], name="unique_recipe_item")]

    def __str__(self):
        return f"{self.product}: {self.quantity} {self.ingredient}"


class StockMovement(models.Model):
    class Kind(models.TextChoices):
        PURCHASE = "purchase", "Purchase (add)"
        USAGE = "usage", "Usage (remove)"
        WASTE = "waste", "Waste (remove)"
        ADJUSTMENT = "adjustment", "Correction (+ or -)"
        RETURN = "return", "Returned by refund"

    ingredient = models.ForeignKey(Ingredient, on_delete=models.PROTECT, related_name="movements")
    kind = models.CharField(max_length=12, choices=Kind.choices)
    quantity = models.DecimalField(max_digits=12, decimal_places=3)  # signed change
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    note = models.CharField(max_length=200, blank=True)
    order = models.ForeignKey("orders.Order", on_delete=models.CASCADE, null=True, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_kind_display()} {self.quantity} {self.ingredient}"
