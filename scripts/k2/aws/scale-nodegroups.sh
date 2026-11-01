#!/usr/bin/env bash
# Topik A (Part 23 v0.5.4) — bring every managed node group to 1 node (up) or 0 nodes (down) between stages and between
# campaign sessions (P2, Part 24 I-13; the counterpart of scripts/k2/gke/scale-pools.sh). The control plane stays, so the
# configuration stays; a scaled-up node is a new instance of the same launch template and AMI release (managed node
# groups are not upgraded with the control plane, EKS "Kubernetes version lifecycle", read 2026-10-29), with a new boot
# volume, so the images are pre-pulled again (run-campaign-vm.sh). Plain AWS CLI, so the runner VM needs no eksctl.
# Dry-run by default; K2_AWS_APPLY=1 executes.
# Usage: scripts/k2/aws/scale-nodegroups.sh up|down
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
case "${1:-}" in
  up) n=1; credit_guard ;;
  down) n=0 ;;
  *) echo "usage: scale-nodegroups.sh up|down" >&2; exit 1 ;;
esac
for ng in "${NODEGROUPS[@]}"; do
  run aws eks update-nodegroup-config --region "${AWS_REGION}" --cluster-name "${CLUSTER}" --nodegroup-name "${ng}" \
    --scaling-config "minSize=0,maxSize=1,desiredSize=${n}"
done
for ng in "${NODEGROUPS[@]}"; do
  run aws eks wait nodegroup-active --region "${AWS_REGION}" --cluster-name "${CLUSTER}" --nodegroup-name "${ng}"
done
