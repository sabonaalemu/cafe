from django.core.validators import MinValueValidator
from django.db import models

from core.models import validate_image_size


class Product(models.Model):
    name = models.CharField(max_length=100, unique=True)
    category = models.ForeignKey("categories.Category", on_delete=models.PROTECT, related_name="products")
    image = models.ImageField(upload_to="products/", blank=True, validators=[validate_image_size])
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    description = models.TextField(blank=True)
    is_available = models.BooleanField("Available", default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name
