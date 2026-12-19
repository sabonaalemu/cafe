from django.db.models import Count
from django.urls import reverse, reverse_lazy

from core.crud import CreateBase, DeleteBase, ListBase, UpdateBase
from core.forms import BootstrapModelForm
from core.permissions import MANAGERS

from .models import Category


class CategoryForm(BootstrapModelForm):
    class Meta:
        model = Category
        fields = ["name", "description"]


class CategoryList(ListBase):
    roles = MANAGERS
    model = Category
    title = "Categories"
    columns = (("Name", "name"), ("Description", "description"), ("Products", "product_count"))
    search_fields = ("name",)
    add_url, edit_url, delete_url = "category_add", "category_edit", "category_delete"

    def get_queryset(self):
        return super().get_queryset().annotate(product_count=Count("products")).order_by("name")

    def row_links(self, obj):
        return [("View products", f"{reverse('product_list')}?category={obj.pk}")]


class CategoryCreate(CreateBase):
    roles = MANAGERS
    model = Category
    form_class = CategoryForm
    title = "Add Category"
    success_url = reverse_lazy("category_list")


class CategoryUpdate(UpdateBase):
    roles = MANAGERS
    model = Category
    form_class = CategoryForm
    title = "Edit Category"
    success_url = reverse_lazy("category_list")


class CategoryDelete(DeleteBase):
    roles = MANAGERS
    model = Category
    success_url = reverse_lazy("category_list")
