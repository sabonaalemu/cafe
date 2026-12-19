from django.urls import path

from . import views

urlpatterns = [
    path("reports/", views.report, name="reports"),
    path("reports/<str:kind>/", views.report, name="report"),
    path("expenses/", views.ExpenseList.as_view(), name="expense_list"),
    path("expenses/add/", views.ExpenseCreate.as_view(), name="expense_add"),
    path("expenses/<int:pk>/edit/", views.ExpenseUpdate.as_view(), name="expense_edit"),
    path("expenses/<int:pk>/delete/", views.ExpenseDelete.as_view(), name="expense_delete"),
]
