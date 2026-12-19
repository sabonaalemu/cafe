from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.password_validation import validate_password

from core.forms import BootstrapMixin, BootstrapModelForm

from .models import User


class LoginForm(BootstrapMixin, AuthenticationForm):
    pass


class UserForm(BootstrapModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput, required=False, strip=False,
        help_text="Leave blank to keep the current password.",
    )

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email", "role", "is_active"]

    def clean(self):
        data = super().clean()
        password = data.get("password")
        if password:
            try:
                validate_password(password, self.instance)
            except forms.ValidationError as error:
                self.add_error("password", error)
        elif not self.instance.pk:
            self.add_error("password", "A password is required for a new user.")
        return data

    def save(self, commit=True):
        user = super().save(commit=False)
        if self.cleaned_data.get("password"):
            user.set_password(self.cleaned_data["password"])  # stored hashed
        if commit:
            user.save()
        return user
