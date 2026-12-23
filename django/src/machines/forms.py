from django import forms
from django.utils.translation import gettext_lazy
from . import models

class DeviceForm(forms.ModelForm):
  class Meta:
    model = models.Device
    fields = ["name", "mac_address", "ip_address", "is_wol_enable", "priority", "description"]
    widgets = {
      "name": forms.TextInput(attrs={
        "class": "form-control",
        "placeholder": gettext_lazy("e.g., main-server"),
      }),
      "mac_address": forms.TextInput(attrs={
        "class": "form-control font-monospace",
        "placeholder": "AA:BB:CC:DD:EE:FF",
      }),
      "ip_address": forms.TextInput(attrs={
        "class": "form-control font-monospace",
        "placeholder": "192.168.1.100",
      }),
      "is_wol_enable": forms.CheckboxInput(attrs={
        "class": "form-check-input",
        "role": "switch",
      }),
      "priority": forms.NumberInput(attrs={
        "class": "form-control",
        "min": 0,
      }),
      "description": forms.Textarea(attrs={
        "class": "form-control",
        "rows": 10,
        "placeholder": gettext_lazy("Location, role, or notes..."),
      }),
    }

  def __init__(self, *args, **kwargs):
    super().__init__(*args, **kwargs)

    if self.errors:
      for field_name in self.errors:
        if field_name in self.fields:
          css_class = self.fields[field_name].widget.attrs.get("class", "")
          self.fields[field_name].widget.attrs["class"] = f"{css_class} is-invalid".strip()
