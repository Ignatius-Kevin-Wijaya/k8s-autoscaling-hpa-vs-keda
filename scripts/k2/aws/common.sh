#!/usr/bin/env bash
# Shared by scripts/k2/aws/*.sh (topik A on EKS, Part 23 v0.5.3). Every aws/eksctl call goes through `run` (or
# `capture`), which only PRINTS the command unless K2_AWS_APPLY=1: the scripts are dry-run by default (no cloud command
# and no cost before the owner approves a stage, Part 23 §23.1.1). The dry-run never calls AWS, not even read-only.
set -euo pipefail
AWS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "${AWS_DIR}/../../.." && pwd)"
ENV_FILE="${K2_AWS_ENV:-${AWS_DIR}/aws.env}"
[[ -f "${ENV_FILE}" ]] || ENV_FILE="${AWS_DIR}/aws.env.example"
set -a
# shellcheck disable=SC1090
source "${ENV_FILE}"
# shellcheck source=../../../infrastructure/k2/versions.env
source "${ROOT}/infrastructure/k2/versions.env"
set +a
APPLY="${K2_AWS_APPLY:-0}"
PYTHON="${PYTHON:-python3}"

run() {
  printf '+'; printf ' %q' "$@"; printf '\n'
  if [[ "${APPLY}" == "1" ]]; then
    "$@"
  fi
}

# capture PLACEHOLDER cmd...: the command's stdout when applying, "<PLACEHOLDER>" in the dry-run (command on stderr).
capture() {
  local placeholder=$1; shift
  { printf '+'; printf ' %q' "$@"; printf '\n'; } >&2
  if [[ "${APPLY}" == "1" ]]; then
    "$@"
  else
    echo "<${placeholder}>"
  fi
}

# record FILE cmd...: write the command's stdout to FILE when applying (gate-1 records).
record() {
  local file=$1; shift
  printf '+'; printf ' %q' "$@"; printf ' > %s\n' "${file}"
  if [[ "${APPLY}" == "1" ]]; then
    "$@" > "${file}"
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

# credit_guard: called before every command that starts billed resources (cluster, node groups up, runner VM), never
# before scaling down, stopping or deleting. Reads the account plan from the Free Tier API (us-east-1, as used on
# 2026-10-30) and stops unless the plan is EXPECTED_PLAN, ACTIVE, with at least MIN_CREDITS_USD of credits left
# (Part 24 §24.15). On 2026-10-30 the ladder ran three hours on an account whose credits had expired that morning
# (§24.14.6). The API showed 0 credits by 03:50 UTC; it was not read before the cluster was created at 01:04, so
# whether this check would have stopped it then is not known. Fails closed: an API error stops too.
credit_guard() {
  require_real EXPECTED_PLAN MIN_CREDITS_USD
  local state plan status credits expiry
  state=$(capture "plan-state" aws freetier get-account-plan-state --region us-east-1 \
    --query '[accountPlanType,accountPlanStatus,accountPlanRemainingCredits.amount,accountPlanExpirationDate]' \
    --output text) || { echo "credit guard: STOP, the Free Tier API call failed; nothing was started." >&2; exit 1; }
  [[ "${APPLY}" == "1" ]] || return 0
  read -r plan status credits expiry <<< "${state}"
  echo "credit guard: plan ${plan}, status ${status}, credits ${credits} USD, plan expires ${expiry}" \
    "(needed: ${EXPECTED_PLAN}, ACTIVE, >= ${MIN_CREDITS_USD} USD)" >&2
  if [[ "${plan}" != "${EXPECTED_PLAN}" || "${status}" != "ACTIVE" ]] \
    || ! awk -v c="${credits}" -v m="${MIN_CREDITS_USD}" 'BEGIN { exit !(c + 0 >= m + 0) }'; then
    echo "credit guard: STOP, nothing was started. Check Billing > Credits and Part 24 §24.15 first." >&2
    exit 1
  fi
}

# The eksctl config of infrastructure/k2/aws/eksctl-cluster.yaml with the values of aws.env and versions.env.
render_cluster_config() {
  "${PYTHON}" - "${ROOT}" <<'PY'
import os
import sys
sys.path.insert(0, os.path.join(sys.argv[1], "scripts", "k2"))
import k2lib
keys = ("CLUSTER", "AWS_REGION", "K8S_MINOR", "CLUSTER_AZ_1", "CLUSTER_AZ_2", "NODE_AZ", "AMI_FAMILY",
        "INFRA_TYPE", "SUT_TYPE", "LOAD_TYPE", "DEPS_TYPE")
values = {k: os.environ[k] for k in keys}
if values["NODE_AZ"] not in (values["CLUSTER_AZ_1"], values["CLUSTER_AZ_2"]):
    sys.exit("NODE_AZ must be CLUSTER_AZ_1 or CLUSTER_AZ_2")
print(k2lib.render(k2lib.K2_DIR / "aws" / "eksctl-cluster.yaml", **values), end="")
PY
}

NODEGROUPS=(infra sut load deps)
