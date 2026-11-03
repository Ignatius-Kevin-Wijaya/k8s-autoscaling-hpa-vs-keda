#!/usr/bin/env bash
# launch-from-laptop.sh: waits (up to 75 min) until step-0 checks of the campaign cluster passed (BD-1 ok, rc=0), then
# grants the runner VM cluster access, refreshes its kubeconfig and starts the session orchestrator in tmux on the VM.
# Detached from the Claude session so the launch survives it (Part 24 §24.24).
S=/mnt/c/Users/Ignke/AppData/Local/Temp/claude/C--Projects-e-commerce/847bb062-405b-4add-886c-35272cc97e61/scratchpad
export K2_PILOT_DIR=experiment-results-topik-a-eks/kampanye-S1 PATH=$HOME/.local/bin:$PATH AWS_PROFILE=topik-a
cd /mnt/c/Projects/e-commerce || exit 1
D=$K2_PILOT_DIR
for i in $(seq 1 150); do
  if grep -q "^BD-1 ok" $D/step0-checks.log 2>/dev/null && tail -1 $D/step0-checks.log | grep -q "rc=0"; then break; fi
  if grep -q "^BD-1 STOP\|rc=[1-9]" $D/step0-checks.log 2>/dev/null; then echo "$(date -u +%T) step0 failed: not launching"; exit 2; fi
  sleep 30
done
grep -q "^BD-1 ok" $D/step0-checks.log 2>/dev/null || { echo "$(date -u +%T) step0 not done in time: not launching"; exit 3; }
echo "$(date -u +%T) step0 ok"
bash $S/apply.sh runner-access runner-vm.sh access > /dev/null 2>&1; echo "$(date -u +%T) access rc=$?"
bash $S/apply.sh runner-bootstrap runner-vm.sh bootstrap > /dev/null 2>&1; echo "$(date -u +%T) bootstrap rc=$?"
bash $S/vm.sh 'kubectl get nodes --no-headers | wc -l; tmux new -d -s kampanye "bash kampanye-S1-r09/vm-scripts/kampanye-S1.sh" && sleep 20 && tail -2 logs/kampanye-S1.log'
echo "$(date -u +%T) launched"
