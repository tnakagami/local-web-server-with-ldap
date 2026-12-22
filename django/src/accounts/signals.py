import uuid
from django.dispatch import receiver
from django_auth_ldap.backend import populate_user

def _decode_ad_guid(raw_values) -> uuid.UUID | None:
    if not raw_values:
        return None
    raw = raw_values[0]

    if isinstance(raw, uuid.UUID):
        return raw
    if isinstance(raw, bytes) and len(raw) == 16:
        # Samba AD objectGUID is mixed-endian; keep byte order consistent with directory values.
        return uuid.UUID(bytes_le=raw)

    return uuid.UUID(str(raw))

@receiver(populate_user)
def sync_ad_user_attributes(sender, user, ldap_user, **kwargs):
    attrs = ldap_user.attrs or {}
    guid = _decode_ad_guid(attrs.get("objectGUID"))

    if guid is not None:
        user.object_guid = guid

    # Fallback when AUTH_LDAP_USER_ATTR_MAP does not populate screen_name.
    if not user.screen_name:
        cn_values = attrs.get("cn") or []

        if cn_values:
            raw = cn_values[0]
            user.screen_name = raw.decode("utf-8") if isinstance(raw, bytes) else str(raw)
    # Normalize email casing and whitespace to match the model conventions.
    if user.email:
        user.email = user.email.strip().lower()