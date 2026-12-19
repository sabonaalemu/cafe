from django.db import transaction
from django.db.models import F

from .models import Ingredient, StockMovement


@transaction.atomic
def move_stock(ingredient, kind, delta, user, note="", order=None):
    """Change stock by `delta` (signed) and record why."""
    Ingredient.objects.filter(pk=ingredient.pk).update(quantity=F("quantity") + delta)
    ingredient.refresh_from_db()
    return StockMovement.objects.create(
        ingredient=ingredient, kind=kind, quantity=delta, unit_cost=ingredient.purchase_price,
        note=note, order=order, created_by=user,
    )
