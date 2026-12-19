from django.urls import path

from . import views

urlpatterns = [
    path("products/", views.ProductList.as_view(), name="product_list"),
    path("products/add/", views.ProductCreate.as_view(), name="product_add"),
    path("products/<int:pk>/edit/", views.ProductUpdate.as_view(), name="product_edit"),
    path("products/<int:pk>/delete/", views.ProductDelete.as_view(), name="product_delete"),
]
