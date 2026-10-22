#!/usr/bin/env bash
# Kampanye 2 (K2) — the unattended runner VM (Part 19 §19.3.8 inventory: e2-micro, Ubuntu LTS,
# pd-standard 20 GB, same zone; the role of K1's ecommerce-vm). Dry-run by default.
# Usage: scripts/k2/gke/runner-vm.sh create|bootstrap|copy
#   create     the VM (no extra service-account scopes beyond what GKE access needs)
#   bootstrap  kubectl, helm (pinned versions), the GKE auth plugin, python3 (stdlib is enough)
#   copy       only what the runner needs: infrastructure/k2, scripts/k2, the three service dirs
#              (never Thesis-*.docx, .env*, keys or experiment-results*)
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
require_real GCP_PROJECT
HELM_VERSION=v4.3.0
case "${1:-}" in
  create)
    run gcloud compute instances create "${RUNNER_VM}" --zone "${GCP_ZONE}" --machine-type "${RUNNER_MACHINE}" \
      --image-family ubuntu-2404-lts-amd64 --image-project ubuntu-os-cloud \
      --boot-disk-type pd-standard --boot-disk-size 20GB \
      --scopes https://www.googleapis.com/auth/cloud-platform
    ;;
  bootstrap)
    run gcloud compute ssh "${RUNNER_VM}" --zone "${GCP_ZONE}" --command "set -e;
      sudo apt-get update -qq && sudo apt-get install -y -qq python3 apt-transport-https ca-certificates gnupg curl;
      sudo snap install google-cloud-cli --classic || true;
      sudo apt-get install -y -qq google-cloud-cli-gke-gcloud-auth-plugin kubectl || true;
      curl -fsSLo /tmp/helm.tgz https://get.helm.sh/helm-${HELM_VERSION}-linux-amd64.tar.gz;
      curl -fsSLo /tmp/helm.sha https://get.helm.sh/helm-${HELM_VERSION}-linux-amd64.tar.gz.sha256sum;
      echo \"\$(awk '{print \$1}' /tmp/helm.sha)  /tmp/helm.tgz\" | sha256sum -c -;
      tar xzf /tmp/helm.tgz -C /tmp linux-amd64/helm && sudo install -m 0755 /tmp/linux-amd64/helm /usr/local/bin/helm;
      gcloud container clusters get-credentials ${CLUSTER} --zone ${GCP_ZONE}"
    ;;
  copy)
    run gcloud compute ssh "${RUNNER_VM}" --zone "${GCP_ZONE}" --command "mkdir -p ~/e-commerce/backend/services"
    run gcloud compute scp --zone "${GCP_ZONE}" --recurse "${ROOT}/infrastructure" "${ROOT}/scripts" "${RUNNER_VM}:~/e-commerce/"
    for svc in auth-service shipping-rate-service carrier-mock-service; do
      run gcloud compute scp --zone "${GCP_ZONE}" --recurse "${ROOT}/backend/services/${svc}" "${RUNNER_VM}:~/e-commerce/backend/services/"
    done
    ;;
  *) echo "usage: runner-vm.sh create|bootstrap|copy" >&2; exit 1 ;;
esac
