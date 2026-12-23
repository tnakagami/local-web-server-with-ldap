from django.db import models
from django.utils import timezone
import uuid

def get_current_time():
  return timezone.now()

class BaseModel(models.Model):
  class Meta:
    abstract = True

  id = models.UUIDField(
    primary_key=True,
    default=uuid.uuid4,
    editable=False,
  )

  def has_update_permission(self, user):
    raise NotImplementedError

  def has_delete_permission(self, user):
    return self.has_update_permission(user)
