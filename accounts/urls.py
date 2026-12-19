from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views

urlpatterns = [
    path("login/", views.Login.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("password/", views.ChangePassword.as_view(), name="password_change"),
    path("users/", views.UserList.as_view(), name="user_list"),
    path("users/add/", views.UserCreate.as_view(), name="user_add"),
    path("users/<int:pk>/edit/", views.UserUpdate.as_view(), name="user_edit"),
    path("users/<int:pk>/delete/", views.UserDelete.as_view(), name="user_delete"),
]
