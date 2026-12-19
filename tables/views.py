from datetime import timedelta

from django import forms
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import TemplateView

from core.crud import CreateBase, DeleteBase, ListBase, UpdateBase
from core.forms import BootstrapModelForm
from core.permissions import MANAGERS, RoleRequiredMixin
from orders.models import Order

from .models import CafeTable, Reservation


class TableForm(BootstrapModelForm):
    class Meta:
        model = CafeTable
        fields = ["number", "seats", "location"]


class ReservationForm(BootstrapModelForm):
    class Meta:
        model = Reservation
        fields = ["table", "customer_name", "phone", "party_size", "reserved_for",
                  "duration_minutes", "status", "note"]
        widgets = {"reserved_for": forms.DateTimeInput(
            attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M")}


class TableBoard(RoleRequiredMixin, TemplateView):
    template_name = "tables/board.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        now = timezone.now()
        open_orders = {}
        for order in Order.objects.filter(status__in=Order.OPEN, table__isnull=False):
            open_orders.setdefault(order.table_id, []).append(order)
        upcoming = {}
        for booking in Reservation.objects.filter(
            status=Reservation.Status.BOOKED,
            reserved_for__gte=now - timedelta(hours=8), reserved_for__lte=now + timedelta(hours=2),
        ).order_by("reserved_for"):
            if booking.reserved_for + timedelta(minutes=booking.duration_minutes) > now:
                upcoming.setdefault(booking.table_id, booking)
        tables = list(CafeTable.objects.all())
        for table in tables:
            table.open_orders = open_orders.get(table.pk, [])
            table.booking = upcoming.get(table.pk)
            table.state = "occupied" if table.open_orders else "reserved" if table.booking else "available"
        context["tables"] = tables
        return context


class TableCreate(CreateBase):
    roles = MANAGERS
    model = CafeTable
    form_class = TableForm
    title = "Add Table"
    success_url = reverse_lazy("table_list")


class TableUpdate(UpdateBase):
    roles = MANAGERS
    model = CafeTable
    form_class = TableForm
    title = "Edit Table"
    success_url = reverse_lazy("table_list")


class TableDelete(DeleteBase):
    roles = MANAGERS
    model = CafeTable
    success_url = reverse_lazy("table_list")


class ReservationList(ListBase):
    model = Reservation
    title = "Reservations"
    columns = (("Date", lambda r: timezone.localtime(r.reserved_for).strftime("%d %b %Y %H:%M")),
               ("Table", "table"), ("Name", "customer_name"), ("Phone", "phone"),
               ("Guests", "party_size"), ("Status", "status"))
    search_fields = ("customer_name", "phone")
    add_url, edit_url, delete_url = "reservation_add", "reservation_edit", "reservation_delete"


class ReservationCreate(CreateBase):
    model = Reservation
    form_class = ReservationForm
    title = "New Reservation"
    success_url = reverse_lazy("reservation_list")


class ReservationUpdate(UpdateBase):
    model = Reservation
    form_class = ReservationForm
    title = "Edit Reservation"
    success_url = reverse_lazy("reservation_list")


class ReservationDelete(DeleteBase):
    model = Reservation
    success_url = reverse_lazy("reservation_list")
