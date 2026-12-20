import ldap
from django_auth_ldap.config import (
    ActiveDirectoryGroupType,
    LDAPGroupQuery,
    LDAPSearch,
)

FAIL_CLOSED_GROUP_DN = (
    "CN=__invalid_deny_all__,DC=homenet,DC=local,DC=lan"
)


def _normalize_dn(dn):
    if dn is None:
        return None
    if not isinstance(dn, str):
        raise TypeError(f"DN must be str or None, got {type(dn).__name__}")
    value = dn.strip()
    return value or None


def _collect_allowed_dns(*group_dns):
    allowed_dns = []
    for dn in group_dns:
        normalized = _normalize_dn(dn)
        if normalized and normalized not in allowed_dns:
            allowed_dns.append(normalized)
    return allowed_dns


def build_ldap_connection_options():
    return {
        ldap.OPT_REFERRALS: 0,
        ldap.OPT_NETWORK_TIMEOUT: 10,
        ldap.OPT_X_TLS_REQUIRE_CERT: ldap.OPT_X_TLS_DEMAND,
    }


def build_ldap_user_search(search_base):
    base = _normalize_dn(search_base)
    if not base:
        return None
    return LDAPSearch(base, ldap.SCOPE_SUBTREE, "(sAMAccountName=%(user)s)")


def build_ldap_group_search(search_base):
    base = _normalize_dn(search_base)
    if not base:
        return None
    return LDAPSearch(base, ldap.SCOPE_SUBTREE, "(objectClass=group)")


def build_ldap_group_type():
    return ActiveDirectoryGroupType()


def build_require_group(
    require_group=None,
    staff_group=None,
    audit_group=None,
    *,
    require_groups=(),
    extra_groups=(),
):
    if isinstance(require_groups, (str, bytes)):
        raise TypeError("require_groups must be an iterable of DN strings")
    if isinstance(extra_groups, (str, bytes)):
        raise TypeError("extra_groups must be an iterable of DN strings")

    allowed_dns = _collect_allowed_dns(
        *require_groups,
        require_group,
        staff_group,
        audit_group,
        *extra_groups,
    )
    if not allowed_dns:
        return FAIL_CLOSED_GROUP_DN

    expr = LDAPGroupQuery(allowed_dns[0])
    for dn in allowed_dns[1:]:
        expr = expr | LDAPGroupQuery(dn)
    return expr


def build_ldap_user_flags(staff_group, superuser_group):
    flags = {}
    staff_dn = _normalize_dn(staff_group)
    superuser_dn = _normalize_dn(superuser_group)

    if staff_dn:
        flags["is_staff"] = staff_dn
    if superuser_dn:
        flags["is_superuser"] = superuser_dn
    return flags
