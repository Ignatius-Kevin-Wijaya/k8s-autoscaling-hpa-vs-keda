#!/usr/bin/env bash
# Topik A (Part 23 v0.5.3) — run a plan unattended on the runner VM, resuming after failures, then archive the results
# and scale the node groups to 0: scripts/k2/gke/run-campaign-vm.sh with the EKS scaling script. The runner exits 0
# when every planned run and every DQ repeat is done, 3 when a session-stop rule fired (Part 19 §19.3.11; on EKS also
# a platform-version upgrade of the control plane, DQ8); anything else is retried. Gives up after 4 attempts without
# progress and still scales down.
# Fixed order: scale the node groups up -> pre-pull every image onto the new nodes (scripts/k2/gke/prepull.sh uses
# kubectl only, so it is the same on EKS) -> run. DQ9 repeats a run that pulled anyway.
# Usage (on the VM, from ~/e-commerce): scripts/k2/aws/run-campaign-vm.sh <results-dir> [scale-down: yes|no]
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../../.." || exit 1
DIR="$1"; SCALE_DOWN="${2:-yes}"
envf=scripts/k2/aws/aws.env; [[ -f "${envf}" ]] || envf=scripts/k2/aws/aws.env.example
region=$(sed -n 's/^AWS_REGION=\([^ #]*\).*/\1/p' "${envf}"); cluster=$(sed -n 's/^CLUSTER=\([^ #]*\).*/\1/p' "${envf}")
# EKS upgrades control-plane platform versions itself (Part 24 §24.13): the version and platform version are logged
# every 10 minutes next to the per-run versions of DQ8, so a change inside a session has a time.
( while true; do
    echo "$(date -u +%FT%TZ) $(aws eks describe-cluster --region "${region}" --name "${cluster}" \
      --query '[cluster.version,cluster.platformVersion]' --output text 2>&1)" >> "${DIR}/eks-platform-version.log"
    sleep 600
  done ) &
platform_log=$!
trap 'kill "${platform_log}" 2>/dev/null' EXIT
# P1 (Part 24 §24.14.6): a stage's new cluster already has every node group at 1, and whether update-nodegroup-config
# accepts an unchanged size is not documented [BD]; scale up only when a node group (common.sh NODEGROUPS) is below 1.
below=0
for ng in infra sut load deps; do
  size=$(aws eks describe-nodegroup --region "${region}" --cluster-name "${cluster}" --nodegroup-name "${ng}" \
    --query 'nodegroup.scalingConfig.desiredSize' --output text) || exit 1
  [[ "${size}" == "1" ]] || below=$((below + 1))
done
if [[ "${below}" -gt 0 ]]; then
  K2_AWS_APPLY=1 scripts/k2/aws/scale-nodegroups.sh up || exit 1
fi
kubectl wait --for=condition=Ready nodes --all --timeout=900s || exit 1
K2_DESIGN=topik-a scripts/k2/gke/prepull.sh "${DIR}/images.env" || exit 1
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
  K2_AWS_APPLY=1 scripts/k2/aws/scale-nodegroups.sh down
fi
