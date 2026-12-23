import socket
from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.utils.translation import gettext, gettext_lazy
from utils.models import BaseModel, get_current_time

mac_address_validator = RegexValidator(
  regex=r"^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$",
  message=gettext_lazy("Enter a valid MAC address (ex. AA:BB:CC:DD:EE:FF, AA-BB-CC-DD-EE-FF)"),
)

class Device(BaseModel):
  class Meta:
    ordering = ['priority', 'name']

  name = models.CharField(
    gettext_lazy('Host name'),
    max_length=255,
    unique=True,
    help_text=gettext_lazy('Required. 255 characters or fewer.'),
  )
  mac_address = models.CharField(
    gettext_lazy('MAC address'),
    max_length=17,
    unique=True,
    validators=[mac_address_validator],
  )
  ip_address = models.GenericIPAddressField(
    gettext_lazy('IP address'),
    protocol='IPv4',
    blank=True,
    null=True,
  )
  is_wol_enable = models.BooleanField(
    gettext_lazy('Wake-on-LAN Enabled'),
    default=False,
    help_text=gettext_lazy('Check to enable Wake-on-LAN for this device.')
  )
  description = models.TextField(
    gettext_lazy('Description'),
    blank=True,
  )
  priority = models.PositiveIntegerField(
    gettext_lazy('Priority'),
    default=100,
    help_text=gettext_lazy('Lower numbers are displayed first (e.g., 1, 3, 10, 100, ...)'),
  )
  last_woken_at = models.DateTimeField(
    gettext_lazy('Last Woken At'),
    blank=True,
    null=True,
  )
  created_at = models.DateTimeField(
    gettext_lazy('Created At'),
    auto_now_add=True,
  )
  updated_at = models.DateTimeField(
    gettext_lazy('Updated At'),
    auto_now=True,
  )

  def has_update_permission(self, user):
    return user.is_authenticated

  def clean(self):
    super().clean()

    if self.mac_address:
      self.mac_address = self.mac_address.replace(':', '-').upper()

  def save(self, *args, **kwargs):
    if 'update_fields' not in kwargs:
      self.full_clean()
    super().save(*args, **kwargs)

  def __str__(self):
    wol_status = gettext('WoL enabled') if self.is_wol_enable else gettext('WoL disabled')
    ip_info = f' / {self.ip_address}' if self.ip_address else ''

    return f'{self.name} [{wol_status}] ({self.mac_address}{ip_info})'

  def wake(self):
    if not self.is_wol_enable:
      raise ValidationError(gettext_lazy('Wake-on-LAN is disabled for this device.'))

    self._send_via_relay()
    self.last_woken_at = get_current_time()
    self.save(update_fields=['last_woken_at', 'updated_at'])

  def _send_via_relay(self):
    relay_host = getattr(settings, 'WOL_RELAY_HOST') or 'host.docker.internal'
    relay_port = getattr(settings, 'WOL_RELAY_PORT') or 9999
    payload = self.mac_address.encode('utf-8')

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender_sock:
      sender_sock.settimeout(3.0)
      sender_sock.sendto(payload, (relay_host, relay_port))