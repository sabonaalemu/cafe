from django.contrib import admin

from .models import Ingredient, RecipeItem, StockMovement, Supplier

admin.site.register(Supplier)
admin.site.register(RecipeItem)


@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = ("name", "quantity", "unit", "low_stock_level", "supplier")
    search_fields = ("name",)


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ("created_at", "ingredient", "kind", "quantity", "created_by")
    list_filter = ("kind",)

    def has_change_permission(self, request, obj=None):
        return False

    def has_add_permission(self, request):
        return False
