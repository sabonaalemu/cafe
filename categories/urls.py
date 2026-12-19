from django.urls import path

from . import views

urlpatterns = [
    path("categories/", views.CategoryList.as_view(), name="category_list"),
    path("categories/add/", views.CategoryCreate.as_view(), name="category_add"),
    path("categories/<int:pk>/edit/", views.CategoryUpdate.as_view(), name="category_edit"),
    path("categories/<int:pk>/delete/", views.CategoryDelete.as_view(), name="category_delete"),
]
