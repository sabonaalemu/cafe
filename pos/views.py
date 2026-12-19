import json

from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from categories.models import Category
from core.models import CafeSettings
from core.permissions import STAFF, role_required
from customers.models import Customer
from orders import services
from orders.models import Order
from products.models import Product
from tables.models import CafeTable


@ensure_csrf_cookie
@role_required(*STAFF)
def pos(request):
    cafe = CafeSettings.load()
    order = None
    if request.GET.get("order", "").isdecimal():
        order = get_object_or_404(Order, pk=request.GET["order"])
        if not order.is_editable:
            order = None
    products = [{
        "id": p.pk, "name": p.name, "price": str(p.price), "category": p.category_id,
        "image": p.image.url if p.image else "",
    } for p in Product.objects.filter(is_available=True)]
    initial = {"orderId": None, "items": [], "tableId": request.GET.get("table", ""),
               "customerId": "", "discount": "0", "notes": "",
               "orderType": "dine_in" if request.GET.get("table") else "takeaway"}
    if order:
        initial.update(
            orderId=order.pk, orderType=order.order_type, tableId=order.table_id or "",
            customerId=order.customer_id or "", discount=str(order.discount_percent), notes=order.notes,
            items=[{"id": i.product_id, "name": i.name, "price": str(i.unit_price), "qty": i.quantity}
                   for i in order.items.all()])
    return render(request, "pos/pos.html", {
        "order": order,
        "categories": Category.objects.all(),
        "tables": CafeTable.objects.all(),
        "customers": Customer.objects.all(),
        "pos_data": {
            "products": products, "initial": initial,
            "taxPercent": str(order.tax_percent if order else cafe.tax_percent),
            "currency": cafe.currency, "checkoutUrl": reverse("pos_checkout"),
        },
    })


@require_POST
@role_required(*STAFF)
def checkout(request):
    try:
        data = json.loads(request.body)
        if not isinstance(data, dict):
            raise ValueError
    except ValueError:
        return JsonResponse({"error": "Invalid request."}, status=400)
    try:
        with transaction.atomic():  # order and payment succeed or fail together
            order_id = data.get("orderId")
            order = services.save_order(
                request.user, data.get("items"),
                order_id=int(order_id) if str(order_id).isdecimal() else None,
                order_type=data.get("orderType"), table_id=data.get("tableId"),
                customer_id=data.get("customerId"), discount_percent=data.get("discount"),
                notes=data.get("notes"))
            if data.get("action") == "pay":
                services.pay_order(order.pk, request.user, data.get("method"),
                                   data.get("tendered"), data.get("reference"))
    except services.OrderError as error:
        return JsonResponse({"error": str(error)}, status=400)
    url = reverse("receipt" if data.get("action") == "pay" else "order_detail", args=[order.pk])
    return JsonResponse({"orderId": order.pk, "redirect": url})
