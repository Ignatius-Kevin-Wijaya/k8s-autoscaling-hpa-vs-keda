#!/usr/bin/env bash
# Kampanye 2 (K2) — install the metric stack, KEDA and the base workload (same on kind and GKE; EKS: K2_PLATFORM).
#
# Usage: [K2_DESIGN=topik-a] scripts/k2/install-stack.sh <images.env>
#   images.env  AUTH_IMAGE, SHIPPING_IMAGE, CARRIER_IMAGE (kind: local tags written by kind-up.sh;
#               GKE: Artifact Registry references with @sha256 digests written by gke/build-push.sh)
#   K2_DESIGN=topik-a (Part 23): no KEDA and no auth-db (not part of that design, §23.10 DQ5); AUTH_IMAGE unused
#   K2_PLATFORM=eks (topik A on EKS, Part 23 v0.5.3): the Prometheus PVC on the k2-gp3 StorageClass
#               (infrastructure/k2/aws/storageclass-gp3.yaml) and, for topik A, metrics-server with the kind chart
#               version (helm/metrics-server-eks-values.yaml). Unset (kind, GKE): nothing changes.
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
DESIGN="${K2_DESIGN:-k2}"
PLATFORM="${K2_PLATFORM:-}"
: "${SHIPPING_IMAGE:?}" "${CARRIER_IMAGE:?}"
[[ "${DESIGN}" == topik-a ]] || : "${AUTH_IMAGE:?}"
CARRIER_DELAY_SCALE="${CARRIER_DELAY_SCALE:-1.0}"

log() { echo "[k2-stack] $(date -u +%H:%M:%S) $*"; }

helm repo add prometheus-community https://prometheus-community.github.io/helm-charts >/dev/null 2>&1 || true
helm repo add kedacore https://kedacore.github.io/charts >/dev/null 2>&1 || true
helm repo update prometheus-community kedacore >/dev/null

kubectl create namespace monitoring --dry-run=client -o yaml | kubectl apply -f - >/dev/null
kubectl create namespace keda --dry-run=client -o yaml | kubectl apply -f - >/dev/null

prom_extra=()
if [[ "${PLATFORM}" == eks ]]; then
  log "StorageClass k2-gp3 (EBS CSI) for the Prometheus PVC"
  kubectl apply -f "${K2}/aws/storageclass-gp3.yaml" >/dev/null
  prom_extra=(--set server.persistentVolume.storageClass=k2-gp3)
fi
log "prometheus chart ${PROMETHEUS_CHART_VERSION} (image ${PROMETHEUS_IMAGE_TAG})"
helm upgrade --install prometheus prometheus-community/prometheus \
  --namespace monitoring --version "${PROMETHEUS_CHART_VERSION}" \
  -f "${K2}/helm/prometheus-values.yaml" \
  --set "server.image.tag=${PROMETHEUS_IMAGE_TAG}" ${prom_extra[@]+"${prom_extra[@]}"} --wait --timeout 10m >/dev/null

log "prometheus-adapter chart ${PROMETHEUS_ADAPTER_CHART_VERSION}"
helm upgrade --install prometheus-adapter prometheus-community/prometheus-adapter \
  --namespace monitoring --version "${PROMETHEUS_ADAPTER_CHART_VERSION}" \
  -f "${K2}/helm/prometheus-adapter-values.yaml" --wait --timeout 10m >/dev/null

if [[ "${PLATFORM}" == eks && "${DESIGN}" == topik-a ]]; then
  # CPU-mati reads the Resource metric and EKS does not deploy metrics-server (Part 23 R21 v0.5.3): the kind chart.
  log "metrics-server chart ${METRICS_SERVER_CHART_VERSION} (EKS, topik A CPU-mati)"
  helm repo add metrics-server https://kubernetes-sigs.github.io/metrics-server/ >/dev/null 2>&1 || true
  helm repo update metrics-server >/dev/null
  helm upgrade --install metrics-server metrics-server/metrics-server \
    --namespace kube-system --version "${METRICS_SERVER_CHART_VERSION}" \
    -f "${K2}/helm/metrics-server-eks-values.yaml" --wait --timeout 10m >/dev/null
  kubectl wait --for=condition=Available apiservice/v1beta1.metrics.k8s.io --timeout=300s >/dev/null
fi

if [[ "${DESIGN}" != topik-a ]]; then
  log "keda chart ${KEDA_CHART_VERSION}"
  helm upgrade --install keda kedacore/keda \
    --namespace keda --version "${KEDA_CHART_VERSION}" \
    -f "${K2}/helm/keda-values.yaml" --wait --timeout 10m >/dev/null
fi

log "base workload (namespace, secrets, auth-db unless topik-a, carrier-mock x5, services; CARRIER_DELAY_SCALE=${CARRIER_DELAY_SCALE})"
kubectl apply -f "${K2}/base/namespace.yaml" >/dev/null
"${ROOT}/scripts/k2/create-secrets.sh"
if [[ "${DESIGN}" != topik-a ]]; then
  sed -e "s|\${POSTGRES_IMAGE}|${POSTGRES_IMAGE}|" "${K2}/base/auth-db.yaml" | kubectl apply -f - >/dev/null
fi
sed -e "s|\${CARRIER_IMAGE}|${CARRIER_IMAGE}|" -e "s|\${CARRIER_DELAY_SCALE}|${CARRIER_DELAY_SCALE}|" \
  "${K2}/base/carrier-mock.yaml" | kubectl apply -f - >/dev/null
kubectl apply -f "${K2}/base/services.yaml" >/dev/null
[[ "${DESIGN}" == topik-a ]] || kubectl rollout status statefulset/auth-db -n ecommerce --timeout=300s >/dev/null
kubectl rollout status deployment/carrier-mock-service -n ecommerce --timeout=300s >/dev/null

apis=(v1beta1.custom.metrics.k8s.io v1beta1.external.metrics.k8s.io)
[[ "${DESIGN}" == topik-a ]] && apis=(v1beta1.custom.metrics.k8s.io)   # the external API is KEDA's
log "waiting for the metrics APIs: ${apis[*]}"
for api in "${apis[@]}"; do
  kubectl wait --for=condition=Available "apiservice/${api}" --timeout=300s >/dev/null
done
log "done (design ${DESIGN}${PLATFORM:+, platform ${PLATFORM}})"
