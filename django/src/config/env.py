import os

_TRUE_VALUES = {"1", "true", "yes", "on"}
_FALSE_VALUES = {"0", "false", "no", "off"}


def _read_raw_env(name):
    return os.environ.get(name)


def _normalize_text(raw, *, strip=True, allow_empty=True):
    value = raw.strip() if strip else raw
    if value == "" and not allow_empty:
        return None
    return value


def _parse_bool(value, default):
    if value == "":
        if default is None:
            return False
        if isinstance(default, bool):
            return default
        raise TypeError(f"bool default expected, got {type(default).__name__}")

    normalized = value.lower()
    if normalized in _TRUE_VALUES:
        return True
    if normalized in _FALSE_VALUES:
        return False
    raise ValueError(f"Invalid boolean env value: {value!r}")


def _parse_int(value, default):
    if value == "":
        if default is None:
            return 0
        if isinstance(default, bool) or not isinstance(default, int):
            raise TypeError(f"int default expected, got {type(default).__name__}")
        return default

    try:
        return int(value)
    except ValueError as exc:
        raise ValueError(f"Invalid integer env value: {value!r}") from exc


def _parse_delimited(value, default, *, delimiter=";", strip_slash=False):
    if value == "":
        if default is None:
            return []
        if isinstance(default, (list, tuple)):
            return list(default)
        raise TypeError(f"list/tuple default expected, got {type(default).__name__}")

    items = []
    for part in value.split(delimiter):
        item = part.strip()
        if strip_slash:
            item = item.rstrip("/")
        if item:
            items.append(item)
    return items


def _resolve_dtype(dtype):
    if isinstance(dtype, type) and dtype is bool:
        return bool
    if isinstance(dtype, type) and dtype is int:
        return int
    if isinstance(dtype, type) and dtype is list:
        return list
    if isinstance(dtype, type) and dtype is str:
        return str
    raise TypeError(f"Unsupported dtype: {dtype!r}")


def get_env(
    name,
    default=None,
    *,
    dtype=str,
    strip=True,
    delimiter=";",
    strip_slash=False,
    allow_empty=True,
):
    resolved_dtype = _resolve_dtype(dtype)
    raw = _read_raw_env(name)
    if raw is None:
        return default

    if not isinstance(raw, str):
        raise TypeError(f"Environment variable {name} must be str")

    value = _normalize_text(raw, strip=strip, allow_empty=allow_empty)
    if value is None:
        if resolved_dtype is bool and isinstance(default, bool):
            return default
        if (
            resolved_dtype is int
            and not isinstance(default, bool)
            and isinstance(default, int)
        ):
            return default
        if resolved_dtype is list and isinstance(default, (list, tuple)):
            return list(default)
        return None

    if resolved_dtype is bool:
        return _parse_bool(value, default)
    if resolved_dtype is int:
        return _parse_int(value, default)
    if resolved_dtype is list:
        return _parse_delimited(
            value,
            default,
            delimiter=delimiter,
            strip_slash=strip_slash,
        )
    return value

def set_default_setting_module(name="DJANGO_EXECUTABLE_TYPE"):
    valid_types = ["development", "release"]
    default_type = valid_types[0]
    exec_type = (get_env(name, default_type, allow_empty=False) or default_type).lower()

    if exec_type not in valid_types:
        raise ValueError(f"Unsupported DJANGO_EXECUTABLE_TYPE: {exec_type!r}")
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", f"config.settings.{exec_type}")