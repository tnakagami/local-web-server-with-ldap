## Define environment variables for django
Create `.env` file by the following table.

| Name | Detail | Example |
| :---- | :---- | :---- |
| `DJANGO_EXECUTABLE_TYPE`             | Runtime mode selector (`development` or `release`) controlling debug/security defaults | `development` |
| `DJANGO_WWW_VHOST`                   | Comma-separated hostnames allowed in `ALLOWED_HOSTS` behind the proxy | `localhost,127.0.0.1,www.localnet.internal` |
| `DJANGO_TRUSTED_ORIGINS`             | Comma-separated scheme+host origins for Django CSRF verification | `http://localhost,http://127.0.0.1,http://www.localnet.internal` |
| `DJANGO_SECRET_KEY`                  | Cryptographic key for Django signing, sessions, and CSRF tokens | `django-insecure-key` |
| `DJANGO_LANGUAGE_CODE`               | Default UI/locale language code (`LANGUAGE_CODE`) | en, ja, etc. |
| `DJANGO_AUTH_LDAP_SERVER_URI`        | LDAP/LDAPS endpoint URI (`ldaps://` recommended for port 636) | `ldaps://hogehoge.local.ad:636` |
| `DJANGO_AUTH_LDAP_BIND_DN`           | Distinguished Name of the service account used for LDAP searches | CN=ldap-bind-account,OU=BindAccounts,DC=hogehoge,DC=local,DC=ad |
| `DJANGO_AUTH_LDAP_BIND_PASSWORD`     | Password for `AUTH_LDAP_BIND_DN` (store in secret/env, not git) | BindPassword |
| `DJANGO_AUTH_LDAP_START_TLS`         | Enable StartTLS on LDAP connections (false when using `ldaps://` on 636) | `false` |
| `DJANGO_AUTH_LDAP_USER_SEARCH_BASE`  | Base DN scope for searching AD user entries | DC=hogehoge,DC=local,DC=ad |
| `DJANGO_AUTH_LDAP_GROUP_SEARCH_BASE` | Base DN scope for searching AD security groups | DC=hogehoge,DC=local,DC=ad |
| `DJANGO_AUTH_LDAP_REQUIRE_GROUPS`    | Groups DN required for login (empty denies all logins) | CN=allowed-group1,OU=AllowedGroups,DC=hogehoge,DC=local,DC=ad;CN=allowed-group2,OU=AllowedGroups,DC=hogehoge,DC=local,DC=ad |
| `DJANGO_AUTH_LDAP_STAFF_GROUP`       | Group DN mapped to Django `is_staff` permission | CN=ldap-staff-account,OU=Groups,DC=hogehoge,DC=local,DC=ad |
| `DJANGO_AUTH_LDAP_SUPERUSER_GROUP`   | Group DN mapped to Django `is_superuser` permission | CN=ldap-superuser-account,OU=Groups,DC=hogehoge,DC=local,DC=ad |

Please see [`env.sample`](./env.sample) for details.