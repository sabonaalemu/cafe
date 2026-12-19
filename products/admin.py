from django.contrib import admin

from inventory.models import RecipeItem

from .models import Product


class RecipeInline(admin.TabularInline):
    model = RecipeItem
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "is_available")
    list_filter = ("category", "is_available")
    search_fields = ("name",)
    inlines = [RecipeInline]
