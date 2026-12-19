from datetime import timedelta

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class CafeTable(models.Model):
    number = models.PositiveIntegerField(unique=True, validators=[MinValueValidator(1)])
    seats = models.PositiveSmallIntegerField(default=4, validators=[MinValueValidator(1)])
    location = models.CharField(max_length=50, blank=True)

    class Meta:
        ordering = ["number"]

    def __str__(self):
        return f"Table {self.number}"


class Reservation(models.Model):
    class Status(models.TextChoices):
        BOOKED = "booked", "Booked"
        SEATED = "seated", "Seated"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    table = models.ForeignKey(CafeTable, on_delete=models.CASCADE, related_name="reservations")
    customer_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    party_size = models.PositiveSmallIntegerField(default=2, validators=[MinValueValidator(1)])
    reserved_for = models.DateTimeField("Date and time")
    duration_minutes = models.PositiveSmallIntegerField(
        default=90, validators=[MinValueValidator(15), MaxValueValidator(480)])
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.BOOKED)
    note = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["-reserved_for"]

    def __str__(self):
        return f"{self.customer_name} - {self.table}"

    def clean(self):
        if not (self.table_id and self.reserved_for and self.duration_minutes and self.party_size):
            return
        if self.party_size > self.table.seats:
            raise ValidationError(f"{self.table} seats only {self.table.seats}.")
        if self.status != self.Status.BOOKED:
            return
        start = self.reserved_for
        end = start + timedelta(minutes=self.duration_minutes)
        others = Reservation.objects.filter(
            table_id=self.table_id, status=self.Status.BOOKED,
            reserved_for__lt=end, reserved_for__gt=start - timedelta(minutes=480),
        ).exclude(pk=self.pk)
        for other in others:
            if other.reserved_for + timedelta(minutes=other.duration_minutes) > start:
                raise ValidationError("This table is already reserved at that time.")
