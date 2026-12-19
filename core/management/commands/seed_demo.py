"""Load sample data:  python manage.py seed_demo  (demo passwords, never use in production)."""
import random
from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from categories.models import Category
from core.models import CafeSettings
from customers.models import Customer
from employees.models import Employee
from inventory.models import Ingredient, RecipeItem, Supplier
from orders import services
from orders.models import Order, Payment
from products.models import Product
from reports.models import Expense
from tables.models import CafeTable

PASSWORD = "Cafe@12345"
MENU = {
    "Hot Drinks": [("Macchiato", 45), ("Buna (Coffee)", 30), ("Cappuccino", 60), ("Tea", 20)],
    "Cold Drinks": [("Iced Latte", 80), ("Avocado Juice", 110), ("Mango Juice", 100)],
    "Food": [("Chechebsa", 150), ("Club Sandwich", 220), ("Egg Firfir", 140)],
    "Bakery": [("Croissant", 70), ("Chocolate Cake", 120)],
}


class Command(BaseCommand):
    help = "Create demo users, menu, stock and two weeks of orders."

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("Demo data uses public passwords and is disabled when DJANGO_DEBUG=0.")
        if Product.objects.exists():
            self.stdout.write("Data already exists, nothing to do.")
            return
        cafe = CafeSettings.load()
        cafe.name, cafe.address, cafe.phone = "Sunrise Cafe", "Bole Road, Addis Ababa", "+251 900 000 000"
        cafe.save()

        users = {}
        for role in ("admin", "manager", "cashier", "waiter"):
            user, created = User.objects.get_or_create(username=role, defaults={"role": role})
            if created:
                user.set_password(PASSWORD)
                user.is_staff = user.is_superuser = role == "admin"
                user.save()
            users[role] = user

        for category_name, items in MENU.items():
            category = Category.objects.create(name=category_name)
            for name, price in items:
                Product.objects.create(name=name, category=category, price=Decimal(price))

        supplier = Supplier.objects.create(name="Local Supplier", phone="+251 911 000 000")
        stock = {}
        for name, unit, qty, low, price in [
            ("Coffee beans", "kg", 20, 3, 600), ("Milk", "l", 50, 10, 80),
            ("Sugar", "kg", 4, 5, 110), ("Bread", "pcs", 400, 20, 15),
        ]:
            stock[name] = Ingredient.objects.create(
                name=name, unit=unit, quantity=qty, low_stock_level=low,
                purchase_price=price, supplier=supplier)
        for product, ingredient, qty in [
            ("Macchiato", "Coffee beans", "0.012"), ("Macchiato", "Milk", "0.060"),
            ("Buna (Coffee)", "Coffee beans", "0.010"), ("Cappuccino", "Coffee beans", "0.012"),
            ("Cappuccino", "Milk", "0.150"), ("Club Sandwich", "Bread", "3"),
        ]:
            RecipeItem.objects.create(product=Product.objects.get(name=product),
                                      ingredient=stock[ingredient], quantity=Decimal(qty))

        for number in range(1, 9):
            CafeTable.objects.create(number=number, seats=2 if number <= 2 else 4)
        customers = [Customer.objects.create(name=n, phone=p) for n, p in [
            ("Abebe Kebede", "0911000001"), ("Sara Tesfaye", "0911000002"), ("Daniel Alemu", "0911000003")]]
        for role, position, salary in [("manager", "Manager", 15000), ("cashier", "Cashier", 8000),
                                       ("waiter", "Waiter", 6000)]:
            Employee.objects.create(full_name=f"Demo {position}", user=users[role], position=position,
                                    phone="0900000000", salary=salary)

        random.seed(1)
        products = list(Product.objects.all())
        now = timezone.now()
        for days_ago in range(14, -1, -1):
            for _ in range(random.randint(3, 7)):
                items = [{"id": p.pk, "qty": random.randint(1, 3)} for p in random.sample(products, 2)]
                order = services.save_order(users["cashier"], items,
                                            customer_id=random.choice(customers).pk)
                services.pay_order(order.pk, users["cashier"], random.choice(["cash", "card"]), order.total)
                when = now - timedelta(days=days_ago)
                Order.objects.filter(pk=order.pk).update(created_at=when, status="completed")
                Payment.objects.filter(order=order).update(paid_at=when)
        Expense.objects.create(category="utilities", description="Electricity", amount=1200)
        self.stdout.write(self.style.SUCCESS(f"Demo data ready. Users: admin, manager, cashier, waiter / {PASSWORD}"))
