from django.urls import path

from . import views

urlpatterns = [
    path("tables/", views.TableBoard.as_view(), name="table_list"),
    path("tables/add/", views.TableCreate.as_view(), name="table_add"),
    path("tables/<int:pk>/edit/", views.TableUpdate.as_view(), name="table_edit"),
    path("tables/<int:pk>/delete/", views.TableDelete.as_view(), name="table_delete"),
    path("reservations/", views.ReservationList.as_view(), name="reservation_list"),
    path("reservations/add/", views.ReservationCreate.as_view(), name="reservation_add"),
    path("reservations/<int:pk>/edit/", views.ReservationUpdate.as_view(), name="reservation_edit"),
    path("reservations/<int:pk>/delete/", views.ReservationDelete.as_view(), name="reservation_delete"),
]
