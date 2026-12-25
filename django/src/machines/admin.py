from django.contrib import admin
from django.utils.translation import gettext_lazy
from . import models

@admin.register(models.Device)
class DeviceAdmin(admin.ModelAdmin):
  list_display = (
      "name",
      "mac_address",
      "ip_address",
      "is_wol_enable",
      "priority",
      "last_woken_at",
      "updated_at",
  )
  list_filter = ("is_wol_enable",)
  search_fields = ("name", "mac_address", "ip_address", "description")
  ordering = ("priority", "name")
  readonly_fields = ("last_woken_at", "created_at", "updated_at")

  fieldsets = (
      (
          None,
          {
              "fields": (
                  "name",
                  "mac_address",
                  "ip_address",
                  "is_wol_enable",
                  "priority",
                  "description",
              )
          },
      ),
      (
          gettext_lazy("Timestamps"),
          {
              "fields": ("last_woken_at", "created_at", "updated_at"),
              "classes": ("collapse",),
          },
      ),
  )

@admin.register(models.AlexaCommandRoute)
class AlexaCommandRouteAdmin(admin.ModelAdmin):
  list_display = (
    "command_key",
    "action_type",
    "device",
    "device_wol_enabled",
    "speech_text",
    "is_active",
  )
  list_filter = ("action_type", "is_active", "device__is_wol_enable")
  search_fields = ("command_key", "speech_text", "device__name", "device__mac_address")
  list_editable = ("is_active",)
  autocomplete_fields = ("device",)
  ordering = ("command_key",)
  actions = ("activate_routes", "deactivate_routes")

  fieldsets = (
    (
      None,
      {
        "fields": ("command_key", "action_type", "device", "is_active"),
      },
    ),
    (
      gettext_lazy("Alexa Response"),
      {
        "fields": ("speech_text",),
      },
    ),
  )

  def get_queryset(self, request):
    queryset = super().get_queryset(request)
    return queryset.select_related("device")

  @admin.display(boolean=True, description=gettext_lazy("WoL enabled"))
  def device_wol_enabled(self, obj):
    return bool(obj.device and obj.device.is_wol_enable)

  @admin.action(description=gettext_lazy("Enable selected routes"))
  def activate_routes(self, request, queryset):
    updated = queryset.update(is_active=True)
    self.message_user(
      request,
      gettext_lazy("%(count)d routes enabled.") % {"count": updated},
    )

  @admin.action(description=gettext_lazy("Disable selected routes"))
  def deactivate_routes(self, request, queryset):
    updated = queryset.update(is_active=False)
    self.message_user(
      request,
      gettext_lazy("%(count)d routes disabled.") % {"count": updated},
    )