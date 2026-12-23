## Define environment variables for nginx
Create `.env` file by the following table.

| Name | Detail | Example |
| :--- | :--- | :--- |
| `WWW_SERVER_NAME` | Single virtual host `server_name` for the consolidated Nginx gateway (`nginx.gateway`) | `www.localnet.internal` |
| `ASSET_SERVER_NAME` | Single virtual host `server_name` for the consolidated Nginx gateway (`nginx.gateway`) | `asset.localnet.internal` |
| `IRC_SERVER_NAME` | Single virtual host `server_name` for the consolidated Nginx gateway (`nginx.gateway`) | `irc.localnet.internal` |
| `ASSET_INTERNAL_ADDR` | IPv4/IPv6 address and port of the internal asset intake endpoint targeted by the `asset_internal` upstream | `192.168.100.3:8443` |
| `FLOWER_INTERNAL_ADDR` | IPv4/IPv6 address and port of the internal asset intake endpoint targeted by the `flower_internal` upstream | `192.168.100.3:5555` |
| `IRC_INTERNAL_ADDR` | IPv4/IPv6 address and port of the internal irc intake endpoint targeted by the `irc_internal` upstream | `192.168.200.3:9443` |

Please see [env.sample](./env.sample) for details if needed.