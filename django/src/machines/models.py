import json
import logging
import socket
from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.utils.translation import gettext, gettext_lazy
from utils.models import BaseModel, get_current_time

logger = logging.getLogger(__name__)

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
    relay_host = getattr(settings, 'WOL_RELAY_HOST', 'host.docker.internal')
    relay_port = int(getattr(settings, 'WOL_RELAY_PORT', 9999))
    payload = self.mac_address.encode('utf-8')

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender_sock:
      sender_sock.settimeout(3.0)
      sender_sock.sendto(payload, (relay_host, relay_port))


class _AlexaCommandError(Exception):
  def __init__(self, speech_text, end_session=True, status_code=200, log_message=None):
    super().__init__(str(speech_text))
    self.speech_text = speech_text
    self.end_session = end_session
    self.status_code = status_code
    self.log_message = log_message

class AlexaCommandRouteQuerySet(models.QuerySet):
  def with_device(self):
    return self.select_related("device")

  def active_wol(self):
    return self.with_device().filter(action_type=self.model.ActionType.WOL, is_active=True)

  def find_active_wol_by_command(self, command_key):
    return self.active_wol().filter(command_key=command_key).first()

  def find_active_wol_in_spoken(self, spoken):
    if not spoken:
      return None

    # Exact match takes priority over substring matching.
    exact = self.find_active_wol_by_command(spoken)
    if exact:
      return exact

    # Prefer longer command_key values first
    candidates = sorted(
      (route for route in self.active_wol() if route.command_key and route.command_key in spoken),
      key=lambda route: len(route.command_key),
      reverse=True,
    )
    if not candidates:
      return None
    if len(candidates) > 1 and len(candidates[0].command_key) == len(candidates[1].command_key):
      return None
    return candidates[0]

class AlexaCommandRoute(models.Model):
  class ActionType(models.TextChoices):
    WOL = "wol", gettext_lazy("Wake-on-LAN")

  command_key = models.CharField(
    gettext_lazy("command key"),
    max_length=100,
    unique=True,
  )
  action_type = models.CharField(
    gettext_lazy("action type"),
    max_length=16,
    choices=ActionType.choices,
    default=ActionType.WOL,
  )
  device = models.ForeignKey(
    "Device",
    verbose_name=gettext_lazy("device"),
    on_delete=models.CASCADE,
    limit_choices_to={"is_wol_enable": True},
    null=True,
    blank=True,
  )
  speech_text = models.CharField(
    gettext_lazy("speech text"),
    max_length=200,
  )
  is_active = models.BooleanField(
    gettext_lazy("is active"),
    default=True,
  )

  objects = AlexaCommandRouteQuerySet.as_manager()

  class Meta:
    db_table = "alexa_command_routes"
    verbose_name = gettext_lazy("Alexa command route")
    verbose_name_plural = gettext_lazy("Alexa command routes")

  def __str__(self):
    device_label = self.device.name if self.device else gettext("unlinked")
    status = gettext("active") if self.is_active else gettext("inactive")

    return f"{self.command_key} -> {device_label} [{status}]"

  @staticmethod
  def normalize_command(raw):
    return (raw or "").strip().lower().replace(" ", "").replace("\u3000", "")

  @staticmethod
  def extract_app_id(payload):
    session_app = ((payload.get("session") or {}).get("application") or {}).get("applicationId")
    if session_app:
      return session_app
    sys_app = (((payload.get("context") or {}).get("System") or {}).get("application") or {}).get("applicationId")
    return sys_app or ""

  @staticmethod
  def build_response(text, end_session=True):
    return {
      "version": "1.0",
      "response": {
        "outputSpeech": {"type": "PlainText", "text": str(text)},
        "shouldEndSession": end_session,
      },
    }

  @classmethod
  def get_expected_skill_id(cls):
    return getattr(settings, "ALEXA_WOL_SKILL_ID", "") or ""

  @classmethod
  def _authorize_request(cls, payload):
    expected_skill_id = cls.get_expected_skill_id()

    if expected_skill_id:
      app_id = cls.extract_app_id(payload)

      if app_id != expected_skill_id:
        raise _AlexaCommandError(
          gettext_lazy("forbidden"),
          status_code=403,
          log_message=f"Rejected Alexa skill_id mismatch: {app_id}",
        )

  @classmethod
  def _handle_control_home_intent(cls, intent):
    slot = ((intent.get("slots") or {}).get("TargetCommand")) or {}
    spoken = cls.normalize_command(slot.get("value", ""))

    if not spoken:
      raise _AlexaCommandError(gettext_lazy("Could not determine the command."))

    route = cls.objects.find_active_wol_in_spoken(spoken)

    if not route:
      raise _AlexaCommandError(gettext_lazy("%(command)s is not registered.") % {"command": spoken})
    if not route.device:
      raise _AlexaCommandError(gettext_lazy("No target device is linked."))

    try:
      # Adjust to match your existing Device model method.
      route.device.wake()
    except Exception as exc:
      raise _AlexaCommandError(
        gettext_lazy("Failed to wake the computer."),
        log_message=f"WoL failed for device_id={route.device_id}: {exc}",
      ) from exc

    return cls.build_response(route.speech_text or gettext_lazy("Waking the computer."))

  @classmethod
  def _handle_intent_request(cls, req_body):
    intent = req_body.get("intent") or {}
    intent_name = intent.get("name")

    if intent_name in ("AMAZON.CancelIntent", "AMAZON.StopIntent"):
      return cls.build_response(gettext_lazy("Cancelled."))
    if intent_name == "AMAZON.HelpIntent":
      return cls.build_response(
        gettext_lazy("You can run registered Wake-on-LAN commands."),
        end_session=False,
      )
    if intent_name == "ControlHomeIntent":
      return cls._handle_control_home_intent(intent)

    raise _AlexaCommandError(gettext_lazy("That operation is not supported."))

  @classmethod
  def handle_alexa_payload(cls, payload):
    try:
      cls._authorize_request(payload)

      req_body = payload.get("request") or {}
      req_type = req_body.get("type")

      if req_type == "LaunchRequest":
        return 200, cls.build_response(
          gettext_lazy("Which computer would you like to wake?"),
          end_session=False,
        )
      if req_type == "SessionEndedRequest":
        return 200, {"version": "1.0"}
      if req_type == "IntentRequest":
        return 200, cls._handle_intent_request(req_body)

      raise _AlexaCommandError(gettext_lazy("Unsupported request type."))
    except _AlexaCommandError as exc:
      if exc.log_message:
        logger.warning(exc.log_message)
      if exc.status_code != 200:
        return exc.status_code, {"error": str(exc.speech_text)}
      return 200, cls.build_response(exc.speech_text, end_session=exc.end_session)

  @classmethod
  def handle_raw_body(cls, raw_body):
    try:
      payload = json.loads(raw_body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
      return 200, cls.build_response(gettext_lazy("Invalid request format."))
    return cls.handle_alexa_payload(payload)
