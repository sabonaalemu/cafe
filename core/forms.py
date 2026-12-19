from django import forms

from .models import CafeSettings


class BootstrapMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                css = "form-check-input"
            elif isinstance(widget, forms.Select):
                css = "form-select"
            else:
                css = "form-control"
            widget.attrs["class"] = css


class BootstrapModelForm(BootstrapMixin, forms.ModelForm):
    pass


def date_widget():
    return forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")


def time_widget():
    return forms.TimeInput(attrs={"type": "time"}, format="%H:%M")


class CafeSettingsForm(BootstrapModelForm):
    class Meta:
        model = CafeSettings
        fields = "__all__"
