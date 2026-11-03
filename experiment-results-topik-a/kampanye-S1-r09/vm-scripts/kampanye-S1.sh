#!/usr/bin/env bash
# kampanye-S1.sh: campaign session S1 of topik A on the runner VM, unattended (Part 24 §24.24; Part 23 v0.7, tag
# topik-a-prereg-v0.7). Run from ~/e-commerce inside tmux:  bash kampanye-S1-r09/vm-scripts/kampanye-S1.sh
#   1. per-session check (R09 + SR-1): ladder K = 50 at 40.5/45/49.5 x 3 and 80/85/90 req/s in kampanye-S1-r09
#   2. stop rule (R09, frozen): the 80 req/s step collapsed (goodput < 0.5 x P, P = 41.82 of ladder 10-31) or blind
#      -> no runs; node groups to 0; VM shuts down
#   3. trigger check (MF-1): T_CPU of the session -> kampanye-S1/k2-config.json; cpu-reference from the check dir
#   4. plan S1 (10 full blocks, 9 H3' blocks, dilayani-mati in 3 full blocks; 101 runs) and run-campaign-vm.sh under
#      a hard cap of 50 h; node groups to 0 at the end
#   5. VM shuts down (stop, disk kept) so nothing but the EKS control plane keeps billing until the owner deletes it
cd ~/e-commerce || exit 1
LOG=logs/kampanye-S1.log
R=kampanye-S1-r09
D=kampanye-S1
log() { echo "[kampanye] $(date -u +%FT%TZ) $*" | tee -a "$LOG"; }
finish() {
  log "cleanup: delete k6 jobs, node groups to 0, VM shutdown in 2 min"
  kubectl delete jobs -n ecommerce -l app=k6 --ignore-not-found >> "$LOG" 2>&1
  K2_AWS_APPLY=1 scripts/k2/aws/scale-nodegroups.sh down >> "$LOG" 2>&1
  log "node groups down rc=$?"
  sudo shutdown -h +2 >> "$LOG" 2>&1
  exit "${1:-0}"
}
mkdir -p logs
log "start session S1 (code $(md5sum scripts/k2/k2_runner.py | cut -c1-8), $(kubectl get nodes --no-headers | wc -l) nodes)"

# 1. R09 + SR-1
python3 scripts/k2/k2_runner.py "$R" ladder --service shipping-rate-service \
  --rates 40.5,40.5,40.5,45,45,45,49.5,49.5,49.5,80,85,90 --max-inflight 50 --session S1 >> "$LOG" 2>&1 || { log "R09 ladder FAILED"; finish 1; }
python3 scripts/k2/k2_analysis.py ladder "$R" >> "$LOG" 2>&1 && python3 scripts/k2/k2_analysis.py calibrate "$R" >> "$LOG" 2>&1
# 2. stop rule
python3 - "$R" >> "$LOG" 2>&1 <<'PY'
import json, sys
d = sys.argv[1]
lad = json.load(open(f"{d}/analysis/ladders.json"))
name = sorted(k for k in lad if not k.startswith("ship_n1_202610"))[-1]
steps = {s["rate"]: s for s in lad[name]["steps"]}
s80 = steps.get(80.0)
ok = s80 is not None and s80["goodput_rps"] >= 0.5 * 41.82 and not s80.get("blind")
cal = json.load(open(f"{d}/analysis/calibration.json"))
c = (cal.get("k_rounds") or [{}])[-1].get("C")
print("R09/SR-1:", name, "C_SLO", c, "| 80/85/90 goodput", [round(steps[r]["goodput_rps"], 2) for r in (80.0, 85.0, 90.0) if r in steps],
      "| blind", [steps[r].get("blind") for r in (80.0, 85.0, 90.0) if r in steps], "| SR-1", "LOLOS" if ok else "GAGAL")
open(f"{d}/sr1-verdict.txt", "w").write("LOLOS\n" if ok else "GAGAL\n")
PY
if [[ "$(cat $R/sr1-verdict.txt 2>/dev/null)" != "LOLOS" ]]; then log "STOP: SR-1 margin failed or verdict missing (R09 stop rule)"; finish 2; fi
log "SR-1 LOLOS"
# 3. trigger check MF-1
python3 scripts/k2/k2_checks.py "$R" trigger >> "$LOG" 2>&1 || { log "trigger check FAILED"; finish 1; }
python3 scripts/k2/k2_analysis.py calibrate "$R" >> "$LOG" 2>&1
python3 - <<'PY' >> "$LOG" 2>&1
import json, shutil
t = json.load(open("kampanye-S1-r09/checks/trigger-check-ship.json"))
src = t["t_cpu_session"]
p = "kampanye-S1/k2-config.json"
shutil.copy(p, "kampanye-S1/k2-config.before-tcpu.json")
cfg = json.load(open(p))
old = cfg["services"]["shipping-rate-service"]["t_cpu_m"]
cfg["services"]["shipping-rate-service"]["t_cpu_m"] = int(src["t_cpu_m"])
json.dump(cfg, open(p, "w"), indent=1, ensure_ascii=False)
shutil.copy("kampanye-S1-r09/cpu-reference.json", "kampanye-S1/cpu-reference.json")
paths = {k: round(sum(v["replicate_ratios"]) / len(v["replicate_ratios"]), 4) for k, v in t["paths"].items()}
print("MF-1: t_cpu_m", old, "->", src["t_cpu_m"], "| mean ratios", paths)
PY
log "T_CPU set"
# 4. plan and run
python3 scripts/k2/k2_runner.py "$D" plan-topik-a --session S1 --full 10 --full-start 1 --full-total 10 --h3 9 --lp2 0 \
  --served-off-count 3 --campaign-seed 20261101 > "$D/plan-S1.txt" 2>&1 || { log "plan FAILED"; finish 1; }
log "plan: $(python3 -c "import json;p=json.load(open('$D/plan.json'));print(sum(len(b['runs']) for b in p['blocks']), 'runs', len(p['blocks']), 'blocks, seed', p['seed'], 'served-off', p['served_off_full_blocks'])")"
timeout 50h bash scripts/k2/aws/run-campaign-vm.sh "$D" yes >> logs/kampanye-S1-run.log 2>&1
rc=$?
log "run-campaign-vm exit $rc (124 = hard cap 50 h)"
finish "$rc"
