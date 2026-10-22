#!/usr/bin/env bash
# Kampanye 2 (K2) — bring every node pool to 1 node (up) or 0 nodes (down) between stages
# (Part 19 §19.3.8: allowed because N2D runs only on AMD Milan; the control plane stays, so versions
# and configuration do not change). Dry-run by default; K2_GKE_APPLY=1 executes.
# Usage: scripts/k2/gke/scale-pools.sh up|down
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
require_real GCP_PROJECT
case "${1:-}" in
  up) n=1 ;;
  down) n=0 ;;
  *) echo "usage: scale-pools.sh up|down" >&2; exit 1 ;;
esac
for p in default-pool sut load deps; do
  run gcloud container clusters resize "${CLUSTER}" --zone "${GCP_ZONE}" --node-pool "${p}" --num-nodes "${n}" --quiet
done
