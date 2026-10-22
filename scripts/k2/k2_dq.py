"""
Kampanye 2 (K2) data-quality rules DQ1-DQ7 and the session-stop rules (Part 19 §19.3.11).

Standard library only (the runner VM has no numpy). evaluate_run() reads one run directory written
by scripts/k2/k2_runner.py and returns {"pass": bool, "failed": [...], "DQ1": {...}, ...}; every
check is binary. Covariates are reported, never used to exclude. Negative tests:
scripts/k2/tests/test_k2_dq.py (one injected defect per rule).

  DQ1 raw k6 data verified (md5 + gzip) and k6 exit code 0            -> repeat
  DQ2 dropped_iterations = 0                                           -> repeat
  DQ3 before onset (k6 t < 120 s): replicas = 1 (B2: N) and, for H2p/H3/K1, the HPA exists with
      ScalingActive=True and desiredReplicas = 1                       -> repeat
  DQ4 `sut` holds only the run's test pods and allowed DaemonSets; test pods only on `sut` -> repeat
  DQ5 no restart/recreation of Prometheus, KSM, adapter, KEDA, auth-db, carrier-mock -> repeat
  DQ6 no pod Ready >= 60 s with < 20% of the mean arrival rate of the other pods (peak) -> repeat
      once; again -> stop the session
  DQ7 ScalingLimited/TooManyReplicas, or a test pod unschedulable     -> stop the session
"""

import json
import statistics
from pathlib import Path

import k2_raw

AUTOSCALED = ("h2p", "h3", "k1")
INFRA_DQ5 = ("monitoring", "keda")
DEPS_DQ5 = ("auth-db", "carrier-mock-service")
READY_MIN_AGE = 60.0
SHARE_MIN = 0.20


def _read_json(path: Path, default=None):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def _jsonl(path: Path):
    out = []
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    try:
                        out.append(json.loads(line))
                    except json.JSONDecodeError:
                        pass
    except OSError:
        pass
    return out


def _expected_replicas(cfg, service, config):
    return int(cfg["services"][service]["b2_replicas"]) if config == "b2" else 1


def dq1(run_dir: Path, meta: dict) -> dict:
    raw = meta.get("raw") or {}
    path = run_dir / "k6-results.json.gz"
    import gzip
    import hashlib
    ok_md5 = ok_gzip = False
    if path.exists():
        data = path.read_bytes()
        ok_md5 = hashlib.md5(data).hexdigest() == raw.get("remote_md5") == raw.get("local_md5")
        try:
            with gzip.open(path, "rb") as fh:
                while fh.read(1 << 20):
                    pass
            ok_gzip = True
        except (OSError, EOFError):
            ok_gzip = False
    exit_ok = raw.get("k6_exit_code") == 0
    return {"pass": bool(ok_md5 and ok_gzip and exit_ok and raw.get("raw_ok")),
            "md5": ok_md5, "gzip": ok_gzip, "k6_exit_code": raw.get("k6_exit_code")}


def dq2(raw: dict) -> dict:
    dropped = sum(v for t, v in raw["dropped"])
    return {"pass": dropped == 0, "dropped_iterations": dropped}


def dq3(run_dir: Path, run: dict, cfg: dict, t0) -> dict:
    if t0 is None:
        return {"pass": False, "reason": "no scenario start"}
    service, config = run["service"], run["config"]
    expected = _expected_replicas(cfg, service, config)
    lo, hi = t0, t0 + k2_raw.ONSET
    bad, snaps = [], 0
    for snap in _jsonl(run_dir / "pod-timeline.jsonl"):
        if not lo <= snap["ts"] < hi:
            continue
        snaps += 1
        n = sum(1 for p in snap["pods"] if p.get("app") == service and not p.get("deleting"))
        if n != expected:
            bad.append({"ts": snap["ts"], "replicas": n})
    hpa_bad, hpa_snaps = [], 0
    if config in AUTOSCALED:
        for snap in _jsonl(run_dir / "hpa-timeline.jsonl"):
            if not lo <= snap["ts"] < hi:
                continue
            hpa_snaps += 1
            mine = [h for h in snap["hpas"] if h.get("target") == service]
            if not mine:
                hpa_bad.append({"ts": snap["ts"], "reason": "no HPA"})
                continue
            h = mine[0]
            active = (h.get("conditions") or {}).get("ScalingActive", {}).get("status")
            if active != "True" or (h.get("desired") not in (None, 1)):
                hpa_bad.append({"ts": snap["ts"], "ScalingActive": active, "desired": h.get("desired")})
    ok = snaps > 0 and not bad and (config not in AUTOSCALED or (hpa_snaps > 0 and not hpa_bad))
    return {"pass": ok, "expected": expected, "snapshots": snaps, "replica_violations": bad[:5],
            "hpa_snapshots": hpa_snaps, "hpa_violations": hpa_bad[:5]}


