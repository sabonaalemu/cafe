from datetime import timedelta
from decimal import Decimal

from django.db.models import Count, DecimalField, F, Sum
from django.utils import timezone

from inventory.models import StockMovement
from orders.models import OrderItem, Payment

from .models import Expense

ZERO = Decimal("0.00")
DECIMAL = DecimalField(max_digits=14, decimal_places=2)


def period_range(period):
    today = timezone.localdate()
    if period == "weekly":
        return today - timedelta(days=today.weekday()), today
    if period == "monthly":
        return today.replace(day=1), today
    return today, today


def paid_payments(start=None, end=None):
    qs = Payment.objects.filter(order__payment_status="paid")
    if start:
        qs = qs.filter(paid_at__date__gte=start)
    if end:
        qs = qs.filter(paid_at__date__lte=end)
    return qs


def revenue(start=None, end=None):
    return paid_payments(start, end).aggregate(s=Sum("amount"))["s"] or ZERO


def sales_rows(start, end):
    payments = paid_payments(start, end).select_related("order", "received_by").order_by("paid_at")
    return [[f"#{p.order_id}", timezone.localtime(p.paid_at).strftime("%Y-%m-%d %H:%M"),
             p.get_method_display(), str(p.received_by or "-"), p.order.subtotal,
             p.order.discount_amount, p.order.tax_amount, p.order.total] for p in payments]


def product_rows(start, end):
    """Quantity and gross value (before discount and tax) per product."""
    items = OrderItem.objects.filter(order__in=paid_payments(start, end).values("order_id"))
    data = (items.values("name").annotate(
        qty=Sum("quantity"),
        value=Sum(F("unit_price") * F("quantity"), output_field=DECIMAL),
        orders=Count("order", distinct=True)).order_by("-qty", "name"))
    return [[r["name"], r["qty"], r["orders"], r["value"]] for r in data]


def profit_rows(start, end):
    payments = paid_payments(start, end)
    totals = payments.aggregate(total=Sum("amount"), tax=Sum("order__tax_amount"))
    sales = (totals["total"] or ZERO) - (totals["tax"] or ZERO)
    used = StockMovement.objects.filter(kind="usage", order__in=payments.values("order_id"))
    cost = -(used.aggregate(s=Sum(F("quantity") * F("unit_cost"), output_field=DECIMAL))["s"] or ZERO)
    cost = Decimal(cost).quantize(ZERO)
    expenses = Expense.objects.filter(date__gte=start, date__lte=end)
    spent = expenses.aggregate(s=Sum("amount"))["s"] or ZERO
    rows = [["Sales (excluding tax)", sales], ["Cost of ingredients used", cost],
            ["Gross profit", sales - cost]]
    rows += [[f"Expense {e.date}: {e.description}", e.amount] for e in expenses.order_by("date")]
    rows += [["Total expenses", spent], ["Net profit", sales - cost - spent]]
    return rows


REPORTS = {
    "sales": ("Sales Report", ["Order", "Paid at", "Method", "Cashier", "Subtotal", "Discount", "Tax", "Total"],
              sales_rows),
    "products": ("Product Sales Report", ["Product", "Quantity", "Orders", "Gross value"], product_rows),
    "profit": ("Profit and Expense Report", ["Item", "Amount"], profit_rows),
}
