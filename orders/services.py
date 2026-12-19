"""All order business rules live here so the web views and tests share them."""
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from django.db import transaction

from core.models import CafeSettings
from customers.models import Customer
from inventory.services import move_stock
from products.models import Product
from tables.models import CafeTable

from .models import Order, OrderItem, Payment


class OrderError(Exception):
    pass


def money(value):
    return Decimal(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def to_decimal(value, label):
    try:
        number = Decimal(str(value if value not in (None, "") else 0))
    except InvalidOperation:
        raise OrderError(f"{label} must be a number.")
    if not number.is_finite() or number < 0 or number > Decimal("1000000000"):
        raise OrderError(f"{label} is out of range.")
    return number


def calculate(subtotal, discount_percent, tax_percent):
    """Tax is charged on the price after discount."""
    subtotal = money(subtotal)
    discount = money(subtotal * discount_percent / 100)
    tax = money((subtotal - discount) * tax_percent / 100)
    return subtotal, discount, tax, subtotal - discount + tax


def _lookup(model, value, label):
    if not value:
        return None
    try:
        return model.objects.get(pk=int(value))
    except (ValueError, TypeError, model.DoesNotExist):
        raise OrderError(f"Selected {label} does not exist.")


def _parse_items(items):
    if not isinstance(items, list) or not items:
        raise OrderError("Add at least one product.")
    wanted = {}
    for row in items:
        try:
            product_id, qty = int(row["id"]), int(row["qty"])
        except (KeyError, TypeError, ValueError):
            raise OrderError("Invalid cart item.")
        if qty < 1:
            raise OrderError("Quantity must be at least 1.")
        wanted[product_id] = wanted.get(product_id, 0) + qty
        if wanted[product_id] > 999:
            raise OrderError("Quantity is too large.")
    return wanted


@transaction.atomic
def save_order(user, items, order_id=None, order_type="takeaway", table_id=None,
               customer_id=None, discount_percent=0, notes=""):
    """Create an order, or replace the lines of an unpaid one. Prices come from the database."""
    wanted = _parse_items(items)
    if order_id:
        order = Order.objects.select_for_update().filter(pk=order_id).first()
        if not order or not order.is_editable:
            raise OrderError("This order can no longer be changed.")
    else:
        order = Order(created_by=user, tax_percent=CafeSettings.load().tax_percent)

    if order_type not in Order.Type.values:
        raise OrderError("Invalid order type.")
    order.order_type = order_type
    order.table = _lookup(CafeTable, table_id, "table") if order_type == "dine_in" else None
    if order_type == "dine_in" and not order.table:
        raise OrderError("Choose a table for a dine-in order.")
    order.customer = _lookup(Customer, customer_id, "customer")
    if user.can_take_payment:  # waiters cannot change discounts
        discount = to_decimal(discount_percent, "Discount")
        if discount > 100:
            raise OrderError("Discount cannot exceed 100%.")
        order.discount_percent = money(discount)
    order.notes = str(notes or "")[:200]

    old_lines = {line.product_id: line for line in order.items.all()} if order.pk else {}
    products = Product.objects.in_bulk(list(wanted))
    lines, subtotal = [], Decimal("0")
    for product_id, qty in wanted.items():
        product, old = products.get(product_id), old_lines.get(product_id)
        if not product or (not product.is_available and (not old or qty > old.quantity)):
            raise OrderError(f"{product.name if product else 'A product'} is not available.")
        price = old.unit_price if old else product.price
        lines.append(OrderItem(product=product, name=product.name, unit_price=price, quantity=qty))
        subtotal += price * qty

    order.subtotal, order.discount_amount, order.tax_amount, order.total = calculate(
        subtotal, Decimal(order.discount_percent), order.tax_percent)
    order.save()
    order.items.all().delete()
    for line in lines:
        line.order = order
    OrderItem.objects.bulk_create(lines)
    return order


@transaction.atomic
def pay_order(order_id, user, method, tendered=0, reference=""):
    if not user.can_take_payment:
        raise OrderError("You are not allowed to take payments.")
    order = Order.objects.select_for_update().get(pk=order_id)
    if order.payment_status != Order.Payment.UNPAID or order.status == Order.Status.CANCELLED:
        raise OrderError("This order cannot be paid.")
    if method not in Payment.Method.values:
        raise OrderError("Choose cash or card.")
    if method == "cash":
        tendered = money(to_decimal(tendered, "Cash received"))
        if tendered < order.total:
            raise OrderError("Cash received is less than the total.")
    else:
        tendered = order.total
    payment = Payment.objects.create(
        order=order, method=method, amount=order.total, tendered=tendered,
        change=tendered - order.total, reference=str(reference or "")[:50], received_by=user)
    order.payment_status = Order.Payment.PAID
    if order.status == Order.Status.SERVED:
        order.status = Order.Status.COMPLETED
    order.save(update_fields=["payment_status", "status"])
    for line in order.items.select_related("product"):
        for part in line.product.recipe.select_related("ingredient"):
            # a sale is never blocked by stock count errors; stock may go negative and is flagged low
            move_stock(part.ingredient, "usage", -part.quantity * line.quantity, user,
                       f"Order #{order.pk}", order)
    return payment


@transaction.atomic
def change_status(order_id, status):
    order = Order.objects.select_for_update().get(pk=order_id)
    allowed = {"pending": ["preparing", "served"], "preparing": ["served"], "served": ["completed"]}
    if status not in allowed.get(order.status, []):
        raise OrderError("That status change is not allowed.")
    if status == "completed" and order.payment_status != Order.Payment.PAID:
        raise OrderError("Take payment before completing the order.")
    if status == "served" and order.payment_status == Order.Payment.PAID:
        status = "completed"
    order.status = status
    order.save(update_fields=["status"])
    return order


@transaction.atomic
def cancel_order(order_id, user):
    order = Order.objects.select_for_update().get(pk=order_id)
    if order.status == Order.Status.CANCELLED:
        raise OrderError("Order is already cancelled.")
    if order.payment_status == Order.Payment.PAID:
        if not user.is_manager_up:
            raise OrderError("Only a manager can cancel and refund a paid order.")
        order.payment_status = Order.Payment.REFUNDED
        for used in order.stockmovement_set.filter(kind="usage").select_related("ingredient"):
            move_stock(used.ingredient, "return", -used.quantity, user, f"Refund #{order.pk}", order)
    elif order.status == Order.Status.COMPLETED:
        raise OrderError("A completed order cannot be cancelled.")
    order.status = Order.Status.CANCELLED
    order.save(update_fields=["status", "payment_status"])
    return order
