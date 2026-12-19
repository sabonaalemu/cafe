from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


def validate_image_size(file):
    if file.size > 3 * 1024 * 1024:
        raise ValidationError("Image must be 3 MB or smaller.")


class CafeSettings(models.Model):
    name = models.CharField("Cafe name", max_length=100, default="My Cafe")
    logo = models.ImageField(upload_to="logo/", blank=True, validators=[validate_image_size])
    address = models.CharField(max_length=200, blank=True)
    phone = models.CharField(max_length=30, blank=True)
    currency = models.CharField(max_length=8, default="ETB")
    tax_percent = models.DecimalField(
        max_digits=5, decimal_places=2, default=Decimal("15.00"),
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    receipt_header = models.CharField(max_length=200, blank=True)
    receipt_footer = models.CharField(max_length=200, blank=True, default="Thank you, come again!")
    receipt_show_logo = models.BooleanField(default=True)
    receipt_width_mm = models.PositiveSmallIntegerField(choices=[(58, "58 mm"), (80, "80 mm")], default=80)

    class Meta:
        verbose_name_plural = "cafe settings"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        return cls.objects.get_or_create(pk=1)[0]
