from django.contrib import messages
from django.contrib.auth.views import LoginView, PasswordChangeView
from django.core.exceptions import PermissionDenied
from django.urls import reverse_lazy

from core.crud import CreateBase, DeleteBase, ListBase, UpdateBase

from .forms import LoginForm, UserForm
from .models import User


class Login(LoginView):
    template_name = "login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True


class ChangePassword(PasswordChangeView):
    template_name = "crud/form.html"
    success_url = reverse_lazy("home")
    extra_context = {"title": "Change Password"}

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        for field in form.fields.values():
            field.widget.attrs["class"] = "form-control"
        return form

    def form_valid(self, form):
        messages.success(self.request, "Password changed.")
        return super().form_valid(form)


class UserList(ListBase):
    roles = ()
    model = User
    ordering = ["username"]
    title = "User Accounts"
    columns = (("Username", "username"), ("Name", lambda u: u.get_full_name()),
               ("Role", "role"), ("Active", "is_active"))
    search_fields = ("username", "first_name", "last_name")
    add_url, edit_url, delete_url = "user_add", "user_edit", "user_delete"


class ProtectSuperuser:
    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        if obj.is_superuser and not self.request.user.is_superuser:
            raise PermissionDenied
        return obj


class UserCreate(CreateBase):
    roles = ()
    model = User
    form_class = UserForm
    title = "Add User"
    success_url = reverse_lazy("user_list")


class UserUpdate(ProtectSuperuser, UpdateBase):
    roles = ()
    model = User
    form_class = UserForm
    title = "Edit User"
    success_url = reverse_lazy("user_list")

    def form_valid(self, form):
        if form.instance.pk == self.request.user.pk and (
            not form.instance.is_active or form.instance.effective_role != "admin"
        ):
            form.add_error(None, "You cannot remove your own admin access.")
            return self.form_invalid(form)
        return super().form_valid(form)


class UserDelete(ProtectSuperuser, DeleteBase):
    roles = ()
    model = User
    success_url = reverse_lazy("user_list")

    def form_valid(self, form):
        if self.object.pk == self.request.user.pk:
            raise PermissionDenied
        return super().form_valid(form)
