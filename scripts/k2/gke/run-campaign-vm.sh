#!/usr/bin/env bash
# Kampanye 2 (K2) — run a plan unattended on the runner VM, resuming after failures, then archive
# the results and scale the node pools to 0 (the K2 counterpart of scripts/run-openloop-vm.sh; no
# `az` commands). The runner exits 0 when every planned run and every DQ repeat is done, 3 when a
# session-stop rule fired (Part 19 §19.3.11); anything else is retried. Gives up after 4 attempts
# without progress and still scales down.
# Usage (on the VM, from ~/e-commerce): scripts/k2/gke/run-campaign-vm.sh <results-dir> [scale-down: yes|no]
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../../.." || exit 1
DIR="$1"; SCALE_DOWN="${2:-yes}"
progress() {
  python3 -c "import json,os; p='${DIR}/k2-state.json'; print(len(json.load(open(p))['done']) if os.path.exists(p) else 0)"
}
stall=0; prev=-1; attempt=0; outcome=""
while true; do
  attempt=$((attempt + 1))
  echo "[k2-vm] $(date -u) attempt ${attempt}: $(progress) runs recorded (${DIR})"
  python3 scripts/k2/k2_runner.py "${DIR}" run
  rc=$?
  echo "[k2-vm] $(date -u) runner exited with ${rc}"
  case "${rc}" in
    0) outcome="finished"; break ;;
    2|3) outcome="SESSION STOP: $(python3 -c "import json; print(json.load(open('${DIR}/k2-state.json')).get('stopped'))")"; break ;;
  esac
  now=$(progress)
  if [[ "${now}" -le "${prev}" ]]; then stall=$((stall + 1)); else stall=0; fi
  if [[ "${stall}" -ge 4 ]]; then outcome="GAVE UP at ${now} runs"; break; fi
  prev=${now}
  sleep 60
done
echo "[k2-vm] $(date -u) ${outcome}"
tar czf "${HOME}/$(basename "${DIR}")-results.tgz" "${DIR}" && ls -la "${HOME}/$(basename "${DIR}")-results.tgz"
kubectl get jobs -n ecommerce -l app=k6 --no-headers 2>&1
if [[ "${SCALE_DOWN}" == "yes" ]]; then
  K2_GKE_APPLY=1 scripts/k2/gke/scale-pools.sh down
fi
