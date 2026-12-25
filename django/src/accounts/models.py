from django.conf import settings
from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import PermissionsMixin, UserManager
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.core.exceptions import ValidationError
from django.db import models
from django.urls import NoReverseMatch, reverse
from django.utils import timezone
from django.utils.translation import get_language, gettext_lazy
from utils.models import BaseModel

class CustomUserManager(UserManager):
  use_in_migrations = True

  def _create_user(self, username, email, password, **extra_fields):
    if not username:
      raise ValueError("The given username must be set")

    username = self.model.normalize_username(username)
    normalized_email = self.normalize_email(email) if email else ""

    user = self.model(
      username=username,
      email=normalized_email,
      **extra_fields,
    )
    user.set_password(password)
    user.save(using=self._db)
    return user

  def create_user(self, username, email="", password=None, **extra_fields):
    extra_fields.setdefault("is_staff", False)
    extra_fields.setdefault("is_superuser", False)
    return self._create_user(username, email, password, **extra_fields)

  def create_superuser(self, username, email="", password=None, **extra_fields):
    extra_fields.setdefault("is_staff", True)
    extra_fields.setdefault("is_superuser", True)

    if extra_fields.get("is_staff") is not True:
      raise ValueError("Superuser must have is_staff=True.")
    if extra_fields.get("is_superuser") is not True:
      raise ValueError("Superuser must have is_superuser=True.")

    return self._create_user(username, email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
  username_validator = UnicodeUsernameValidator()

  object_guid = models.UUIDField(
    gettext_lazy("object GUID"),
    unique=True,
    null=True,
    blank=True,
  )
  username = models.CharField(
    gettext_lazy("username"),
    max_length=128,
    unique=True,
    help_text=gettext_lazy(
      "Required. 128 characters allowing only Unicode characters, in addition to @, ., +, -, and _."
    ),
    validators=[username_validator],
    error_messages={
      "unique": gettext_lazy("A user with that username already exists."),
    },
  )
  screen_name = models.CharField(
    gettext_lazy("screen name"),
    max_length=128,
    blank=True,
    help_text=gettext_lazy("Option. 128 characters or fewer."),
  )
  email = models.EmailField(
    gettext_lazy("email address"),
    blank=True,
    default="",
  )
  is_staff = models.BooleanField(
    gettext_lazy("staff status"),
    default=False,
    help_text=gettext_lazy("Designates whether the user can log into this admin site."),
  )
  is_active = models.BooleanField(
    gettext_lazy("active"),
    default=True,
    help_text=gettext_lazy(
      "Designates whether this user should be treated as active. Unselect this instead of deleting accounts."
    ),
  )
  date_joined = models.DateTimeField(
    gettext_lazy("date joined"),
    default=timezone.now,
  )

  objects = CustomUserManager()

  EMAIL_FIELD = "email"
  USERNAME_FIELD = "username"
  REQUIRED_FIELDS = []

  class Meta:
    verbose_name = gettext_lazy("user")
    verbose_name_plural = gettext_lazy("users")

  def __str__(self):
    return self.screen_name or self.username

  def get_full_name(self):
    return str(self)

  def get_short_name(self):
    max_len = 32
    full_name = self.get_full_name()
    if len(full_name) > max_len:
      return f"{full_name[:max_len]}..."
    return full_name


class PortalLinkManager(models.Manager):
  def get_queryset(self):
    # Prefetch localized records to prevent N+1 queries
    return super().get_queryset().prefetch_related("locals")


class PortalLink(BaseModel):
  class Meta:
    ordering = ["priority", "created_at"]
    verbose_name = gettext_lazy("Portal link")
    verbose_name_plural = gettext_lazy("Portal links")

  objects = PortalLinkManager()

  # Language-independent shared settings
  icon_class = models.CharField(
    gettext_lazy("Card icon"),
    max_length=64,
    default="fa-link",
    help_text=gettext_lazy("Font Awesome solid icon name without 'fa-solid' (e.g., fa-power-off)."),
  )
  url_name = models.CharField(
    gettext_lazy("Django URL name"),
    max_length=128,
    blank=True,
    help_text=gettext_lazy("Internal Django URL name for reverse lookup (e.g., machines:device_list)."),
  )
  external_url = models.URLField(
    gettext_lazy("External URL"),
    blank=True,
    help_text=gettext_lazy("Full external URL if not using a Django URL name (e.g., https://example.com)."),
  )
  open_in_new_tab = models.BooleanField(
    gettext_lazy("Open in new tab"),
    default=False,
    help_text=gettext_lazy("Check to add target='_blank' to the link."),
  )
  button_icon_class = models.CharField(
    gettext_lazy("Button icon"),
    max_length=64,
    default="fa-arrow-up-right-from-square",
    help_text=gettext_lazy("Font Awesome solid icon name for the button (e.g., fa-server)."),
  )
  priority = models.PositiveIntegerField(
    gettext_lazy("Priority"),
    default=100,
    help_text=gettext_lazy("Lower numbers are displayed first (e.g., 1, 10, 100)."),
  )
  is_active = models.BooleanField(
    gettext_lazy("Active"),
    default=True,
    help_text=gettext_lazy("Uncheck to hide this card from the home page."),
  )
  created_at = models.DateTimeField(
    gettext_lazy("Created At"),
    auto_now_add=True,
  )
  updated_at = models.DateTimeField(
    gettext_lazy("Updated At"),
    auto_now=True,
  )

  def clean(self):
    super().clean()
    if not self.url_name and not self.external_url:
      raise ValidationError(
        gettext_lazy("Either 'Django URL name' or 'External URL' must be specified.")
      )
    if self.url_name and self.external_url:
      raise ValidationError(
        gettext_lazy("Specify either 'Django URL name' or 'External URL', not both.")
      )
    if self.url_name:
      try:
        reverse(self.url_name)
      except NoReverseMatch as exc:
        raise ValidationError(
          {"url_name": gettext_lazy("Invalid URL name: '%(name)s'.") % {"name": self.url_name}}
        ) from exc

  def save(self, *args, **kwargs):
    if "update_fields" not in kwargs:
      self.full_clean()
    super().save(*args, **kwargs)

  @property
  def resolved_url(self) -> str:
    if self.url_name:
      return reverse(self.url_name)
    return self.external_url

  def get_localized(self):
    """Return the localized object matching the active LANGUAGE_CODE with fallback."""
    locals_list = list(self.locals.all())
    if not locals_list:
      return None

    current_lang = get_language() or settings.LANGUAGE_CODE
    lang_map = {item.language_code: item for item in locals_list}

    # 1. Exact match (e.g., 'ja' or 'en')
    if current_lang in lang_map:
      return lang_map[current_lang]

    # 2. Base language subtag match (e.g., 'ja-jp' -> 'ja')
    base_lang = current_lang.split("-")[0]
    if base_lang in lang_map:
      return lang_map[base_lang]

    # 3. Fallback to settings.LANGUAGE_CODE or the first available record
    return lang_map.get(settings.LANGUAGE_CODE, locals_list[0])

  def __str__(self):
    localized = self.get_localized()
    if localized:
      return localized.title
    return self.url_name or self.external_url or str(self.pk)


class LocalizedPortalLink(BaseModel):
  class Meta:
    constraints = [
      models.UniqueConstraint(
        fields=["portal_link", "language_code"],
        name="unique_portal_link_language",
      )
    ]
    verbose_name = gettext_lazy("Localized portal link")
    verbose_name_plural = gettext_lazy("Localized portal links")

  portal_link = models.ForeignKey(
    PortalLink,
    verbose_name=gettext_lazy("Portal link"),
    on_delete=models.CASCADE,
    related_name="locals",
  )
  language_code = models.CharField(
    gettext_lazy("Language code"),
    max_length=10,
    choices=settings.LANGUAGES,
  )
  title = models.CharField(
    gettext_lazy("Title"),
    max_length=128,
    help_text=gettext_lazy("Localized card title."),
  )
  description = models.TextField(
    gettext_lazy("Description"),
    blank=True,
    help_text=gettext_lazy("Localized short summary displayed inside the card."),
  )
  button_label = models.CharField(
    gettext_lazy("Button label"),
    max_length=64,
    default="Open",
    help_text=gettext_lazy("Localized text displayed on the button."),
  )

  def __str__(self):
    return f"{self.title} ({self.language_code})"