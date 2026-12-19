from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class Employee(models.Model):
    full_name = models.CharField(max_length=100)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                                verbose_name="Login account")
    position = models.CharField("Job position", max_length=60)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    address = models.CharField(max_length=200, blank=True)
    salary = models.DecimalField("Monthly salary", max_digits=10, decimal_places=2,
                                 validators=[MinValueValidator(0)])
    hire_date = models.DateField(default=timezone.localdate)
    is_active = models.BooleanField("Active", default=True)

    class Meta:
        ordering = ["full_name"]

    def __str__(self):
        return self.full_name


class Attendance(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="attendance")
    date = models.DateField(default=timezone.localdate)
    status = models.CharField(max_length=8, default="present", choices=[
        ("present", "Present"), ("late", "Late"), ("absent", "Absent"), ("leave", "On leave")])
    check_in = models.TimeField(null=True, blank=True)
    check_out = models.TimeField(null=True, blank=True)
    note = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["-date", "employee__full_name"]
        constraints = [models.UniqueConstraint(fields=["employee", "date"], name="one_record_per_day")]

    def __str__(self):
        return f"{self.employee} {self.date}"

    def clean(self):
        # night shifts that cross midnight are recorded as two days
        if self.check_in and self.check_out and self.check_out < self.check_in:
            raise ValidationError("Check-out cannot be before check-in.")
