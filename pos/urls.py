from django.urls import path

from . import views

urlpatterns = [
    path("pos/", views.pos, name="pos"),
    path("pos/checkout/", views.checkout, name="pos_checkout"),
]
