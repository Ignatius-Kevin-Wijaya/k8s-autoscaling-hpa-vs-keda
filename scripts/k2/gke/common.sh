#!/usr/bin/env bash
# Shared by scripts/k2/gke/*.sh. Every gcloud call goes through `run`, which only PRINTS the command
# unless K2_GKE_APPLY=1: the scripts are dry-run by default (gate 3 runs them that way; no cloud
# command and no cost before the owner starts gate 4).
set -euo pipefail
GKE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "${GKE_DIR}/../../.." && pwd)"
ENV_FILE="${K2_GKE_ENV:-${GKE_DIR}/gke.env}"
[[ -f "${ENV_FILE}" ]] || ENV_FILE="${GKE_DIR}/gke.env.example"
# shellcheck disable=SC1090
source "${ENV_FILE}"
# shellcheck source=../../../infrastructure/k2/versions.env
source "${ROOT}/infrastructure/k2/versions.env"
APPLY="${K2_GKE_APPLY:-0}"

run() {
  printf '+'; printf ' %q' "$@"; printf '\n'
  if [[ "${APPLY}" == "1" ]]; then
    "$@"
  fi
}

require_real() {
  if [[ "${APPLY}" == "1" ]]; then
    for v in "$@"; do
      if [[ "${!v}" == REPLACE_ME* || -z "${!v}" ]]; then
        echo "set ${v} in ${ENV_FILE} first" >&2
        exit 1
      fi
    done
  fi
}
