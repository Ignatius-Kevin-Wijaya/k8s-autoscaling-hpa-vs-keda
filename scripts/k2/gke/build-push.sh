#!/usr/bin/env bash
# Kampanye 2 (K2) — build the three service images, push them to Artifact Registry and write
# <results>/images.env with @sha256 digest references (Part 19 §19.3.8, §19.3.10).
# Usage: [K2_DESIGN=topik-a] scripts/k2/gke/build-push.sh <results-dir> [carrier-delay-scale]
# Dry-run by default (prints the gcloud/docker commands); K2_GKE_APPLY=1 executes them.
# One build for kind and GKE (Part 23 R56): when the local image of kind-up.sh (k2-local/<svc>:<hash>) exists it is
# tagged and pushed as it is, not rebuilt; its local image ID is written next to the digest (<VAR>_LOCAL_ID) so
# gate 7 can compare it with <VAR>_ID of the kind images.env. K2_DESIGN=topik-a pushes shipping + carrier-mock only.
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
require_real GCP_PROJECT
RESULTS="${1:?usage: build-push.sh <results-dir> [carrier-delay-scale]}"
SCALE="${2:-1.0}"
REGISTRY="${GCP_REGION}-docker.pkg.dev/${GCP_PROJECT}/${AR_REPO}"
mkdir -p "${RESULTS}"

run gcloud artifacts repositories create "${AR_REPO}" --repository-format docker --location "${GCP_REGION}"
run gcloud auth configure-docker "${GCP_REGION}-docker.pkg.dev" --quiet

out="${RESULTS}/images.env"
[[ "${APPLY}" == "1" ]] && : > "${out}"
services=(auth-service shipping-rate-service carrier-mock-service)
[[ "${K2_DESIGN:-k2}" == topik-a ]] && services=(shipping-rate-service carrier-mock-service)
for svc in "${services[@]}"; do
  dir="${ROOT}/backend/services/${svc}"
  # Same content-hash tag as kind-up.sh, so kind and GKE images of one code state share a tag.
  hash=$(cd "${dir}" && find . -type f ! -path '*/__pycache__/*' ! -name '*.pyc' ! -name '*.db' -print0 \
    | sort -z | xargs -0 cat | tr -d '\r' | sha256sum | cut -c1-12)
  ref="${REGISTRY}/${svc}:${hash}"
  local_ref="k2-local/${svc}:${hash}"
  local_id=""
  if docker image inspect "${local_ref}" &>/dev/null; then
    local_id=$(docker image inspect -f '{{.Id}}' "${local_ref}")
    run docker tag "${local_ref}" "${ref}"          # the very build that ran in kind
  else
    run docker build -t "${ref}" "${dir}"
  fi
  run docker push "${ref}"
  var=$(echo "${svc%%-*}" | tr '[:lower:]' '[:upper:]')_IMAGE
  [[ "${svc}" == carrier-mock-service ]] && var=CARRIER_IMAGE
  if [[ "${APPLY}" == "1" ]]; then
    digest=$(gcloud artifacts docker images describe "${ref}" --format 'value(image_summary.digest)')
    echo "${var}=${REGISTRY}/${svc}@${digest}" >> "${out}"
    echo "${var}_TAG=${hash}" >> "${out}"
    [[ -n "${local_id}" ]] && echo "${var}_LOCAL_ID=${local_id}" >> "${out}"
  else
    echo "  would write ${var}=${REGISTRY}/${svc}@sha256:<digest> to ${out}"
  fi
done
[[ "${APPLY}" == "1" ]] && echo "CARRIER_DELAY_SCALE=${SCALE}" >> "${out}"
exit 0
