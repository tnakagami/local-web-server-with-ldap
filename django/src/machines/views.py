import json
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect
from django.http import JsonResponse
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.views import View
from django.views.generic import TemplateView, CreateView, DeleteView, ListView, UpdateView
from utils.views import DjangoBreadcrumbsMixin
from . import forms, models
from accounts.views import Index

class LoginRequired403Mixin(LoginRequiredMixin):
  raise_exception = True

class DeviceUpdatePermissionMixin(LoginRequired403Mixin, UserPassesTestMixin):
  def test_func(self):
    return self.get_object().has_update_permission(self.request.user)

class DeviceDeletePermissionMixin(LoginRequired403Mixin, UserPassesTestMixin):
  def test_func(self):
    return self.get_object().has_delete_permission(self.request.user)

class DeviceListView(DjangoBreadcrumbsMixin, ListView):
  model = models.Device
  template_name = "machines/device_list.html"
  context_object_name = "devices"
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
      url_name="machines:device_list",
      title=gettext_lazy("Device list"),
      parent_view_class=Index,
  )

class DeviceCreateView(LoginRequired403Mixin, DjangoBreadcrumbsMixin, CreateView):
  model = models.Device
  form_class = forms.DeviceForm
  template_name = "machines/device_form.html"
  success_url = reverse_lazy("machines:device_list")
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
      url_name="machines:device_create",
      title=gettext_lazy("Add Device"),
      parent_view_class=DeviceListView,
  )

class DeviceUpdateView(DeviceUpdatePermissionMixin, DjangoBreadcrumbsMixin, UpdateView):
  model = models.Device
  form_class = forms.DeviceForm
  template_name = "machines/device_form.html"
  success_url = reverse_lazy("machines:device_list")
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
      url_name="machines:device_update",
      title=gettext_lazy("Edit Device"),
      parent_view_class=DeviceListView,
      url_keys=("pk",),
  )

  @property
  def pk(self):
    return self.kwargs.get("pk")

class DeviceDeleteView(DeviceDeletePermissionMixin, DeleteView):
  model = models.Device
  http_method_names = ["post"]
  success_url = reverse_lazy("machines:device_list")

class DeviceWakeView(LoginRequired403Mixin, View):
  def post(self, request, pk):
    device = get_object_or_404(models.Device, pk=pk)

    try:
      device.wake()
      messages.success(request, gettext_lazy("Sent Wake-on-LAN packet to %(name)s.") % {"name": device.name})
    except ValidationError as exc:
      messages.warning(request, exc.message)
    except OSError as exc:
      messages.error(request, gettext_lazy("Failed to wake %(name)s: %(error)s") % {"name": device.name, "error": exc})

    return redirect("machines:device_list")

class SetupGuideView(DjangoBreadcrumbsMixin, TemplateView):
  template_name = 'machines/setup_guide.html'
  crumbles = DjangoBreadcrumbsMixin.get_target_crumbles(
    url_name='machines:setup_guide',
    title=gettext_lazy('Device Setup Guide'),
    parent_view_class=DeviceListView,
  )

@csrf_exempt
@require_POST
def alexa_wake_api(request):
  status_code, payload = models.AlexaCommandRoute.handle_raw_body(request.body)
  return JsonResponse(payload, status=status_code)