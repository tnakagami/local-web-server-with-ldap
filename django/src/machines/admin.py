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