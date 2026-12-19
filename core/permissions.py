"""Role based access control. Admins (and superusers) can always enter."""
from functools import wraps

from django.contrib.auth.mixins import AccessMixin
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied

MANAGERS = ("manager",)
CASHIERS = ("manager", "cashier")
STAFF = ("manager", "cashier", "waiter")


def has_role(user, roles):
    return user.is_authenticated and (user.effective_role == "admin" or user.effective_role in roles)


class RoleRequiredMixin(AccessMixin):
    roles = STAFF

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not has_role(request.user, self.roles):
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)


def role_required(*roles):
    def decorator(view):
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            if not has_role(request.user, roles):
                raise PermissionDenied
            return view(request, *args, **kwargs)

        return wrapper

    return decorator
