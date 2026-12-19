from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("settings/", views.SettingsView.as_view(), name="settings"),
]
