from django.urls import reverse, reverse_lazy

from core.crud import CreateBase, DeleteBase, ListBase, UpdateBase
from core.forms import BootstrapModelForm, date_widget, time_widget
from core.permissions import MANAGERS

from .models import Attendance, Employee


class EmployeeForm(BootstrapModelForm):
    class Meta:
        model = Employee
        fields = "__all__"
        widgets = {"hire_date": date_widget()}


class AttendanceForm(BootstrapModelForm):
    class Meta:
        model = Attendance
        fields = ["employee", "date", "status", "check_in", "check_out", "note"]
        widgets = {"date": date_widget(), "check_in": time_widget(), "check_out": time_widget()}


class EmployeeList(ListBase):
    roles = MANAGERS
    model = Employee
    title = "Employees"
    columns = (("Name", "full_name"), ("Position", "position"), ("Phone", "phone"),
               ("Salary", "salary"), ("Hired", "hire_date"), ("Active", "is_active"))
    search_fields = ("full_name", "position", "phone")
    add_url, edit_url, delete_url = "employee_add", "employee_edit", "employee_delete"

    def row_links(self, obj):
        return [("Attendance", f"{reverse('attendance_list')}?employee={obj.pk}")]


class EmployeeCreate(CreateBase):
    roles = MANAGERS
    model = Employee
    form_class = EmployeeForm
    title = "Add Employee"
    success_url = reverse_lazy("employee_list")


class EmployeeUpdate(UpdateBase):
    roles = MANAGERS
    model = Employee
    form_class = EmployeeForm
    title = "Edit Employee"
    success_url = reverse_lazy("employee_list")


class EmployeeDelete(DeleteBase):
    roles = MANAGERS
    model = Employee
    success_url = reverse_lazy("employee_list")


class AttendanceList(ListBase):
    roles = MANAGERS
    model = Attendance
    title = "Attendance"
    columns = (("Date", "date"), ("Employee", "employee"), ("Status", "status"),
               ("In", "check_in"), ("Out", "check_out"), ("Note", "note"))
    search_fields = ("employee__full_name",)
    add_url, edit_url, delete_url = "attendance_add", "attendance_edit", "attendance_delete"

    def get_queryset(self):
        qs = super().get_queryset().select_related("employee")
        employee = self.request.GET.get("employee", "")
        return qs.filter(employee_id=employee) if employee.isdecimal() else qs


class AttendanceCreate(CreateBase):
    roles = MANAGERS
    model = Attendance
    form_class = AttendanceForm
    title = "Record Attendance"
    success_url = reverse_lazy("attendance_list")


class AttendanceUpdate(UpdateBase):
    roles = MANAGERS
    model = Attendance
    form_class = AttendanceForm
    title = "Edit Attendance"
    success_url = reverse_lazy("attendance_list")


class AttendanceDelete(DeleteBase):
    roles = MANAGERS
    model = Attendance
    success_url = reverse_lazy("attendance_list")
