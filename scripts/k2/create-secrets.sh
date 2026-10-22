#!/usr/bin/env bash
# Kampanye 2 (K2) — create the three secrets the workload reads, with fresh random values.
# Values never touch the repository or the results; an existing secret is kept (idempotent), so the
# auth-db password and the stored users stay valid across re-installs.
set -euo pipefail
NS=ecommerce

exists() { kubectl get secret "$1" -n "${NS}" &>/dev/null; }
rand() { head -c 32 /dev/urandom | od -An -tx1 | tr -d ' \n'; }

if ! exists auth-db-secrets; then
  db_password=$(rand)
  kubectl create secret generic auth-db-secrets -n "${NS}" \
    --from-literal=username=auth_user --from-literal=password="${db_password}" >/dev/null
  kubectl create secret generic auth-secrets -n "${NS}" \
    --from-literal=database-url="postgresql+asyncpg://auth_user:${db_password}@auth-db:5432/auth_db" \
    --from-literal=jwt-secret="$(rand)" >/dev/null
  unset db_password
fi
if ! exists gateway-secrets; then
  kubectl create secret generic gateway-secrets -n "${NS}" \
    --from-literal=internal-gateway-secret="$(rand)" >/dev/null
fi
echo "[k2-secrets] auth-db-secrets, auth-secrets, gateway-secrets present in ${NS}"
