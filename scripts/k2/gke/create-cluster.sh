#!/usr/bin/env bash
# Kampanye 2 (K2) — create the GKE Standard zonal cluster and its four node pools (Part 19 §19.3.8).
# Dry-run by default (prints the gcloud commands); K2_GKE_APPLY=1 executes them.
#
# Every non-default setting is the §19.3.8 list ("Bawaan GKE yang diubah saat pembuatan klaster",
# checked against the gcloud reference 2026-10-20/21):
#   --num-nodes 1 for the default pool (bawaan 3); --release-channel=None with a static
#   --cluster-version and --no-enable-autoupgrade; --no-enable-managed-prometheus (on by default from
#   1.27); --logging=SYSTEM --monitoring=SYSTEM written out; --min-cpu-platform and --image-type on
#   every pool. Boot disks stay at the platform default (pd-balanced, 100 GB). Pools are labelled and
#   tainted k2-pool=<pool> (the default pool cannot be renamed, so manifests never use
#   cloud.google.com/gke-nodepool). infra = the default pool, without a taint.
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
require_real GCP_PROJECT GKE_VERSION

run gcloud config set project "${GCP_PROJECT}"
run gcloud container clusters create "${CLUSTER}" \
  --zone "${GCP_ZONE}" \
  --cluster-version "${GKE_VERSION}" --release-channel None --no-enable-autoupgrade ${AUTOREPAIR_FLAG} \
  --num-nodes 1 --machine-type "${INFRA_MACHINE}" \
  --min-cpu-platform "${MIN_CPU_PLATFORM}" --image-type "${IMAGE_TYPE}" \
  --node-labels k2-pool=infra \
  --no-enable-managed-prometheus --logging SYSTEM --monitoring SYSTEM

pool() {
  local name=$1 machine=$2
  run gcloud container node-pools create "${name}" --cluster "${CLUSTER}" --zone "${GCP_ZONE}" \
    --node-version "${GKE_VERSION}" --no-enable-autoupgrade ${AUTOREPAIR_FLAG} \
    --num-nodes 1 --machine-type "${machine}" \
    --min-cpu-platform "${MIN_CPU_PLATFORM}" --image-type "${IMAGE_TYPE}" \
    --node-labels "k2-pool=${name}" --node-taints "k2-pool=${name}:NoSchedule"
}
pool sut "${SUT_MACHINE}"
pool load "${LOAD_MACHINE}"
pool deps "${DEPS_MACHINE}"

run gcloud container clusters get-credentials "${CLUSTER}" --zone "${GCP_ZONE}"
# Gate-1 records (written next to the results, not to the repository).
run gcloud container clusters describe "${CLUSTER}" --zone "${GCP_ZONE}" --format json
run gcloud container node-pools list --cluster "${CLUSTER}" --zone "${GCP_ZONE}" --format json
