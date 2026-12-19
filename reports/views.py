from django.http import Http404
from django.shortcuts import render
from django.urls import reverse_lazy
from django.utils.dateparse import parse_date

from core.crud import CreateBase, DeleteBase, ListBase, UpdateBase
from core.forms import BootstrapModelForm, date_widget
from core.models import CafeSettings
from core.permissions import MANAGERS, role_required

from . import exports
from .models import Expense
from .queries import REPORTS, period_range


def _date(text, default):
    try:
        return parse_date(text or "") or default
    except ValueError:
        return default


@role_required(*MANAGERS)
def report(request, kind="sales"):
    if kind not in REPORTS:
        raise Http404
    period = request.GET.get("period", "daily")
    start, end = period_range(period)
    if period == "custom":
        start, end = _date(request.GET.get("start"), start), _date(request.GET.get("end"), end)
    title, headers, builder = REPORTS[kind]
    rows = builder(start, end)
    cafe = CafeSettings.load()
    filename = f"{kind}_{start}_{end}"
    subtitle = f"{cafe.name} | {start} to {end} | amounts in {cafe.currency}"
    if request.GET.get("export") == "xlsx":
        return exports.excel(title, headers, rows, filename)
    if request.GET.get("export") == "pdf":
        return exports.pdf(title, subtitle, headers, rows, filename)
    total = sum(row[-1] for row in rows) if kind != "profit" else None
    return render(request, "reports/report.html", {
        "title": title, "headers": headers, "rows": rows, "kind": kind, "period": period,
        "start": start, "end": end, "total": total,
    })


class ExpenseForm(BootstrapModelForm):
    class Meta:
        model = Expense
        fields = "__all__"
        widgets = {"date": date_widget()}


class ExpenseList(ListBase):
    roles = MANAGERS
    model = Expense
    title = "Expenses"
    columns = (("Date", "date"), ("Category", "category"), ("Description", "description"), ("Amount", "amount"))
    search_fields = ("description",)
    add_url, edit_url, delete_url = "expense_add", "expense_edit", "expense_delete"


class ExpenseCreate(CreateBase):
    roles = MANAGERS
    model = Expense
    form_class = ExpenseForm
    title = "Add Expense"
    success_url = reverse_lazy("expense_list")


class ExpenseUpdate(UpdateBase):
    roles = MANAGERS
    model = Expense
    form_class = ExpenseForm
    title = "Edit Expense"
    success_url = reverse_lazy("expense_list")


class ExpenseDelete(DeleteBase):
    roles = MANAGERS
    model = Expense
    success_url = reverse_lazy("expense_list")
