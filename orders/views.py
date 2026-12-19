from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_POST

from core.permissions import CASHIERS, STAFF, role_required

from . import services
from .models import Order


def _safe_date(text):
    try:
        return parse_date(text or "")
    except ValueError:
        return None


@role_required(*STAFF)
def order_list(request):
    qs = Order.objects.select_related("customer", "table", "created_by")
    params = request.GET
    q = params.get("q", "").strip()
    if q:
        query = Q(customer__name__icontains=q) | Q(customer__phone__icontains=q)
        if q.lstrip("#").isdecimal():
            query |= Q(pk=int(q.lstrip("#")[:12]))
        qs = qs.filter(query)
    if params.get("status") in Order.Status.values:
        qs = qs.filter(status=params["status"])
    if params.get("payment") in Order.Payment.values:
        qs = qs.filter(payment_status=params["payment"])
    if params.get("customer", "").isdecimal():
        qs = qs.filter(customer_id=params["customer"])
    day = _safe_date(params.get("date"))
    if day:
        qs = qs.filter(created_at__date=day)
    query_string = params.copy()
    query_string.pop("page", None)
    return render(request, "orders/list.html", {
        "page_obj": Paginator(qs, 15).get_page(params.get("page")),
        "statuses": Order.Status.choices, "payments": Order.Payment.choices,
        "params": params, "query_string": query_string.urlencode(),
    })


@role_required(*STAFF)
def order_detail(request, pk):
    order = get_object_or_404(Order.objects.select_related("customer", "table"), pk=pk)
    next_steps = {"pending": [("preparing", "Start preparing"), ("served", "Mark served")],
                  "preparing": [("served", "Mark served")],
                  "served": [("completed", "Complete")]}.get(order.status, [])
    if order.payment_status != "paid":
        next_steps = [step for step in next_steps if step[0] != "completed"]
    return render(request, "orders/detail.html", {"order": order, "next_steps": next_steps})


def _run(request, pk, action, success):
    get_object_or_404(Order, pk=pk)
    try:
        action()
    except services.OrderError as error:
        messages.error(request, str(error))
    else:
        messages.success(request, success)
    return redirect("order_detail", pk=pk)


@require_POST
@role_required(*STAFF)
def order_status(request, pk):
    return _run(request, pk, lambda: services.change_status(pk, request.POST.get("status")),
                "Status updated.")


@require_POST
@role_required(*CASHIERS)
def order_pay(request, pk):
    data = request.POST
    return _run(request, pk, lambda: services.pay_order(
        pk, request.user, data.get("method"), data.get("tendered"), data.get("reference")),
        "Payment recorded.")


@require_POST
@role_required(*STAFF)
def order_cancel(request, pk):
    return _run(request, pk, lambda: services.cancel_order(pk, request.user), "Order cancelled.")


@role_required(*STAFF)
def receipt(request, pk):
    order = get_object_or_404(Order.objects.select_related("customer", "table", "created_by"), pk=pk)
    return render(request, "orders/receipt.html", {"order": order, "payment": getattr(order, "payment", None)})
