from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.urls import reverse_lazy

from .crud import UpdateBase
from .forms import CafeSettingsForm
from .models import CafeSettings


@login_required
def home(request):
    return redirect({"cashier": "pos", "waiter": "table_list"}.get(request.user.effective_role, "dashboard"))


class SettingsView(UpdateBase):
    roles = ()  # admin only
    title = "System Settings"
    form_class = CafeSettingsForm
    success_url = reverse_lazy("settings")

    def get_object(self, queryset=None):
        return CafeSettings.load()
