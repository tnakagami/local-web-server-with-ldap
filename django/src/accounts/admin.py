from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserChangeForm, UserCreationForm
from django.utils.translation import gettext_lazy
from . import models

class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = models.User
        fields = (
            "object_guid",
            "username",
            "screen_name",
            "email",
            "is_staff",
            "is_active",
            "date_joined",
            "groups",
            "user_permissions",
        )

class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = models.User
        fields = ("username", "email", "screen_name")

@admin.register(models.User)
class CustomUserAdmin(UserAdmin):
    fieldsets = (
        (None, {"fields": ("username", "email", "screen_name", "password")}),
        (
            gettext_lazy("LDAP sync"),
            {"fields": ("object_guid",)},
        ),
        (
            gettext_lazy("Permissions"),
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        (
            gettext_lazy("Important dates"),
            {"fields": ("last_login", "date_joined")},
        ),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "username",
                    "email",
                    "password1",
                    "password2",
                    "screen_name",
                ),
            },
        ),
    )

    form = CustomUserChangeForm
    add_form = CustomUserCreationForm
    readonly_fields = ("object_guid", "last_login", "date_joined")
    list_display = ("username", "email", "screen_name", "object_guid", "is_staff")
    list_filter = ("is_staff", "is_superuser", "is_active", "groups")
    search_fields = ("username", "email", "screen_name", "object_guid")
    ordering = ("id",)

class LocalizedPortalLinkInline(admin.StackedInline):
  model = models.LocalizedPortalLink
  extra = 2  # Show 2 forms by default (e.g., English and Japanese)
  min_num = 1  # Require at least 1 localized entry


@admin.register(models.PortalLink)
class PortalLinkAdmin(admin.ModelAdmin):
  list_display = (
      "__str__",
      "url_name",
      "external_url",
      "priority",
      "is_active",
      "updated_at",
  )
  list_filter = ("is_active", "open_in_new_tab")
  search_fields = ("locals__title", "locals__description", "url_name", "external_url")
  ordering = ("priority", "created_at")
  readonly_fields = ("created_at", "updated_at")
  inlines = [LocalizedPortalLinkInline]

  fieldsets = (
      (
          None,
          {
              "fields": (
                  "icon_class",
                  "url_name",
                  "external_url",
                  "open_in_new_tab",
                  "button_icon_class",
                  "priority",
                  "is_active",
              )
          },
      ),
      (
          gettext_lazy("Timestamps"),
          {
              "fields": ("created_at", "updated_at"),
              "classes": ("collapse",),
          },
      ),
  )