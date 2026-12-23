#!/usr/bin/env bash
set -euo pipefail

config_path="${1:?Usage: $0 <config.json> [--force]}"
force_mode="${2:-}"

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
repo_dir="$(cd -- "$script_dir/.." && pwd)"

eval "$(python3 - "$config_path" "$repo_dir" << 'PY'
import json
import os
import shlex
import sys

config_path, repo_root = sys.argv[1], sys.argv[2]
with open(config_path, encoding="utf-8") as config_file:
    cert_config = json.load(config_file)

domain_names = [
    domain.strip()
    for domain in cert_config.get("domains", [])
    if domain.strip()
]
if not domain_names:
    raise SystemExit("domains must not be empty")

sign_script_path = cert_config.get("sign_script", "")
if not sign_script_path:
    raise SystemExit("sign_script is required")

cert_dir = cert_config.get("cert_dir", os.path.join(repo_root, "nginx", "server_certs"))
ca_cert_path = cert_config.get("ca_cert", os.path.join(cert_dir, "ca.crt"))
backup_dir = cert_config.get("backup_dir", os.path.join(os.path.dirname(repo_root), "cert-backups"))
compose_file = cert_config.get("compose_file", os.path.join(repo_root, "compose.yaml"))
nginx_service = cert_config.get("nginx_service", "nginx")
threshold_days = int(cert_config.get("threshold_days", 30))

exported_values = {
    "PRIMARY_DOMAIN": domain_names[0],
    "SIGN_SCRIPT": sign_script_path,
    "CERT_DIR": cert_dir,
    "CA_CERT": ca_cert_path,
    "BACKUP_DIR": backup_dir,
    "COMPOSE_FILE": compose_file,
    "NGINX_SERVICE": nginx_service,
    "THRESHOLD_DAYS": str(threshold_days),
    "DOMAINS_JSON": json.dumps(domain_names),
}
for env_key, env_val in exported_values.items():
    print(f"{env_key}={shlex.quote(env_val)}")
PY
)"

server_crt_path="$CERT_DIR/server.crt"
server_key_path="$CERT_DIR/server.key"
threshold_seconds=$((THRESHOLD_DAYS * 86400))

if [[ "$force_mode" != "--force" && -s "$server_crt_path" ]]; then
  if openssl x509 -in "$server_crt_path" -checkend "$threshold_seconds" >/dev/null 2>&1; then
    echo "server.crt has >${THRESHOLD_DAYS} days remaining; skipping."
    exit 0
  fi
fi

work_dir="$(mktemp -d)"
trap 'rm -rf "$work_dir"' EXIT

python3 - "$PRIMARY_DOMAIN" "$DOMAINS_JSON" "$work_dir/san.cnf" << 'PY'
import json
import sys

primary_domain, domains_json, san_conf_path = sys.argv[1], sys.argv[2], sys.argv[3]
domain_names = json.loads(domains_json)

san_lines = [
    "[req]",
    "default_bits = 2048",
    "prompt = no",
    "default_md = sha256",
    "req_extensions = req_ext",
    "distinguished_name = dn",
    "",
    "[dn]",
    f"CN = {primary_domain}",
    "",
    "[req_ext]",
    "subjectAltName = @alt_names",
    "",
    "[alt_names]",
]
for san_index, domain_name in enumerate(domain_names, start=1):
    san_lines.append(f"DNS.{san_index} = {domain_name}")

with open(san_conf_path, "w", encoding="utf-8") as san_file:
    san_file.write("\n".join(san_lines) + "\n")
PY

openssl req -newkey rsa:2048 -nodes \
  -keyout "$work_dir/server.key.new" \
  -out "$work_dir/server.csr" \
  -config "$work_dir/san.cnf"

"$SIGN_SCRIPT" "$work_dir/server.csr" "$work_dir/server.crt.new" "$config_path"

[[ -s "$CA_CERT" ]] || { echo "CA cert not found: $CA_CERT" >&2; exit 1; }
openssl verify -CAfile "$CA_CERT" "$work_dir/server.crt.new" >/dev/null
openssl x509 -in "$work_dir/server.crt.new" -noout -text | grep -q "DNS:${PRIMARY_DOMAIN}"

backup_timestamp="$(date +%Y%m%d-%H%M%S)"
mkdir -p "$CERT_DIR" "$BACKUP_DIR/$backup_timestamp"
for cert_file in "$server_crt_path" "$server_key_path"; do
  [[ -e "$cert_file" ]] && cp -p "$cert_file" "$BACKUP_DIR/$backup_timestamp/"
done

install -m 600 "$work_dir/server.key.new" "$server_key_path"
install -m 644 "$work_dir/server.crt.new" "$server_crt_path"

docker compose -f "$COMPOSE_FILE" exec -T "$NGINX_SERVICE" nginx -t
docker compose -f "$COMPOSE_FILE" exec -T "$NGINX_SERVICE" nginx -s reload

echo "Renewed and reloaded certificate for ${PRIMARY_DOMAIN}."
