from django.urls import path

from . import views as v

urlpatterns = [
    path("employees/", v.EmployeeList.as_view(), name="employee_list"),
    path("employees/add/", v.EmployeeCreate.as_view(), name="employee_add"),
    path("employees/<int:pk>/edit/", v.EmployeeUpdate.as_view(), name="employee_edit"),
    path("employees/<int:pk>/delete/", v.EmployeeDelete.as_view(), name="employee_delete"),
    path("attendance/", v.AttendanceList.as_view(), name="attendance_list"),
    path("attendance/add/", v.AttendanceCreate.as_view(), name="attendance_add"),
    path("attendance/<int:pk>/edit/", v.AttendanceUpdate.as_view(), name="attendance_edit"),
    path("attendance/<int:pk>/delete/", v.AttendanceDelete.as_view(), name="attendance_delete"),
]
