#!/usr/bin/env bash
# Kampanye 2 (K2) — the unattended runner VM (Part 19 §19.3.8 inventory: e2-micro, Ubuntu LTS,
# pd-standard 20 GB, same zone; the role of K1's ecommerce-vm). Dry-run by default.
# Usage: scripts/k2/gke/runner-vm.sh create|bootstrap|copy
#   create     the VM (no extra service-account scopes beyond what GKE access needs)
#   bootstrap  gcloud + the GKE auth plugin from Google's apt repository, kubectl and helm (pinned,
#              checksum-verified), python3 (stdlib is enough); every step fails loudly (v0.8.3, m-3)
#   copy       only what the runner needs: infrastructure/k2, scripts/k2, the three service dirs
#              (never Thesis-*.docx, .env*, keys or experiment-results*)
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
require_real GCP_PROJECT
HELM_VERSION=v4.3.0
KUBECTL_VERSION=v1.35.9   # same client as gate 3 (Part 21 §21.1); checksum-verified from dl.k8s.io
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
      curl -fsSL https://packages.cloud.google.com/apt/doc/apt-key.gpg | sudo gpg --dearmor --yes -o /usr/share/keyrings/cloud.google.gpg;
      echo 'deb [signed-by=/usr/share/keyrings/cloud.google.gpg] https://packages.cloud.google.com/apt cloud-sdk main' | sudo tee /etc/apt/sources.list.d/google-cloud-sdk.list;
      sudo apt-get update -qq && sudo apt-get install -y -qq google-cloud-cli google-cloud-cli-gke-gcloud-auth-plugin;
      curl -fsSLo /tmp/kubectl https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/linux/amd64/kubectl;
      curl -fsSLo /tmp/kubectl.sha256 https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/linux/amd64/kubectl.sha256;
      echo \"\$(cat /tmp/kubectl.sha256)  /tmp/kubectl\" | sha256sum -c -;
      sudo install -m 0755 /tmp/kubectl /usr/local/bin/kubectl;
      curl -fsSLo /tmp/helm.tgz https://get.helm.sh/helm-${HELM_VERSION}-linux-amd64.tar.gz;
      curl -fsSLo /tmp/helm.sha https://get.helm.sh/helm-${HELM_VERSION}-linux-amd64.tar.gz.sha256sum;
      echo \"\$(awk '{print \$1}' /tmp/helm.sha)  /tmp/helm.tgz\" | sha256sum -c -;
      tar xzf /tmp/helm.tgz -C /tmp linux-amd64/helm && sudo install -m 0755 /tmp/linux-amd64/helm /usr/local/bin/helm;
      gcloud container clusters get-credentials ${CLUSTER} --zone ${GCP_ZONE};
      kubectl version --client; gke-gcloud-auth-plugin --version; helm version --short; python3 --version"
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
