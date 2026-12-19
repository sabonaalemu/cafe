from django.urls import reverse, reverse_lazy

from core.crud import CreateBase, DeleteBase, ListBase, UpdateBase
from core.forms import BootstrapModelForm
from core.permissions import CASHIERS

from .models import Customer


class CustomerForm(BootstrapModelForm):
    class Meta:
        model = Customer
        fields = ["name", "phone", "email", "address"]


class CustomerList(ListBase):
    model = Customer
    title = "Customers"
    columns = (("Name", "name"), ("Phone", "phone"), ("Email", "email"), ("Address", "address"))
    search_fields = ("name", "phone", "email")
    add_url, edit_url, delete_url = "customer_add", "customer_edit", "customer_delete"

    def row_links(self, obj):
        return [("Order history", f"{reverse('order_list')}?customer={obj.pk}")]


class CustomerCreate(CreateBase):
    model = Customer
    form_class = CustomerForm
    title = "Register Customer"
    success_url = reverse_lazy("customer_list")


class CustomerUpdate(UpdateBase):
    model = Customer
    form_class = CustomerForm
    title = "Edit Customer"
    success_url = reverse_lazy("customer_list")


class CustomerDelete(DeleteBase):
    roles = CASHIERS
    model = Customer
    success_url = reverse_lazy("customer_list")
