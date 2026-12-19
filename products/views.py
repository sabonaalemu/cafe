from django.urls import reverse_lazy

from categories.models import Category
from core.crud import CreateBase, DeleteBase, ListBase, UpdateBase
from core.forms import BootstrapModelForm
from core.permissions import MANAGERS

from .models import Product


class ProductForm(BootstrapModelForm):
    class Meta:
        model = Product
        fields = ["name", "category", "price", "description", "image", "is_available"]


class ProductList(ListBase):
    roles = MANAGERS
    model = Product
    template_name = "products/list.html"
    search_fields = ("name", "description", "category__name")
    add_url = "product_add"

    def get_queryset(self):
        qs = super().get_queryset().select_related("category")
        category = self.request.GET.get("category", "")
        if category.isdigit():
            qs = qs.filter(category_id=category)
        available = self.request.GET.get("available", "")
        if available in ("1", "0"):
            qs = qs.filter(is_available=available == "1")
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(categories=Category.objects.all(),
                       category=self.request.GET.get("category", ""),
                       available=self.request.GET.get("available", ""))
        return context


class ProductCreate(CreateBase):
    roles = MANAGERS
    model = Product
    form_class = ProductForm
    title = "Add Product"
    success_url = reverse_lazy("product_list")


class ProductUpdate(UpdateBase):
    roles = MANAGERS
    model = Product
    form_class = ProductForm
    title = "Edit Product"
    success_url = reverse_lazy("product_list")


class ProductDelete(DeleteBase):
    roles = MANAGERS
    model = Product
    success_url = reverse_lazy("product_list")
