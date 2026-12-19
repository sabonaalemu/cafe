import json
from datetime import timedelta
from decimal import Decimal

from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from categories.models import Category
from core.models import CafeSettings
from inventory.models import Ingredient, RecipeItem
from orders import services
from orders.models import Order
from products.models import Product
from reports.queries import profit_rows, revenue
from tables.models import CafeTable, Reservation


class Base(TestCase):
    def setUp(self):
        self.users = {r: User.objects.create_user(r, password="Str0ng-pass!", role=r)
                      for r in ("admin", "manager", "cashier", "waiter")}
        cafe = CafeSettings.load()
        cafe.tax_percent = Decimal("15")
        cafe.save()
        category = Category.objects.create(name="Drinks")
        self.coffee = Product.objects.create(name="Coffee", category=category, price=Decimal("50"))
        self.beans = Ingredient.objects.create(name="Beans", unit="kg", quantity=1, purchase_price=500)
        RecipeItem.objects.create(product=self.coffee, ingredient=self.beans, quantity=Decimal("0.010"))

    def new_order(self, qty=2, user="cashier", **kwargs):
        return services.save_order(self.users[user], [{"id": self.coffee.pk, "qty": qty}], **kwargs)


class OrderRuleTests(Base):
    def test_totals_discount_then_tax(self):
        order = self.new_order(discount_percent="10")
        self.assertEqual(order.subtotal, Decimal("100.00"))
        self.assertEqual(order.discount_amount, Decimal("10.00"))
        self.assertEqual(order.tax_amount, Decimal("13.50"))
        self.assertEqual(order.total, Decimal("103.50"))

    def test_waiter_cannot_discount_or_pay(self):
        order = self.new_order(user="waiter", discount_percent="50")
        self.assertEqual(order.discount_amount, Decimal("0.00"))
        with self.assertRaises(services.OrderError):
            services.pay_order(order.pk, self.users["waiter"], "card")

    def test_cash_payment_change_and_stock(self):
        order = self.new_order()
        payment = services.pay_order(order.pk, self.users["cashier"], "cash", "200")
        self.assertEqual(payment.change, Decimal("85.00"))
        self.beans.refresh_from_db()
        self.assertEqual(self.beans.quantity, Decimal("0.980"))
        with self.assertRaises(services.OrderError):
            services.pay_order(order.pk, self.users["cashier"], "card")

    def test_short_cash_rejected(self):
        order = self.new_order()
        for amount in ("1", "abc", "NaN", "-5"):
            with self.assertRaises(services.OrderError):
                services.pay_order(order.pk, self.users["cashier"], "cash", amount)

    def test_refund_needs_manager_and_returns_stock(self):
        order = self.new_order()
        services.pay_order(order.pk, self.users["cashier"], "card")
        with self.assertRaises(services.OrderError):
            services.cancel_order(order.pk, self.users["cashier"])
        services.cancel_order(order.pk, self.users["manager"])
        self.beans.refresh_from_db()
        self.assertEqual(self.beans.quantity, Decimal("1.000"))
        self.assertEqual(revenue(), Decimal("0.00"))

    def test_profit_report(self):
        order = self.new_order()
        services.pay_order(order.pk, self.users["cashier"], "card")
        today = timezone.localdate()
        rows = dict(profit_rows(today, today))
        self.assertEqual(rows["Sales (excluding tax)"], Decimal("100.00"))
        self.assertEqual(rows["Cost of ingredients used"], Decimal("10.00"))
        self.assertEqual(rows["Net profit"], Decimal("90.00"))

    def test_dine_in_needs_table(self):
        with self.assertRaises(services.OrderError):
            self.new_order(order_type="dine_in")

    def test_overlapping_reservation_rejected(self):
        table = CafeTable.objects.create(number=1, seats=4)
        start = timezone.now() + timedelta(days=1)
        Reservation.objects.create(table=table, customer_name="A", phone="0911", reserved_for=start)
        clash = Reservation(table=table, customer_name="B", phone="0922",
                            reserved_for=start + timedelta(minutes=30))
        with self.assertRaises(Exception):
            clash.full_clean()


class WebTests(Base):
    def test_login_required_and_roles(self):
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 302)
        self.client.force_login(self.users["waiter"])
        for name in ("dashboard", "product_list", "reports", "user_list", "settings"):
            self.assertEqual(self.client.get(reverse(name)).status_code, 403, name)
        self.assertEqual(self.client.get(reverse("pos")).status_code, 200)

    def test_every_page_renders_for_admin(self):
        self.client.force_login(self.users["admin"])
        names = """dashboard pos order_list table_list table_add reservation_list reservation_add
            customer_list customer_add product_list product_add category_list category_add
            ingredient_list ingredient_add recipe_list recipe_add stock_list stock_add supplier_list
            supplier_add employee_list employee_add attendance_list attendance_add expense_list
            expense_add reports user_list user_add settings password_change""".split()
        for name in names:
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)

    def test_pos_checkout_receipt_and_exports(self):
        self.client.force_login(self.users["cashier"])
        body = {"action": "pay", "method": "cash", "tendered": "500", "orderType": "takeaway",
                "items": [{"id": self.coffee.pk, "qty": 1}]}
        response = self.client.post(reverse("pos_checkout"), json.dumps(body), content_type="application/json")
        self.assertEqual(response.status_code, 200)
        self.assertContains(self.client.get(response.json()["redirect"]), "PAID")
        self.client.force_login(self.users["manager"])
        for kind in ("sales", "products", "profit"):
            for export in ("", "xlsx", "pdf"):
                url = reverse("report", args=[kind]) + f"?export={export}"
                self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_failed_payment_leaves_no_order(self):
        self.client.force_login(self.users["cashier"])
        body = {"action": "pay", "method": "cash", "tendered": "1", "orderType": "takeaway",
                "items": [{"id": self.coffee.pk, "qty": 1}]}
        response = self.client.post(reverse("pos_checkout"), json.dumps(body), content_type="application/json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Order.objects.count(), 0)


class SeedTests(TestCase):
    @override_settings(DEBUG=True)
    def test_seed_runs(self):
        call_command("seed_demo", verbosity=0)
        self.assertGreater(Order.objects.count(), 30)
