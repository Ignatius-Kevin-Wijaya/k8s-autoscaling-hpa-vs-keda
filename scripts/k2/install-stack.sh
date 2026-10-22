#!/usr/bin/env bash
# Kampanye 2 (K2) — install the metric stack, KEDA and the base workload (same on kind and GKE).
#
# Usage: scripts/k2/install-stack.sh <images.env>
#   images.env  AUTH_IMAGE, SHIPPING_IMAGE, CARRIER_IMAGE (kind: local tags written by kind-up.sh;
#               GKE: Artifact Registry references with @sha256 digests written by gke/build-push.sh)
#
# Versions come from infrastructure/k2/versions.env only. The script is idempotent (helm upgrade
# --install, kubectl apply) and writes what it installed to <results>/stack-versions.json when
# K2_RESULTS_DIR is set.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
K2="${ROOT}/infrastructure/k2"
IMAGES_ENV="${1:?usage: install-stack.sh <images.env>}"
# shellcheck source=../../infrastructure/k2/versions.env
source "${K2}/versions.env"
# shellcheck disable=SC1090
source "${IMAGES_ENV}"
: "${AUTH_IMAGE:?}" "${SHIPPING_IMAGE:?}" "${CARRIER_IMAGE:?}"
CARRIER_DELAY_SCALE="${CARRIER_DELAY_SCALE:-1.0}"

log() { echo "[k2-stack] $(date -u +%H:%M:%S) $*"; }

helm repo add prometheus-community https://prometheus-community.github.io/helm-charts >/dev/null 2>&1 || true
helm repo add kedacore https://kedacore.github.io/charts >/dev/null 2>&1 || true
helm repo update prometheus-community kedacore >/dev/null

kubectl create namespace monitoring --dry-run=client -o yaml | kubectl apply -f - >/dev/null
kubectl create namespace keda --dry-run=client -o yaml | kubectl apply -f - >/dev/null

log "prometheus chart ${PROMETHEUS_CHART_VERSION} (image ${PROMETHEUS_IMAGE_TAG})"
helm upgrade --install prometheus prometheus-community/prometheus \
  --namespace monitoring --version "${PROMETHEUS_CHART_VERSION}" \
  -f "${K2}/helm/prometheus-values.yaml" \
  --set "server.image.tag=${PROMETHEUS_IMAGE_TAG}" --wait --timeout 10m >/dev/null

log "prometheus-adapter chart ${PROMETHEUS_ADAPTER_CHART_VERSION}"
helm upgrade --install prometheus-adapter prometheus-community/prometheus-adapter \
  --namespace monitoring --version "${PROMETHEUS_ADAPTER_CHART_VERSION}" \
  -f "${K2}/helm/prometheus-adapter-values.yaml" --wait --timeout 10m >/dev/null

log "keda chart ${KEDA_CHART_VERSION}"
helm upgrade --install keda kedacore/keda \
  --namespace keda --version "${KEDA_CHART_VERSION}" \
  -f "${K2}/helm/keda-values.yaml" --wait --timeout 10m >/dev/null

log "base workload (namespace, secrets, auth-db, carrier-mock x5, services; CARRIER_DELAY_SCALE=${CARRIER_DELAY_SCALE})"
kubectl apply -f "${K2}/base/namespace.yaml" >/dev/null
"${ROOT}/scripts/k2/create-secrets.sh"
sed -e "s|\${POSTGRES_IMAGE}|${POSTGRES_IMAGE}|" "${K2}/base/auth-db.yaml" | kubectl apply -f - >/dev/null
sed -e "s|\${CARRIER_IMAGE}|${CARRIER_IMAGE}|" -e "s|\${CARRIER_DELAY_SCALE}|${CARRIER_DELAY_SCALE}|" \
  "${K2}/base/carrier-mock.yaml" | kubectl apply -f - >/dev/null
kubectl apply -f "${K2}/base/services.yaml" >/dev/null
kubectl rollout status statefulset/auth-db -n ecommerce --timeout=300s >/dev/null
kubectl rollout status deployment/carrier-mock-service -n ecommerce --timeout=300s >/dev/null

log "waiting for the custom and external metrics APIs"
for api in v1beta1.custom.metrics.k8s.io v1beta1.external.metrics.k8s.io; do
  kubectl wait --for=condition=Available "apiservice/${api}" --timeout=300s >/dev/null
done
log "done"
