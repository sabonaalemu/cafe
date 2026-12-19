from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [path("admin/", admin.site.urls)] + [
    path("", include(f"{app}.urls"))
    for app in (
        "core", "accounts", "dashboard", "categories", "products", "customers",
        "tables", "orders", "pos", "inventory", "employees", "reports",
    )
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