def dq4(run_dir: Path, run: dict, cfg: dict) -> dict:
    service = run["service"]
    allowed = tuple(cfg.get("dq4_allowed_daemonsets", []))
    foreign, snaps = [], 0
    for snap in _jsonl(run_dir / "sut-pods.jsonl"):
        snaps += 1
        for p in snap["pods"]:
            if p.get("app") == service and p.get("ns") == "ecommerce":
                continue
            # Allowed: DaemonSet pods and static (mirror) pods, owner kind Node, e.g. kube-proxy on GKE.
            if p.get("owner") in ("DaemonSet", "Node") and p["name"].startswith(allowed):
                continue
            if p.get("phase") in ("Succeeded", "Failed"):
                continue
            foreign.append({"ts": snap["ts"], "pod": f'{p.get("ns")}/{p["name"]}'})
    sut = {s["node"] for s in _jsonl(run_dir / "sut-pods.jsonl")}
    off_pool = []
    for snap in _jsonl(run_dir / "pod-timeline.jsonl"):
        for p in snap["pods"]:
            if p.get("app") == service and p.get("node") and p["node"] not in sut:
                off_pool.append({"ts": snap["ts"], "pod": p["name"], "node": p["node"]})
    uniq = sorted({f["pod"] for f in foreign})
    return {"pass": snaps > 0 and not foreign and not off_pool, "snapshots": snaps,
            "foreign_pods": uniq[:10], "test_pods_off_sut": off_pool[:5]}


def dq5(run_dir: Path) -> dict:
    before = _read_json(run_dir / "infra-before.json", [])
    after = _read_json(run_dir / "infra-after.json", [])

    def watched(p):
        return p.get("ns") in INFRA_DQ5 or p.get("app") in DEPS_DQ5

    b = {p["uid"]: p for p in before if watched(p)}
    a = {p["uid"]: p for p in after if watched(p)}
    gone = sorted(p["name"] for uid, p in b.items() if uid not in a)
    new = sorted(p["name"] for uid, p in a.items() if uid not in b)
    restarted = sorted(p["name"] for uid, p in a.items() if uid in b and p["restarts"] > b[uid]["restarts"])
    ok = bool(b) and not gone and not new and not restarted
    return {"pass": ok, "pods_watched": len(b), "gone": gone, "new": new, "restarted": restarted}


def _ready_since(run_dir: Path, service):
    """pod -> time it last became Ready (from the watcher; Ready condition lastTransitionTime)."""
    since = {}
    for snap in _jsonl(run_dir / "pod-timeline.jsonl"):
        for p in snap["pods"]:
            if p.get("app") != service:
                continue
            ready = (p.get("conditions") or {}).get("Ready", {})
            if ready.get("status") == "True" and ready.get("t") is not None:
                since[p["name"]] = ready["t"]
            elif ready.get("status") != "True":
                since.pop(p["name"], None)
    return since


def dq6(run_dir: Path, run: dict, t0) -> dict:
    if t0 is None:
        return {"pass": False, "reason": "no scenario start"}
    prom = _read_json(run_dir / "prom_k2_arrived.json")
    if not prom:
        return {"pass": False, "reason": "no arrival export"}
    a, b = (t0 + x for x in k2_raw.PEAK_WINDOWS[run["pattern"]])
    since = _ready_since(run_dir, run["service"])
    series = {r["metric"].get("pod"): {float(t): float(v) for t, v in r["values"]}
              for r in prom["data"]["result"]}
    times = sorted({t for s in series.values() for t in s if a <= t < b})
    shares = {}
    for t in times:
        eligible = [p for p, s in series.items() if t in s and p in since and t - since[p] >= READY_MIN_AGE]
        if len(eligible) < 2:
            continue
        for p in eligible:
            others = [series[q][t] for q in eligible if q != p]
            mean_others = sum(others) / len(others)
            if mean_others > 0:
                shares.setdefault(p, []).append(series[p][t] / mean_others)
    mean_share = {p: sum(v) / len(v) for p, v in shares.items()}
    low = {p: round(v, 3) for p, v in mean_share.items() if v < SHARE_MIN}
    return {"pass": not low, "pods_checked": len(mean_share), "low_share": low,
            "min_share": round(min(mean_share.values()), 3) if mean_share else None}


def dq7(run_dir: Path, run: dict) -> dict:
    service = run["service"]
    limited, unsched = [], []
    for snap in _jsonl(run_dir / "hpa-timeline.jsonl"):
        for h in snap["hpas"]:
            if h.get("target") != service:
                continue
            c = (h.get("conditions") or {}).get("ScalingLimited", {})
            if c.get("status") == "True" and c.get("reason") == "TooManyReplicas":
                limited.append(snap["ts"])
    for snap in _jsonl(run_dir / "pod-timeline.jsonl"):
        for p in snap["pods"]:
            if p.get("app") != service:
                continue
            sched = (p.get("conditions") or {}).get("PodScheduled", {})
            if sched.get("status") == "False":
                unsched.append({"ts": snap["ts"], "pod": p["name"], "reason": sched.get("reason")})
    return {"pass": not limited and not unsched, "too_many_replicas_snapshots": len(limited),
            "unschedulable": unsched[:5]}


