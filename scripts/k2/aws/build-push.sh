#!/usr/bin/env bash
# Topik A (Part 23 v0.5.3) — push the two service images of the kind gate-3 build to Amazon ECR and write
# <results>/images.env with @sha256 digest references (the counterpart of scripts/k2/gke/build-push.sh).
# Usage: scripts/k2/aws/build-push.sh <results-dir> [carrier-delay-scale]
# Dry-run by default (prints the aws/docker commands); K2_AWS_APPLY=1 executes.
# One build for kind and the cloud (Part 23 R56): the local image of kind-up.sh (k2-local/<svc>:<hash>) is tagged and
# pushed as it is, never rebuilt here; its local image ID is written next to the digest (<VAR>_LOCAL_ID) so gate 7 can
# compare it with <VAR>_ID of the kind images.env. The image is linux/amd64, the architecture of m6a (x86_64).
# ECR repositories are created with immutable tags, so a tag (the content hash) can only ever name one image.
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
require_real AWS_ACCOUNT_ID
RESULTS="${1:?usage: build-push.sh <results-dir> [carrier-delay-scale]}"
SCALE="${2:-1.0}"
REGISTRY="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"
mkdir -p "${RESULTS}"

run bash -c "aws ecr get-login-password --region ${AWS_REGION} | docker login --username AWS --password-stdin ${REGISTRY}"

out="${RESULTS}/images.env"
[[ "${APPLY}" == "1" ]] && : > "${out}"
for svc in shipping-rate-service carrier-mock-service; do
  dir="${ROOT}/backend/services/${svc}"
  repo="${ECR_PREFIX}/${svc}"
  # Same content-hash tag as kind-up.sh, so kind and cloud images of one code state share a tag.
  hash=$(cd "${dir}" && find . -type f ! -path '*/__pycache__/*' ! -name '*.pyc' ! -name '*.db' -print0 \
    | sort -z | xargs -0 cat | tr -d '\r' | sha256sum | cut -c1-12)
  ref="${REGISTRY}/${repo}:${hash}"
  local_ref="k2-local/${svc}:${hash}"
  if [[ "${APPLY}" == "1" ]] && aws ecr describe-repositories --region "${AWS_REGION}" --repository-names "${repo}" &>/dev/null; then
    echo "  ECR repository ${repo} exists"
  else
    run aws ecr create-repository --region "${AWS_REGION}" --repository-name "${repo}" --image-tag-mutability IMMUTABLE
  fi
  local_id=""
  if docker image inspect "${local_ref}" &>/dev/null; then
    local_id=$(docker image inspect -f '{{.Id}}' "${local_ref}")
    run docker tag "${local_ref}" "${ref}"          # the very build that ran in kind
  else
    echo "no local image ${local_ref}: run K2_DESIGN=topik-a scripts/k2/kind-up.sh first (one build, R56)" >&2
    [[ "${APPLY}" == "1" ]] && exit 1
  fi
  run docker push "${ref}"
  var=$(echo "${svc%%-*}" | tr '[:lower:]' '[:upper:]')_IMAGE
  [[ "${svc}" == carrier-mock-service ]] && var=CARRIER_IMAGE
  if [[ "${APPLY}" == "1" ]]; then
    digest=$(aws ecr describe-images --region "${AWS_REGION}" --repository-name "${repo}" \
      --image-ids "imageTag=${hash}" --query 'imageDetails[0].imageDigest' --output text)
    echo "${var}=${REGISTRY}/${repo}@${digest}" >> "${out}"
    echo "${var}_TAG=${hash}" >> "${out}"
    [[ -n "${local_id}" ]] && echo "${var}_LOCAL_ID=${local_id}" >> "${out}"
  else
    echo "  would write ${var}=${REGISTRY}/${repo}@sha256:<digest> to ${out} (local ${local_id:-<none>})"
  fi
done
[[ "${APPLY}" == "1" ]] && echo "CARRIER_DELAY_SCALE=${SCALE}" >> "${out}"
exit 0
