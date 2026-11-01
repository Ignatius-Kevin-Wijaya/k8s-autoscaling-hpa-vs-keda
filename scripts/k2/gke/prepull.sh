#!/usr/bin/env bash
# Kampanye 2 (K2) — pre-pull every workload image onto every node, then remove the pre-pull
# DaemonSet before the first run of the session (Part 19 §19.3.10: digest + IfNotPresent; the
# DaemonSet must be gone so `sut` holds only test pods and system DaemonSets, DQ4).
# Usage: scripts/k2/gke/prepull.sh <images.env>        (kubectl must point at the K2 cluster)
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
# shellcheck source=../../../infrastructure/k2/versions.env
source "${ROOT}/infrastructure/k2/versions.env"
# shellcheck disable=SC1090
source "${1:?usage: prepull.sh <images.env>}"

containers=""
i=0
# Topik A (K2_DESIGN=topik-a, Part 23) has no auth-service and no auth-db: their images are not pulled.
images=("${AUTH_IMAGE:-}" "${SHIPPING_IMAGE}" "${CARRIER_IMAGE}" "${K6_IMAGE}" "${POSTGRES_IMAGE}")
[[ "${K2_DESIGN:-k2}" == topik-a ]] && images=("${SHIPPING_IMAGE}" "${CARRIER_IMAGE}" "${K6_IMAGE}")
for img in "${images[@]}"; do
  [[ -n "${img}" ]] || continue
  containers+="
        - name: pull-${i}
          image: ${img}
          imagePullPolicy: IfNotPresent
          command: [\"sh\", \"-c\", \"true\"]
          resources: {requests: {cpu: 10m, memory: 16Mi}}"
  i=$((i + 1))
done

cat <<EOF | kubectl apply -f -
apiVersion: apps/v1
kind: DaemonSet
metadata:
  name: k2-prepull
  namespace: kube-system
spec:
  selector:
    matchLabels: {app: k2-prepull}
  template:
    metadata:
      labels: {app: k2-prepull}
    spec:
      tolerations:
        - operator: Exists
      initContainers:${containers}
      containers:
        - name: done
          image: ${K6_IMAGE}
          command: ["sh", "-c", "sleep 3600"]
          resources: {requests: {cpu: 10m, memory: 16Mi}}
EOF
kubectl rollout status daemonset/k2-prepull -n kube-system --timeout=900s
kubectl delete daemonset k2-prepull -n kube-system --wait=true
kubectl wait --for=delete pod -l app=k2-prepull -n kube-system --timeout=300s || true
echo "[k2-prepull] images present on every node; DaemonSet removed"
