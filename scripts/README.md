## TLS Certificate Renewal Workflow

This directory provides a JSON-driven, repository-agnostic server certificate renewal script (`renew-server-cert.sh`) and a sanitized configuration template (`cert.config.example.json`) for public repositories.

The Root CA private key (`ca.key`), CA signing hook (`sign-server.sh`), live configuration (`cert.config.json`), certificate backups, and renewal logs must remain outside the Git repository.

### Repository vs. External Boundaries
* **Inside Git (safe to publish):**
  * `scripts/renew-server-cert.sh`
  * `scripts/cert.config.example.json`
  * `scripts/README.md`
  * `nginx/server_certs/.gitkeep` and `django/ca_certs/.gitkeep`
* **Outside Git (keep private):**
  * `~/internal-ca/ca.key` (`chmod 600`)
  * `~/internal-ca/ca.crt`, `~/internal-ca/ca.srl`
  * `~/internal-ca/sign-server.sh`
  * `~/internal-ca/cert.config.json` (`chmod 600`)
  * `~/cert-backups/` (previous keys, certificates, and cron logs)


### Signing Hook Contract
`renew-server-cert.sh` delegates X.509 signing to the external script configured in `sign_script`:

```bash
"$sign_script" "$csr_path" "$out_crt_path" "$config_path"
```

* Input 1: Generated CSR path (`server.csr` inside a temporary directory).
* Input 2: Target output path for the signed certificate (`server.crt.new`).
* Input 3: Path to the JSON configuration file (`cert.config.json`).

## JSON Configuration Examples
Example Template: `scripts/cert.config.example.json`

```json
{
  "domains": [
    "www.example.local.lan"
  ],
  "sign_script": "/path/to/internal-ca/sign-server.sh",
  "cert_dir": "/path/to/repo/nginx/server_certs",
  "ca_cert": "/path/to/repo/nginx/server_certs/ca.crt",
  "backup_dir": "/path/to/cert-backups",
  "compose_file": "/path/to/repo/compose.yaml",
  "nginx_service": "nginx.gateway",
  "days": 365,
  "threshold_days": 30
}
```

### Live Host Config: `~/internal-ca/cert.config.json`
Create the external configuration file from the template and lock down permissions:

```bash
mkdir -p ~/internal-ca ~/cert-backups
chmod 700 ~/internal-ca
cp scripts/cert.config.example.json ~/internal-ca/cert.config.json
chmod 600 ~/internal-ca/cert.config.json
chmod 600 ~/internal-ca/ca.key
```

Edit `~/internal-ca/cert.config.json` for the target host:

```json
{
  "domains": [
    "www.example.local.lan"
  ],
  "sign_script": "$HOME/internal-ca/sign-server.sh",
  "cert_dir": "$HOME/local-web-server-with-ldap/nginx/server_certs",
  "ca_cert": "$HOME/local-web-server-with-ldap/nginx/server_certs/ca.crt",
  "backup_dir": "$HOME/cert-backups",
  "compose_file": "$HOME/local-web-server-with-ldap/compose.yaml",
  "nginx_service": "nginx.gateway",
  "days": 365,
  "threshold_days": 30
}
```

## Execution Examples
1. Make Scripts Executable

    ```bash
    chmod +x scripts/renew-server-cert.sh ~/internal-ca/sign-server.sh
    ```

2. Force Initial Issuance and Reload

    ```bash
    ./scripts/renew-server-cert.sh ~/internal-ca/cert.config.json --force
    ```

3. Check Expiry Without Forcing Renewal

    ```bash
    ./scripts/renew-server-cert.sh ~/internal-ca/cert.config.json
    ```

4. Verify Installed Certificate and Nginx State

    ```bash
    openssl x509 -in nginx/server_certs/server.crt -noout -dates -ext subjectAltName
    openssl verify -CAfile nginx/server_certs/ca.crt nginx/server_certs/server.crt
    docker compose -f compose.yaml exec -T nginx.gateway nginx -t
    ```

## Cron Scheduling
Add a weekly check outside the repository with an explicit `PATH` and external log redirection:

```cron
HOME=/path/to/user-home
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
15 3 * * 1 $HOME/local-web-server-with-ldap/scripts/renew-server-cert.sh $HOME/internal-ca/cert.config.json >> $HOME/cert-backups/renew.log 2>&1
```

## Pre-Publish Safety Check
```bash
git status --ignored -s
git grep -nE "homenet|/home/|internal-ca" -- . ':!*.example.*' ':!scripts/README.md' || true
```