def evaluate_run(run_dir: Path, cfg: dict, write=False) -> dict:
    run_dir = Path(run_dir)
    meta = _read_json(run_dir / "metadata.json", {})
    run = meta.get("run", {})
    out = {"run_id": run.get("run_id")}
    out["DQ1"] = dq1(run_dir, meta)
    try:
        raw = k2_raw.load(run_dir)
    except (OSError, EOFError) as exc:
        raw = {"dropped": [(0, 1.0)], "t0": k2_raw.scenario_start(run_dir), "error": str(exc)}
    out["DQ2"] = dq2(raw)
    out["DQ3"] = dq3(run_dir, run, cfg, raw["t0"])
    out["DQ4"] = dq4(run_dir, run, cfg)
    out["DQ5"] = dq5(run_dir)
    out["DQ6"] = dq6(run_dir, run, raw["t0"])
    out["DQ7"] = dq7(run_dir, run)
    out["failed"] = [k for k in ("DQ1", "DQ2", "DQ3", "DQ4", "DQ5", "DQ6", "DQ7") if not out[k]["pass"]]
    out["pass"] = not out["failed"]
    if "start" in raw and raw.get("t0") is not None:
        out["outcome"] = k2_raw.window_outcome(raw, float(cfg["slo_ms"]))
    if write:
        (run_dir / "dq.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    return out


# ── Session-stop rules (Part 19 §19.3.11) ─────────────────────────────────────

def _cpu_signature(cpu_info: dict):
    return sorted((v.get("pool") or "", tuple(v.get("model_name") or []), v.get("threads_per_core"))
                  for v in cpu_info.values())


def session_stop(results: Path, plan: dict, state: dict, run: dict, dq: dict, cfg: dict):
    """Reason to stop the session after this run, or None."""
    failed = set(dq.get("failed", []))
    if "DQ7" in failed:
        return f"DQ7 in {run['run_id']} (M or node capacity binding): fix capacity, dated deviation"
    if "DQ6" in failed and run.get("attempt", 1) >= 2:
        return f"DQ6 again in {run['run_id']} (connection pinning?)"
    done = sorted(state["done"].items(), key=lambda kv: kv[1]["t"])
    if len(done) >= 2:
        prev = set(done[-2][1].get("failed", []))
        same = sorted(prev & failed)
        if same:
            return f"{', '.join(same)} failed in two consecutive runs ({done[-2][0]}, {run['run_id']})"
    run_dir = results / ("runs" if run.get("block") else "singles") / run["run_id"]
    info = _read_json(run_dir / "cpu-info.json")
    ref_path = results / "cpu-reference.json"
    if info:
        if not ref_path.exists():
            ref_path.write_text(json.dumps(info, indent=1), encoding="utf-8")
        elif _cpu_signature(info) != _cpu_signature(_read_json(ref_path, {})):
            return f"CPU model or threads per core differ from cpu-reference.json in {run['run_id']}"
    if run["config"] == "b2" and dq.get("outcome", {}).get("fraction_bad") is not None:
        drift = b2_drift(results, state, run, dq["outcome"]["fraction_bad"], cfg)
        if drift:
            return drift
    return None


def b2_drift(results: Path, state: dict, run: dict, value: float, cfg: dict):
    """B2 of this block vs the median of earlier B2 runs of the same stratum (pilot included)."""
    earlier = []
    for path in sorted((results / "runs").glob("*/dq.json")) + sorted((results / "pilot-b2").glob("*/dq.json")):
        d = _read_json(path, {})
        meta = _read_json(path.parent / "metadata.json", {}).get("run", {})
        if (d.get("run_id") != run["run_id"] and meta.get("config") == "b2" and meta.get("service") == run["service"]
                and meta.get("pattern") == run["pattern"] and d.get("pass") and d.get("outcome")):
            earlier.append(d["outcome"]["fraction_bad"])
    if not earlier:
        return None
    sd_k1 = float(cfg.get("b2_sd_k1", {}).get(run["service"], {}).get(run["pattern"], 0.0))
    sd = max(sd_k1, statistics.stdev(earlier)) if len(earlier) >= 3 else sd_k1
    med = statistics.median(earlier)
    if sd > 0 and abs(value - med) > 3 * sd:
        return (f"B2 drift in {run['run_id']}: fraction bad {value:.4f} vs median {med:.4f} "
                f"(3 sigma = {3 * sd:.4f}); check CPU model, repeat the short ladder")
    return None
