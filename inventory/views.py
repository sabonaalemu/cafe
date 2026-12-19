from django.contrib import messages
from django.db.models import F
from django.shortcuts import redirect
from django.urls import reverse, reverse_lazy
from django.utils import timezone

from core.crud import CreateBase, DeleteBase, ListBase, UpdateBase
from core.forms import BootstrapModelForm
from core.permissions import MANAGERS

from .models import Ingredient, RecipeItem, StockMovement, Supplier
from .services import move_stock


class SupplierForm(BootstrapModelForm):
    class Meta:
        model = Supplier
        fields = "__all__"


class IngredientForm(BootstrapModelForm):
    class Meta:
        model = Ingredient
        # quantity changes only through stock updates, so history stays complete
        fields = ["name", "unit", "low_stock_level", "purchase_price", "supplier"]


class StockForm(BootstrapModelForm):
    class Meta:
        model = StockMovement
        fields = ["ingredient", "kind", "quantity", "note"]
        help_texts = {"quantity": "Enter a positive number. A correction may be negative."}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["kind"].choices = [c for c in StockMovement.Kind.choices if c[0] != "return"]

    def clean(self):
        data = super().clean()
        qty, kind, item = data.get("quantity"), data.get("kind"), data.get("ingredient")
        if qty is None or not kind or not item:
            return data
        if qty == 0 or (qty < 0 and kind != "adjustment"):
            self.add_error("quantity", "Enter a quantity greater than zero.")
            return data
        delta = -qty if kind in ("usage", "waste") else qty
        if item.quantity + delta < 0:
            self.add_error("quantity", f"Only {item.quantity} {item.unit} in stock.")
        data["delta"] = delta
        return data


class RecipeForm(BootstrapModelForm):
    class Meta:
        model = RecipeItem
        fields = ["product", "ingredient", "quantity"]


class IngredientList(ListBase):
    roles = MANAGERS
    model = Ingredient
    title = "Ingredients & Stock"
    columns = (("Name", "name"), ("In stock", lambda i: f"{i.quantity} {i.unit}"),
               ("Low level", "low_stock_level"), ("Price", "purchase_price"),
               ("Supplier", "supplier"), ("Alert", lambda i: "LOW STOCK" if i.is_low else "OK"))
    search_fields = ("name", "supplier__name")
    add_url, edit_url, delete_url = "ingredient_add", "ingredient_edit", "ingredient_delete"

    def get_queryset(self):
        qs = super().get_queryset().select_related("supplier")
        if self.request.GET.get("low"):
            qs = qs.filter(quantity__lte=F("low_stock_level"))
        return qs

    def row_links(self, obj):
        return [("Update stock", f"{reverse('stock_add')}?ingredient={obj.pk}")]


class IngredientCreate(CreateBase):
    roles = MANAGERS
    model = Ingredient
    form_class = IngredientForm
    title = "Add Ingredient"
    success_url = reverse_lazy("ingredient_list")


class IngredientUpdate(UpdateBase):
    roles = MANAGERS
    model = Ingredient
    form_class = IngredientForm
    title = "Edit Ingredient"
    success_url = reverse_lazy("ingredient_list")


class IngredientDelete(DeleteBase):
    roles = MANAGERS
    model = Ingredient
    success_url = reverse_lazy("ingredient_list")


class SupplierList(ListBase):
    roles = MANAGERS
    model = Supplier
    title = "Suppliers"
    columns = (("Name", "name"), ("Contact", "contact_person"), ("Phone", "phone"), ("Email", "email"))
    search_fields = ("name", "contact_person", "phone")
    add_url, edit_url, delete_url = "supplier_add", "supplier_edit", "supplier_delete"


class SupplierCreate(CreateBase):
    roles = MANAGERS
    model = Supplier
    form_class = SupplierForm
    title = "Add Supplier"
    success_url = reverse_lazy("supplier_list")


class SupplierUpdate(UpdateBase):
    roles = MANAGERS
    model = Supplier
    form_class = SupplierForm
    title = "Edit Supplier"
    success_url = reverse_lazy("supplier_list")


class SupplierDelete(DeleteBase):
    roles = MANAGERS
    model = Supplier
    success_url = reverse_lazy("supplier_list")


class StockList(ListBase):
    roles = MANAGERS
    model = StockMovement
    title = "Stock Usage History"
    columns = (("Date", lambda m: timezone.localtime(m.created_at).strftime("%d %b %Y %H:%M")),
               ("Ingredient", "ingredient"), ("Type", "kind"), ("Change", "quantity"),
               ("Note", "note"), ("By", "created_by"))
    search_fields = ("ingredient__name", "note")
    add_url = "stock_add"

    def get_queryset(self):
        return super().get_queryset().select_related("ingredient", "created_by")


class StockCreate(CreateBase):
    roles = MANAGERS
    model = StockMovement
    form_class = StockForm
    title = "Update Stock"

    def get_initial(self):
        return {"ingredient": self.request.GET.get("ingredient"), "kind": "purchase"}

    def form_valid(self, form):
        data = form.cleaned_data
        move_stock(data["ingredient"], data["kind"], data["delta"], self.request.user, data["note"])
        messages.success(self.request, "Stock updated.")
        return redirect("ingredient_list")


class RecipeList(ListBase):
    roles = MANAGERS
    model = RecipeItem
    ordering = ["product__name", "ingredient__name"]
    title = "Recipes (stock used per product)"
    columns = (("Product", "product"), ("Ingredient", "ingredient"), ("Quantity", "quantity"))
    search_fields = ("product__name", "ingredient__name")
    add_url, edit_url, delete_url = "recipe_add", "recipe_edit", "recipe_delete"


class RecipeCreate(CreateBase):
    roles = MANAGERS
    model = RecipeItem
    form_class = RecipeForm
    title = "Add Recipe Item"
    success_url = reverse_lazy("recipe_list")


class RecipeUpdate(UpdateBase):
    roles = MANAGERS
    model = RecipeItem
    form_class = RecipeForm
    title = "Edit Recipe Item"
    success_url = reverse_lazy("recipe_list")


class RecipeDelete(DeleteBase):
    roles = MANAGERS
    model = RecipeItem
    success_url = reverse_lazy("recipe_list")
