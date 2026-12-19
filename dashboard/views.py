from datetime import timedelta

from django.db.models import F, Sum
from django.db.models.functions import TruncDate
from django.shortcuts import render
from django.utils import timezone

from core.permissions import MANAGERS, role_required
from customers.models import Customer
from inventory.models import Ingredient
from orders.models import Order
from products.models import Product
from reports.queries import paid_payments, product_rows, revenue


@role_required(*MANAGERS)
def dashboard(request):
    today = timezone.localdate()
    week_start = today - timedelta(days=6)
    by_day = {r["day"]: r["s"] for r in paid_payments(week_start, today)
              .annotate(day=TruncDate("paid_at")).values("day").annotate(s=Sum("amount")).order_by("day")}
    days = [week_start + timedelta(days=i) for i in range(7)]
    top = product_rows(today.replace(day=1), today)[:5]
    methods = paid_payments(today.replace(day=1), today).values("method").annotate(s=Sum("amount")).order_by("method")
    return render(request, "dashboard.html", {
        "total_sales": revenue(),
        "daily": revenue(today, today),
        "monthly": revenue(today.replace(day=1), today),
        "order_count": Order.objects.exclude(status="cancelled").count(),
        "customer_count": Customer.objects.count(),
        "product_count": Product.objects.filter(is_available=True).count(),
        "low_stock": Ingredient.objects.filter(quantity__lte=F("low_stock_level")),
        "recent": Order.objects.all()[:6],
        "charts": {
            "days": [d.strftime("%a %d") for d in days],
            "revenue": [float(by_day.get(d) or 0) for d in days],
            "products": [r[0] for r in top], "quantities": [r[1] for r in top],
            "methods": [m["method"].title() for m in methods],
            "amounts": [float(m["s"]) for m in methods],
        },
    })
