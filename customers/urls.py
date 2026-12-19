from django.urls import path

from . import views

urlpatterns = [
    path("customers/", views.CustomerList.as_view(), name="customer_list"),
    path("customers/add/", views.CustomerCreate.as_view(), name="customer_add"),
    path("customers/<int:pk>/edit/", views.CustomerUpdate.as_view(), name="customer_edit"),
    path("customers/<int:pk>/delete/", views.CustomerDelete.as_view(), name="customer_delete"),
]
