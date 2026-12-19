from django.contrib import admin

from .models import CafeTable, Reservation

admin.site.register(CafeTable)


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ("customer_name", "table", "reserved_for", "status")
    list_filter = ("status",)
