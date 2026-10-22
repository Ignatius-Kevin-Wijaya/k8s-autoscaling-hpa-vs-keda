#!/usr/bin/env bash
# Kampanye 2 (K2) — add a "no_upgrades" maintenance exclusion that covers one active stage (ladder, pilot or a
# campaign part), Part 19 §19.3.8 v0.8.3 (red-team M-6). Dry-run by default; K2_GKE_APPLY=1 executes.
# Facts (GKE "Maintenance windows and exclusions" and `gcloud container clusters update`, checked 2026-10-22):
#   - a cluster without a release channel can only use the "No upgrades" scope; it blocks control-plane patch
#     upgrades, cannot exceed 90 days (recommended under 30), at most three at a time, and must leave >= 48 h of
#     maintenance availability in a 92-day rolling window;
#   - exclusions are added with `clusters update` (not `create`).
# Rule [DEC]: one exclusion per stage, each <= 30 days (the documented recommendation); a longer campaign is
# split at a day without runs. A version change that happens anyway is caught per run by DQ8.
# Usage: scripts/k2/gke/maintenance-exclusion.sh NAME START END     (UTC, e.g. 2026-11-02T00:00:00Z)
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
require_real GCP_PROJECT
NAME="${1:?usage: maintenance-exclusion.sh NAME START END}"
START="${2:?START}"
END="${3:?END}"
if ! python3 - "${START}" "${END}" <<'PY'
import sys
from datetime import datetime
start, end = (datetime.fromisoformat(x.replace("Z", "+00:00")) for x in sys.argv[1:3])
days = (end - start).total_seconds() / 86400
print(f"exclusion: {days:.1f} days")
sys.exit(0 if 0 < days <= 30 else 1)
PY
then
  echo "the exclusion must last more than 0 and at most 30 days: split the stage (Part 19 §19.3.8 v0.8.3)" >&2
  exit 1
fi
run gcloud container clusters update "${CLUSTER}" --zone "${GCP_ZONE}" \
  --add-maintenance-exclusion-name "${NAME}" --add-maintenance-exclusion-start "${START}" \
  --add-maintenance-exclusion-end "${END}" --add-maintenance-exclusion-scope no_upgrades
run gcloud container clusters describe "${CLUSTER}" --zone "${GCP_ZONE}" --format "json(maintenancePolicy)"
