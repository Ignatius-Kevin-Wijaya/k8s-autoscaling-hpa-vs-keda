#!/usr/bin/env bash
# Kampanye 2 (K2) — local kind cluster for gate 3 (run inside WSL, from the repository root).
#
# Usage: scripts/k2/kind-up.sh [results-dir]      (default experiment-results-k2-kind)
#   1. kind cluster "k2" from infrastructure/k2/kind/kind-config.yaml with the pinned node image
#   2. CPU set per node container (sut 0-7, load 8-9, deps 10-11, infra 12-15, control plane
#      16-23; BELUM BERBASIS, indicative only: WSL hides the P/E cores of the laptop CPU)
#   3. the three service images built from the working tree and loaded into the nodes (the kind
#      counterpart of the GKE pre-pull); references go to <results-dir>/images.env
#   4. scripts/k2/install-stack.sh
# Numbers measured on this cluster are never thesis data (Part 19 §19.12.3).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "${ROOT}"
K2=infrastructure/k2
RESULTS="${1:-experiment-results-k2-kind}"
# shellcheck source=../../infrastructure/k2/versions.env
source "${K2}/versions.env"
mkdir -p "${RESULTS}"
log() { echo "[k2-kind] $(date -u +%H:%M:%S) $*"; }

if ! kind get clusters 2>/dev/null | grep -qx k2; then
  log "creating cluster k2 (${KIND_NODE_IMAGE%@*})"
  kind create cluster --config "${K2}/kind/kind-config.yaml" --image "${KIND_NODE_IMAGE}" --wait 5m
fi
kubectl config use-context kind-k2 >/dev/null

declare -A CPUSET=([sut]=0-7 [load]=8-9 [deps]=10-11 [infra]=12-15)
for node in $(kubectl get nodes -o name | sed 's|node/||'); do
  pool=$(kubectl get node "${node}" -o jsonpath="{.metadata.labels['k2-pool']}")
  set_cpus="${CPUSET[${pool:-control-plane}]:-16-23}"
  docker update --cpuset-cpus "${set_cpus}" "${node}" >/dev/null
  log "node ${node} pool=${pool:-control-plane} cpuset=${set_cpus}"
done

# Image tag = content hash of the service directory (working tree, CRLF-insensitive), so a code
# change always yields a new tag and an unchanged service keeps its tag across rebuilds.
: > "${RESULTS}/images.env"
for svc in auth-service shipping-rate-service carrier-mock-service; do
  dir="backend/services/${svc}"
  hash=$(cd "${dir}" && find . -type f ! -path '*/__pycache__/*' ! -name '*.pyc' ! -name '*.db' -print0 \
    | sort -z | xargs -0 cat | tr -d '\r' | sha256sum | cut -c1-12)
  ref="k2-local/${svc}:${hash}"
  if ! docker image inspect "${ref}" &>/dev/null; then
    log "building ${ref}"
    docker build -q -t "${ref}" "${dir}" >/dev/null
  fi
  kind load docker-image "${ref}" --name k2 >/dev/null
  id=$(docker image inspect -f '{{.Id}}' "${ref}")
  var=$(echo "${svc%%-*}" | tr '[:lower:]' '[:upper:]')_IMAGE
  [[ "${svc}" == carrier-mock-service ]] && var=CARRIER_IMAGE
  echo "${var}=${ref}" >> "${RESULTS}/images.env"
  echo "${var}_ID=${id}" >> "${RESULTS}/images.env"
  log "${svc}: ${ref} (${id:7:12}) loaded"
done
echo "CARRIER_DELAY_SCALE=${CARRIER_DELAY_SCALE:-1.0}" >> "${RESULTS}/images.env"

scripts/k2/install-stack.sh "${RESULTS}/images.env"
log "cluster ready; images in ${RESULTS}/images.env"
