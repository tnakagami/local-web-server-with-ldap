## Define Environment Variables for Alexa & Tailscale Funnel

Create `./env_files/alexa/.env` and define the variables listed in the table below. This file is shared across the `django`, `nginx`, and `tailscale` containers.

| Name | Detail | Example |
| :--- | :--- | :--- |
| `ALEXA_WOL_SKILL_ID` | Alexa Developer Console skill ID used to verify that incoming requests originate from the authorized Wake-on-LAN custom skill. | `amzn1.ask.skill.xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx` |
| `TAILSCALE_FUNNEL_HOST` | The public MagicDNS hostname assigned to the Tailscale container for Funnel access. | `alexa-funnel.tail12345.ts.net` |
| `NGINX_FUNNEL_PORT` | Internal HTTP port on Nginx that receives proxied traffic from the Tailscale Funnel container. | `8080` |
| `TS_AUTHKEY` | Authentication key issued from the Tailscale admin console to automatically log in the container on startup. | `tskey-auth-xxxxxxxxxxxx` |

### Notes
* **`TS_AUTHKEY` generation**: When creating an auth key in the Tailscale admin console, disable **Ephemeral** (and optionally enable **Reusable**) so the node state persists across container restarts.
* **Host allowance**: Ensure the value of `TAILSCALE_FUNNEL_HOST` is also included in Django's `ALLOWED_HOSTS` (and `CSRF_TRUSTED_ORIGINS` if required).
* Please see [`env.sample`](./env.sample) for details.