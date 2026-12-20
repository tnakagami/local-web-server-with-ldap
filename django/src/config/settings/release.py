from config.env import get_env
from .base import *

DEBUG = False
ALLOWED_HOSTS = get_env(
    "DJANGO_WWW_VHOST",
    [],
    dtype=list,
    delimiter=",",
    allow_empty=False,
)

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
CSRF_COOKIE_SECURE = IS_SECURE_COOKIE
SESSION_COOKIE_SECURE = IS_SECURE_COOKIE