#!/usr/bin/env python3
"""
Kampanye 2 (K2) analysis — ladders and the BAB 4 report, exactly as frozen in Part 19.

Subcommands
  ladder DIR            per-step table of every ladder in DIR/ladders (analysis/ladders.{json,md})
  calibrate DIR         numbers the frozen rules derive from the ladders and transients (C_SLO with the
                        all-replicates rule, K rounds and K final, lower of two sessions, lambda_runtuh =
                        min(blind, goodput collapse, B1 transient), L*, T_CPU, lambda0, r, CPU1(lambda_p),
                        HPA replay for informativity, g(N); §19.3.1, §19.3.3, v0.8.3) -> analysis/calibration.json
  report DIR            per-run outcomes -> within-block contrasts S = H2p - H3, E = K1 - H3, S_R ->
                        confirmatory test, readings, verdicts, secondary/sensitivity analyses ->
                        DIR/analysis/{results.json, tables.md, figures/*.png}
  pilot-rules DIR       rules read from the pilot (auth reading pattern, B2 N + 1) -> analysis/pilot-rules.json

Topik A (k2-config.json "design": "topik-a", Part 23): ladder, calibrate and report run the rules of Part 23
(scripts/k2/k2_topik_a.py); the K2 code paths below are unchanged.

Every table and figure carries cfg["data_label"] (kind: "DATA KIND - BUKAN DATA TESIS"). Analysis
choices are the frozen ones: primary outcome = fraction bad in k6 t [120, 540) (§19.3.8), uji =
exact signed-rank + HL for S shipping spike, sign test + order-statistic interval for S shipping
gradual, HL intervals for every reading (§19.4.8), levels at delta_min, 1/2 and 2 x delta_min.

Run on Windows with the bundled interpreter:
  PYTHONUTF8=1 tools/python312/python.exe scripts/k2/k2_analysis.py report experiment-results-k2-kind
"""

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import k2_raw  # noqa: E402
import k2_stats as S  # noqa: E402

CONFIGS = ["b1", "b2", "h2p", "h3", "k1"]
LABEL = {"b1": "B1", "b2": "B2", "h2p": "H2p", "h3": "H3", "k1": "K1"}
SERVICES = ["shipping-rate-service", "auth-service"]
SVC_LABEL = {"shipping-rate-service": "shipping", "auth-service": "auth"}
PATTERNS = ["spike", "gradual"]
# Reference palette slots 1-5 (validated 2026-10-21 with the dataviz validator, light mode) + markers
# as secondary encoding, fixed per configuration (never by rank).
COLOR = {"b1": "#2a78d6", "b2": "#eb6834", "h2p": "#1baf7a", "h3": "#eda100", "k1": "#e87ba4"}
MARKER = {"b1": "o", "b2": "s", "h2p": "^", "h3": "D", "k1": "v"}
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"
SLO_BIN = 10.0
CACHE_VERSION = 4  # bump when run_outcomes() changes (2: failures-as-inf percentiles; 3: ScalingActive start-up;
                   # 4: v0.8.3 covariates)
CPU_SHIFT = 30.0  # half the 1 m rate window (K1 convention)


def read_json(path, default=None):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def jsonl(path):
    out = []
    try:
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            if line.strip():
                out.append(json.loads(line))
    except OSError:
        pass
    return out


def prom_series(run_dir, name):
    data = read_json(Path(run_dir) / f"prom_{name}.json")
    if not data:
        return {}
    return {json.dumps(r["metric"], sort_keys=True): (np.array([float(t) for t, _ in r["values"]]),
                                                       np.array([float(v) for _, v in r["values"]]))
            for r in data["data"]["result"]}


def pctl(values, q):
    """Linear-interpolated percentile with failures as +inf (K1 rule, scripts/pilot_openloop.py): a percentile
    that reaches into the failures is +inf ('beyond the timeout'). np.percentile on +inf alone gives nan."""
    arr = np.asarray(values, float)
    if not len(arr):
        return None
    finite = np.isfinite(arr)
    finite_max = float(arr[finite].max()) if finite.any() else 0.0
    sentinel = max(finite_max, 1.0) * 1e6
    v = float(np.percentile(np.where(finite, arr, sentinel), q))
    return float("inf") if v > finite_max else v


# ── Per-run outcomes ──────────────────────────────────────────────────────────

def run_outcomes(run_dir: Path, slo_ms: float, raw=None) -> dict:
    meta = read_json(run_dir / "metadata.json", {})
    run = meta.get("run", {})
    dq = read_json(run_dir / "dq.json", {})
    raw = raw if raw is not None else k2_raw.load(run_dir)
    t0 = raw["t0"]
    out = {"run_id": run.get("run_id"), "service": run.get("service"), "config": run.get("config"),
           "pattern": run.get("pattern"), "block": run.get("block"), "position": run.get("position"),
           "session": run.get("session"), "attempt": run.get("attempt", 1), "repeat_of": run.get("repeat_of"),
           "delay_s": run.get("delay_s"), "dq_pass": dq.get("pass"), "dq_failed": dq.get("failed", []),
           "t0": t0}
    if t0 is None:
        out["error"] = "no SCENARIO_START"
        return out
    start, ms, st = (np.array(raw[k]) for k in ("start", "ms", "status"))
    ok = (st >= 200) & (st < 400)
    a, b = t0 + k2_raw.LOAD_WINDOW[0], t0 + k2_raw.LOAD_WINDOW[1]
    m = (start >= a) & (start < b)
    lat = np.where(ok[m], ms[m], np.inf)
    n = int(m.sum())
    for slo, suffix in ((slo_ms, ""), (1500.0, "_slo1500")):
        bad = (~ok[m]) | (ms[m] > slo)
        out[f"fraction_bad{suffix}"] = float(bad.mean()) if n else None
    out.update(sent=n, fraction_failed=float((~ok[m]).mean()) if n else None,
               fraction_shed=float((st[m] == 503).mean()) if n else None,
               fraction_slow=float((ok[m] & (ms[m] > slo_ms)).mean()) if n else None,
               p50_ms=pctl(lat, 50), p95_ms=pctl(lat, 95), p99_ms=pctl(lat, 99))
    # O1 (secondary, K1): seconds of 10 s bins whose p95 > SLO, split by cause.
    o1_fail = o1_slow = 0.0
    edges = a + SLO_BIN * np.arange(int(round((b - a) / SLO_BIN)) + 1)
    for lo, hi in zip(edges[:-1], edges[1:]):
        mb = (start >= lo) & (start < hi)
        if not mb.any():
            continue
        lb = np.where(ok[mb], ms[mb], np.inf)
        if pctl(lb, 95) > slo_ms:
            if (~ok[mb]).mean() > 0.05:
                o1_fail += SLO_BIN
            else:
                o1_slow += SLO_BIN
    out.update(o1_s=o1_fail + o1_slow, o1_fail_s=o1_fail, o1_slow_s=o1_slow)

    # Replicas and timing from the watcher (5 s snapshots).
    snaps = jsonl(run_dir / "pod-timeline.jsonl")
    service = out["service"]
    rep_s = ready_s = 0.0
    max_rep = 0
    first_new, first_ready = None, None
    initial = {p["uid"] for p in (meta.get("pods_at_start") or [])}
    prev_t = None
    for snap in snaps:
        t = snap["ts"]
        pods = [p for p in snap["pods"] if p.get("app") == service and not p.get("deleting")]
        if a <= t < b:
            dt = (t - prev_t) if prev_t is not None and prev_t >= a else 5.0
            rep_s += len(pods) * dt
            ready_s += sum(1 for p in pods if (p.get("conditions") or {}).get("Ready", {}).get("status") == "True") * dt
            max_rep = max(max_rep, len(pods))
        prev_t = t
        for p in pods:
            if p["uid"] in initial or p.get("created") is None:
                continue
            if p["created"] >= t0 + k2_raw.ONSET - 5:
                first_new = p["created"] if first_new is None else min(first_new, p["created"])
                r = (p.get("conditions") or {}).get("Ready", {})
                if r.get("status") == "True" and r.get("t"):
                    first_ready = r["t"] if first_ready is None else min(first_ready, r["t"])
    onset = t0 + k2_raw.ONSET
    # m-3: the e2-micro runner VM may fall behind; the p95 gap between watcher snapshots is a covariate.
    gaps = np.diff([snap["ts"] for snap in snaps]) if len(snaps) >= 2 else []
    out["watcher_gap_p95_s"] = float(np.percentile(gaps, 95)) if len(gaps) else None
    out.update(replica_s=rep_s, ready_replica_s=ready_s, max_replicas=max_rep,
               t_first_new_pod_s=(first_new - onset) if first_new else None,
               t_first_ready_s=(first_ready - onset) if first_ready else None)
    # CPU-seconds of the service container, window shifted by half the rate window.
    cpu_s = 0.0
    for _, (ts, vs) in prom_series(run_dir, "k2_cpu_all").items():
        sel = (ts >= a + CPU_SHIFT) & (ts < b + CPU_SHIFT)
        cpu_s += float(vs[sel].sum() * 5.0)
    out["cpu_s"] = cpu_s
    # HPA mechanism records: ScaleUpLimit snapshots; tick phase covariate.
    limit = 0
    for snap in jsonl(run_dir / "hpa-timeline.jsonl"):
        for h in snap["hpas"]:
            c = (h.get("conditions") or {}).get("ScalingLimited", {})
            if h.get("target") == service and c.get("status") == "True" and c.get("reason") == "ScaleUpLimit" and a <= snap["ts"] < b:
                limit += 1
    out["scale_up_limit_snapshots"] = limit
    # Metric-path start-up (F19): first watcher snapshot with ScalingActive=True, relative to the k6 start
    # (negative = already active before the warm-up began).
    active = None
    for snap in jsonl(run_dir / "hpa-timeline.jsonl"):
        if any(h.get("target") == service and (h.get("conditions") or {}).get("ScalingActive", {}).get("status") == "True"
               for h in snap["hpas"]):
            active = snap["ts"] - t0
            break
    out["scaling_active_from_k6_start_s"] = active
    created = [c for c in meta.get("hpa_created") or [] if c]
    out["hpa_phase_s"] = ((onset - min(created)) % 15.0) if created else None
    # m-5: HPA recalculation period seen by the watcher = median gap between changes of currentMetrics.
    changes, prev = [], None
    for snap in jsonl(run_dir / "hpa-timeline.jsonl"):
        for h in snap["hpas"]:
            if h.get("target") == service:
                cm = json.dumps(h.get("current_metrics"), sort_keys=True)
                if prev is not None and cm != prev and a <= snap["ts"] < b:
                    changes.append(snap["ts"])
                prev = cm
    out["hpa_metric_update_period_s"] = float(np.median(np.diff(changes))) if len(changes) >= 3 else None
    # M-2 (2026-10-22): seconds from Ready to the first sample of a new pod in the H2p series (Ready >= 60 s
    # filter) and in the arrival series (no filter), medians over the run's new pods.
    ready_at = {}
    for snap in snaps:
        for p in snap["pods"]:
            if p.get("app") != service or p["uid"] in initial or p.get("created") is None or p["created"] < onset - 5:
                continue
            r = (p.get("conditions") or {}).get("Ready", {})
            if r.get("status") == "True" and r.get("t"):
                ready_at.setdefault(p["name"], r["t"])
    for key, series in (("series_entry_h2p_after_ready_s", "k2_cpu_ready"), ("series_entry_arrival_after_ready_s", "k2_arrived")):
        delays = [float(ts.min()) - ready_at[json.loads(lab).get("pod")] for lab, (ts, _) in prom_series(run_dir, series).items()
                  if len(ts) and json.loads(lab).get("pod") in ready_at]
        out[key] = float(np.median(delays)) if delays else None
    # K-2 (c): CPU per request during the warm-up (lambda0): CPU samples whose 1 m window lies in the warm-up.
    cpu_w = 0.0
    have = False
    for _, (ts, vs) in prom_series(run_dir, "k2_cpu_all").items():
        sel = (ts >= t0 + 75) & (ts < t0 + k2_raw.ONSET)
        if sel.any():
            cpu_w += float(vs[sel].mean())
            have = True
    warm = (start >= t0 + 15) & (start < t0 + k2_raw.ONSET)
    rate_w = float(warm.sum()) / (k2_raw.ONSET - 15)
    out["cpu_per_request_warmup_ms"] = 1000.0 * cpu_w / rate_w if have and rate_w > 0 else None
    # m-1 / m-2: auth-db sessions rows before the reset and the executor threads of the service pods.
    out["auth_sessions_rows_before_reset"] = (meta.get("auth_db") or {}).get("sessions_rows_before")
    out["executor_threads"] = meta.get("executor_threads")
    # Covariates (reported, never used to exclude).
    def peak(name, agg=max):
        vals = [float(v.max()) for ts, v in prom_series(run_dir, name).values() if len(v)]
        return agg(vals) if vals else None
    out.update(k6_cpu_max=peak("k6_cpu"), k6_throttle_max=peak("k6_throttled_ratio"),
               deps_cpu_max=peak("deps_cpu"), steal_max=peak("node_steal"))
    return out


def collect(results: Path, slo_ms: float, folder="runs", outcomes=None, version=CACHE_VERSION):
    """outcomes(run_dir, slo_ms): the per-run function (topik A passes its own; K2 run_outcomes by default)."""
    outcomes = outcomes or run_outcomes
    cache_dir = results / "analysis" / "cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for run_dir in sorted((results / folder).glob("*")):
        if not (run_dir / "metadata.json").exists() or not (run_dir / "k6-results.json.gz").exists():
            continue
        cache = cache_dir / f"{run_dir.name}.json"
        stamp = (run_dir / "k6-results.json.gz").stat().st_mtime
        cached = read_json(cache)
        if cached and cached.get("_stamp") == stamp and cached.get("_slo") == slo_ms and cached.get("_v") == version:
            rows.append(cached)
            continue
        try:
            row = outcomes(run_dir, slo_ms)
        except (OSError, EOFError, ValueError) as exc:
            row = {"run_id": run_dir.name, "error": str(exc)}
        row["_stamp"], row["_slo"], row["_v"] = stamp, slo_ms, version
        cache.write_text(json.dumps(row, indent=1), encoding="utf-8")
        rows.append(row)
    return rows


def interrupted_blocks(results: Path):
    """M-5 (2026-10-22): blocks stopped mid-way are repeated whole in a later session and never analysed."""
    state = read_json(results / "k2-state.json", {})
    return {f'{b["session"]}:{b["block"]}' for b in state.get("interrupted_blocks", [])}


def final_cells(rows, first_attempt=False, exclude=frozenset()):
    """{(service, pattern, block): {config: row}} with the DQ-passing attempt (or the first attempt)."""
    cells = {}
    for r in rows:
        if r.get("error") or r.get("block") is None:
            continue
        # A block is identified by session + block number (block numbers restart in every session plan).
        key = (r["service"], r["pattern"], f'{r.get("session")}:{r["block"]}')
        if key[2] in exclude:
            continue
        cur = cells.setdefault(key, {}).get(r["config"])
        if first_attempt:
            if r["attempt"] == 1:
                cells[key][r["config"]] = r
        elif r.get("dq_pass") and (cur is None or r["attempt"] > cur["attempt"]):
            cells[key][r["config"]] = r
    return cells


def differences(cells, service, pattern, a, b, key="fraction_bad"):
    out = []
    for (svc, pat, block), confs in sorted(cells.items()):
        if svc == service and pat == pattern and a in confs and b in confs:
            va, vb = confs[a].get(key), confs[b].get(key)
            if va is not None and vb is not None:
                out.append((block, va - vb))
    return out


# ── Inference exactly as frozen ───────────────────────────────────────────────

def levels(test, est, upper, dmin):
    return {f"{k}": S.decision_level(test, est, upper, d)
            for k, d in (("delta_min", dmin), ("half", dmin / 2), ("double", 2 * dmin))}


def inference(cells, dmin, testable, auth_pattern="spike"):
    """auth_pattern: pattern of the auth readings that enter the primary verdicts (K-1 e, 2026-10-22: 'gradual'
    when B2 or H3 auth spike collapsed in the pilot; pilot_rules)."""
    res = {"delta_min": dmin, "testable": testable, "auth_reading_pattern": auth_pattern}
    entries = {}
    for pattern in PATTERNS:
        sec = pattern != "spike"
        for service in SERVICES:
            d_s = [d for _, d in differences(cells, service, pattern, "h2p", "h3")]
            d_e = [d for _, d in differences(cells, service, pattern, "k1", "h3")]
            d_r = [d for _, d in differences(cells, service, pattern, "h2p", "h3", "replica_s")]
            hl_s, hl_e, hl_r = S.hodges_lehmann(d_s), S.hodges_lehmann(d_e), S.hodges_lehmann(d_r)
            entry = {"n_S": len(d_s), "n_E": len(d_e), "S": d_s, "E": d_e, "S_R": d_r, "HL_S": hl_s, "HL_E": hl_e,
                     "HL_S_R": hl_r, "H2_reading": S.h2_reading(hl_s, hl_e), "S_direction": S.s_direction(hl_s)}
            if service == "shipping-rate-service":
                if sec:   # secondary gradual: sign test + order-statistic interval (§19.4.8, 2026-10-20)
                    test = S.sign_test(d_s)
                    est, up = test["median"], test["upper"]
                    entry["test"] = {"name": "uji tanda eksak (sekunder)", **test}
                else:     # the one confirmatory test
                    test = S.wilcoxon_exact(d_s)
                    est, up = hl_s["estimate"], hl_s["upper"]
                    entry["test"] = {"name": "Wilcoxon signed-rank eksak (konfirmatori)", **test}
                entry["levels"] = levels(test, est, up, dmin) if d_s else {}
                better = S.better_from_level(entry["levels"].get("delta_min", ""))
            else:
                entry["auth_reading"] = {k: S.auth_reading(hl_s, d) for k, d in
                                         (("delta_min", dmin), ("half", dmin / 2), ("double", 2 * dmin))}
                better = {"S > 0 (laju lebih baik)": "laju", "S < 0 (CPU lebih baik)": "CPU"}.get(entry["S_direction"])
            # K-2 (a): the quality reading is always written together with S_R.
            entry["cost_sentence"] = S.cost_qualifier(better, hl_r)
            entries[(pattern, service)] = entry
    for pattern in PATTERNS:
        sec = pattern != "spike"
        ship = entries[(pattern, "shipping-rate-service")]
        auth = entries[(auth_pattern if not sec else pattern, "auth-service")]
        block = {"shipping-rate-service": ship, "auth-service": entries[(pattern, "auth-service")],
                 "auth_pattern_used": auth_pattern if not sec else pattern}
        block["H1_verdict"] = {k: S.h1_verdict(ship["levels"].get(k, "tidak dapat diputuskan"),
                                               auth["auth_reading"][k], testable.get("H1", True))
                               for k in ("delta_min", "half", "double")}
        block["H2_verdict"] = S.h2_verdict(ship["H2_reading"], auth["H2_reading"], testable.get("H2", True))
        res["secondary_gradual" if sec else "primary_spike"] = block
    return res


def pilot_rules(cells, calibration):
    """Rules read from the pilot before the freeze (v0.8.3, 2026-10-22).
    K-1 (e): auth spike readings only when B2 and H3 auth spike did not collapse (fraction bad < 0.5);
    otherwise auth gradual becomes the auth reading pattern. K-1 (d): B2 spike fraction bad > floor + delta_min
    (floor = steady N-pod ladder step at lambda_p) -> N + 1 before the freeze."""
    out = {"auth_reading_pattern": "spike", "collapsed": {}, "b2_n_plus_1": {}}
    for (svc, pat, blk), confs in sorted(cells.items()):
        if pat != "spike":
            continue
        for c in ("b2", "h3"):
            if c in confs and confs[c].get("fraction_bad") is not None:
                fb = confs[c]["fraction_bad"]
                if svc == "auth-service" and fb >= 0.5:
                    out["collapsed"][f"{c}/{blk}"] = fb
                    out["auth_reading_pattern"] = "gradual"
        if "b2" in confs and calibration:
            dmin = calibration.get("delta_min")
            floors = [t.get("floor_fraction_bad") for t in calibration.get("transients", [])
                      if t.get("service") == svc and t.get("config") == "b2" and t.get("floor_fraction_bad") is not None]
            if floors and dmin is not None and confs["b2"].get("fraction_bad") is not None:
                out["b2_n_plus_1"][f"{svc}/{blk}"] = confs["b2"]["fraction_bad"] > min(floors) + dmin
    return out


def sensitivity(rows, cells, dmin, exclude=frozenset()):
    out = {}
    first = final_cells(rows, first_attempt=True, exclude=exclude)
    d_first = [d for _, d in differences(first, "shipping-rate-service", "spike", "h2p", "h3")]
    t = S.wilcoxon_exact(d_first)
    out["first_attempt_confirmatory"] = {"n": len(d_first), "test": t,
                                         "HL": S.hodges_lehmann(d_first)}
    # m-10 (2026-10-22): the pilot cannot confirm the distribution shape, so the sign test on the same
    # confirmatory differences is reported as a sensitivity analysis.
    d_conf = [d for _, d in differences(cells, "shipping-rate-service", "spike", "h2p", "h3")]
    out["sign_test_confirmatory_sensitivity"] = S.sign_test(d_conf)
    # Unpaired Mann-Whitney / A12 (K1 continuity).
    try:
        from scipy.stats import mannwhitneyu
    except ImportError:
        mannwhitneyu = None
    mw = {}
    for service in SERVICES:
        for pattern in PATTERNS:
            xa = [c["h2p"]["fraction_bad"] for (s, p, _), c in cells.items() if s == service and p == pattern and "h2p" in c]
            xb = [c["h3"]["fraction_bad"] for (s, p, _), c in cells.items() if s == service and p == pattern and "h3" in c]
            entry = {"n": [len(xa), len(xb)], "A12": S.a12(xa, xb)}
            if mannwhitneyu and xa and xb:
                entry["p_two_sided"] = float(mannwhitneyu(xa, xb, alternative="two-sided").pvalue)
            mw[f"{service}/{pattern}"] = entry
    out["mann_whitney_h2p_vs_h3"] = mw
    # SLO 1500 ms (exploratory, same data).
    d1500 = [d for _, d in differences(cells, "shipping-rate-service", "spike", "h2p", "h3", "fraction_bad_slo1500")]
    out["slo1500_confirmatory_exploratory"] = {"test": S.wilcoxon_exact(d1500), "HL": S.hodges_lehmann(d1500)}
    # Lag-1 residual correlation within blocks (exploratory, §19.3.11).
    resid = []
    by_cfg = {}
    for (svc, pat, blk), confs in cells.items():
        for cfg, r in confs.items():
            by_cfg.setdefault((svc, pat, cfg), []).append(r["fraction_bad"])
    for (svc, pat, blk), confs in cells.items():
        ordered = sorted(confs.values(), key=lambda r: r["position"] or 0)
        bmean = np.mean([r["fraction_bad"] for r in ordered])
        res_ = [r["fraction_bad"] - np.mean(by_cfg[(svc, pat, r["config"])]) - (bmean - np.mean(
            [np.mean(by_cfg[(svc, pat, c)]) for c in confs])) for r in ordered]
        resid += list(zip(res_[:-1], res_[1:]))
    out["lag1_residual_corr"] = (float(np.corrcoef(np.array(resid).T)[0, 1])
                                 if len(resid) >= 3 and np.std(np.array(resid), axis=0).min() > 0 else None)
    return out


def rq3_vs_b2(cells):
    out = {}
    for service in SERVICES:
        for pattern in PATTERNS:
            for cfg in ("h2p", "h3", "k1"):
                for key in ("fraction_bad", "replica_s"):
                    d = [x for _, x in differences(cells, service, pattern, cfg, "b2", key)]
                    out[f"{service}/{pattern}/{cfg}-b2/{key}"] = {"n": len(d), **S.hodges_lehmann(d)}
    return out


def repeats_table(rows):
    tab = {}
    for r in rows:
        if r.get("attempt", 1) > 1 or not r.get("dq_pass", True):
            key = f'{r.get("service")}/{r.get("pattern")}/{r.get("config")}'
            e = tab.setdefault(key, {"repeats": 0, "failed_dq": {}})
            if r.get("attempt", 1) > 1:
                e["repeats"] += 1
            for q in r.get("dq_failed") or []:
                e["failed_dq"][q] = e["failed_dq"].get(q, 0) + 1
    return tab


# ── Tables ────────────────────────────────────────────────────────────────────

def fmt(x, nd=4):
    if x is None:
        return "—"
    if isinstance(x, float) and (math.isinf(x) or math.isnan(x)):
        return "∞" if x > 0 else ("−∞" if x < 0 else "—")
    return f"{x:.{nd}f}" if isinstance(x, float) else str(x)


def tables_md(cfg, rows, cells, inf, sens, rq3, reps, ladder_summary):
    label = cfg.get("data_label", "")
    lines = [f"# Draf tabel BAB 4 — {label}", "",
             f"> {label}. Dibuat oleh `scripts/k2/k2_analysis.py`; angka hanya menguji bahwa *pipeline* benar.",
             f"> δ_min = {fmt(inf['delta_min'])} (r = {cfg.get('r')}); SLO {cfg['slo_ms']} ms; jendela beban k6 t [120, 540) s.", ""]
    # T4.1 inventory.
    lines += ["## Tabel 4.1 Inventaris *run* dan mutu data", "",
              "| Layanan | Pola | Konfigurasi | *Run* | Lolos DQ | Ulang | DQ gagal |", "|---|---|---|---|---|---|---|"]
    for service in SERVICES:
        for pattern in PATTERNS:
            for c in CONFIGS:
                rs = [r for r in rows if r.get("service") == service and r.get("pattern") == pattern and r.get("config") == c]
                if not rs:
                    continue
                failed = {}
                for r in rs:
                    for q in r.get("dq_failed") or []:
                        failed[q] = failed.get(q, 0) + 1
                lines.append(f"| {SVC_LABEL[service]} | {pattern} | {LABEL[c]} | {len(rs)} | "
                             f"{sum(1 for r in rs if r.get('dq_pass'))} | {sum(1 for r in rs if r.get('attempt', 1) > 1)} | "
                             f"{', '.join(f'{k}×{v}' for k, v in sorted(failed.items())) or '—'} |")
    # T4.2 primary outcome per configuration.
    lines += ["", "## Tabel 4.2 Fraksi permintaan buruk per konfigurasi (median [min, maks] atas blok)", "",
              "| Layanan | Pola | " + " | ".join(LABEL[c] for c in CONFIGS) + " |", "|---|---|" + "---|" * len(CONFIGS)]
    for service in SERVICES:
        for pattern in PATTERNS:
            vals = []
            for c in CONFIGS:
                x = [conf[c]["fraction_bad"] for (s, p, _), conf in cells.items() if s == service and p == pattern and c in conf]
                vals.append(f"{np.median(x):.4f} [{min(x):.4f}, {max(x):.4f}] (n={len(x)})" if x else "—")
            lines.append(f"| {SVC_LABEL[service]} | {pattern} | " + " | ".join(vals) + " |")
    # T4.3/4.4 tests.
    for key, title in (("primary_spike", "Tabel 4.3 Uji konfirmatori S = H2p − H3, *shipping*, *spike*"),
                       ("secondary_gradual", "Tabel 4.4 Uji sekunder S = H2p − H3, *shipping*, *gradual*")):
        e = inf[key]["shipping-rate-service"]
        t = e.get("test", {})
        lines += ["", f"## {title}", "",
                  "| n pasangan | Uji | p satu sisi (>0) | p satu sisi (<0) | Estimasi | Interval 95% | Tingkat pada δ_min | ½ × δ_min | 2 × δ_min | S_R replika-detik (HL [95%]) | Kalimat (S dengan S_R) |",
                  "|---|---|---|---|---|---|---|---|---|---|---|"]
        est = e["HL_S"]["estimate"] if key == "primary_spike" else t.get("median")
        lo = e["HL_S"]["lower"] if key == "primary_spike" else t.get("lower")
        hi = e["HL_S"]["upper"] if key == "primary_spike" else t.get("upper")
        lv = e.get("levels", {})
        r_ = e["HL_S_R"]
        lines.append(f"| {e['n_S']} | {t.get('name', '—')} | {fmt(t.get('p_greater'))} | {fmt(t.get('p_less'))} | {fmt(est)} | "
                     f"[{fmt(lo)}, {fmt(hi)}] | {lv.get('delta_min', '—')} | {lv.get('half', '—')} | {lv.get('double', '—')} | "
                     f"{fmt(r_.get('estimate'), 0)} [{fmt(r_.get('lower'), 0)}, {fmt(r_.get('upper'), 0)}] | {e.get('cost_sentence') or '—'} |")
    # T4.5 auth reading.
    lines += ["", "## Tabel 4.5 Bacaan S *auth* (estimasi pra-registrasi)", "",
              "| Pola | n | HL | Interval 95% | δ_min | ½ × δ_min | 2 × δ_min | S_R (HL [95%]) | Kalimat (S dengan S_R) |",
              "|---|---|---|---|---|---|---|---|---|"]
    for key, pattern in (("primary_spike", "spike"), ("secondary_gradual", "gradual")):
        e = inf[key]["auth-service"]
        h, ar = e["HL_S"], e["auth_reading"]
        r_ = e["HL_S_R"]
        lines.append(f"| {pattern} | {e['n_S']} | {fmt(h['estimate'])} | [{fmt(h['lower'])}, {fmt(h['upper'])}] | "
                     f"{ar['delta_min']} | {ar['half']} | {ar['double']} | {fmt(r_.get('estimate'), 0)} "
                     f"[{fmt(r_.get('lower'), 0)}, {fmt(r_.get('upper'), 0)}] | {e.get('cost_sentence') or '—'} |")
    # T4.6 H2.
    lines += ["", "## Tabel 4.6 Hipotesis 2: S dan E per layanan (HL, interval 95%)", "",
              "| Pola | Layanan | S | Interval S | E = K1 − H3 | Interval E | Bacaan (besaran) | Arah S |", "|---|---|---|---|---|---|---|---|"]
    for key, pattern in (("primary_spike", "spike"), ("secondary_gradual", "gradual")):
        for service in SERVICES:
            e = inf[key][service]
            lines.append(f"| {pattern} | {SVC_LABEL[service]} | {fmt(e['HL_S']['estimate'])} | [{fmt(e['HL_S']['lower'])}, "
                         f"{fmt(e['HL_S']['upper'])}] | {fmt(e['HL_E']['estimate'])} | [{fmt(e['HL_E']['lower'])}, "
                         f"{fmt(e['HL_E']['upper'])}] | {e['H2_reading']} | {e['S_direction']} |")
    lines += ["", "## Tabel 4.7 Putusan hipotesis", "",
              "| Pola | Hipotesis 1 (δ_min / ½ / 2×) | Hipotesis 2 | Pola bacaan *auth* |", "|---|---|---|---|"]
    for key, pattern in (("primary_spike", "spike (utama)"), ("secondary_gradual", "gradual (sekunder)")):
        v = inf[key]["H1_verdict"]
        lines.append(f"| {pattern} | {v['delta_min']} / {v['half']} / {v['double']} | {inf[key]['H2_verdict']} | "
                     f"{inf[key]['auth_pattern_used']} |")
    # T4.8 secondary outcomes.
    lines += ["", "## Tabel 4.8 Keluaran sekunder (median atas blok)", "",
              "| Layanan | Pola | Konfigurasi | O1 (s) gagal/lambat | p95 (ms) | Replika-detik | CPU-detik | *Pod* baru pertama (s) | Replika maks | ScaleUpLimit |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for service in SERVICES:
        for pattern in PATTERNS:
            for c in CONFIGS:
                rs = [conf[c] for (s, p, _), conf in cells.items() if s == service and p == pattern and c in conf]
                if not rs:
                    continue
                med = lambda k: (float(np.median([r[k] for r in rs if r.get(k) is not None]))  # noqa: E731
                                 if any(r.get(k) is not None for r in rs) else None)
                lines.append(f"| {SVC_LABEL[service]} | {pattern} | {LABEL[c]} | {fmt(med('o1_fail_s'), 0)}/{fmt(med('o1_slow_s'), 0)} | "
                             f"{fmt(med('p95_ms'), 0)} | {fmt(med('replica_s'), 0)} | {fmt(med('cpu_s'), 1)} | "
                             f"{fmt(med('t_first_new_pod_s'), 1)} | {fmt(med('max_replicas'), 0)} | {fmt(med('scale_up_limit_snapshots'), 0)} |")
    # T4.9 RQ3.
    lines += ["", "## Tabel 4.9 RQ3 (deskriptif): *autoscaler* − B2 selama jendela beban (HL, interval 95%)", "",
              "| Layanan | Pola | Kontras | Δ fraksi buruk | Δ replika-detik |", "|---|---|---|---|---|"]
    for service in SERVICES:
        for pattern in PATTERNS:
            for c in ("h2p", "h3", "k1"):
                f_ = rq3[f"{service}/{pattern}/{c}-b2/fraction_bad"]
                r_ = rq3[f"{service}/{pattern}/{c}-b2/replica_s"]
                lines.append(f"| {SVC_LABEL[service]} | {pattern} | {LABEL[c]} − B2 | {fmt(f_.get('estimate'))} "
                             f"[{fmt(f_.get('lower'))}, {fmt(f_.get('upper'))}] | {fmt(r_.get('estimate'), 0)} "
                             f"[{fmt(r_.get('lower'), 0)}, {fmt(r_.get('upper'), 0)}] |")
    # T4.10 sensitivity.
    fa = sens["first_attempt_confirmatory"]
    s15 = sens["slo1500_confirmatory_exploratory"]
    lines += ["", "## Tabel 4.10 Sensitivitas dan eksploratori", "",
              f"- Uji konfirmatori dengan percobaan pertama setiap sel: n = {fa['n']}, p(>0) = {fmt(fa['test']['p_greater'])}, "
              f"HL = {fmt(fa['HL']['estimate'])}.",
              f"- SLO 1.500 ms (eksploratori): p(>0) = {fmt(s15['test']['p_greater'])}, HL = {fmt(s15['HL']['estimate'])}.",
              f"- Uji tanda pada selisih konfirmatori (sensitivitas, m-10): p(>0) = "
              f"{fmt(sens['sign_test_confirmatory_sensitivity']['p_greater'])}, p(<0) = "
              f"{fmt(sens['sign_test_confirmatory_sensitivity']['p_less'])}.",
              f"- Korelasi residu *lag*-1 di dalam blok (eksploratori): {fmt(sens['lag1_residual_corr'], 3)}.",
              "", "| Strata | n H2p / H3 | A12 (H2p > H3) | Mann–Whitney p dua sisi |", "|---|---|---|---|"]
    for k, v in sens["mann_whitney_h2p_vs_h3"].items():
        lines.append(f"| {k} | {v['n'][0]} / {v['n'][1]} | {fmt(v['A12'], 3)} | {fmt(v.get('p_two_sided'), 3)} |")
    lines += ["", "## Tabel 4.11 *Run* ulang per konfigurasi dan DQ", "", "| Sel | Ulang | DQ gagal |", "|---|---|---|"]
    for k, v in sorted(reps.items()):
        lines.append(f"| {k} | {v['repeats']} | {', '.join(f'{q}×{n}' for q, n in sorted(v['failed_dq'].items())) or '—'} |")
    lines += ["", "## Tabel 4.12 Kovariat per *run* (bukan eksklusi)", "",
              "| *Run* | Fase HPA (s) | `ScalingActive` sejak mulai k6 (s) | Tunda (s) | CPU k6 maks | *Throttling* k6 maks | CPU dependensi maks | *Steal* maks | Periode HPA (s) | Masuk deret H2p / kedatangan setelah Ready (s) | CPU per permintaan pemanasan (ms) | Baris `sessions` sebelum *reset* | *Thread executor* | Jeda *watcher* p95 (s) |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: r.get("run_id") or ""):
        if r.get("error"):
            continue
        lines.append(f"| {r['run_id']} | {fmt(r.get('hpa_phase_s'), 1)} | {fmt(r.get('scaling_active_from_k6_start_s'), 1)} | "
                     f"{fmt(r.get('delay_s'), 2)} | {fmt(r.get('k6_cpu_max'), 3)} | "
                     f"{fmt(r.get('k6_throttle_max'), 3)} | {fmt(r.get('deps_cpu_max'), 3)} | {fmt(r.get('steal_max'), 4)} | "
                     f"{fmt(r.get('hpa_metric_update_period_s'), 1)} | {fmt(r.get('series_entry_h2p_after_ready_s'), 1)} / "
                     f"{fmt(r.get('series_entry_arrival_after_ready_s'), 1)} | {fmt(r.get('cpu_per_request_warmup_ms'), 2)} | "
                     f"{fmt(r.get('auth_sessions_rows_before_reset'))} | {fmt(r.get('executor_threads'))} | "
                     f"{fmt(r.get('watcher_gap_p95_s'), 1)} |")
    if ladder_summary:
        lines += ["", "## Tabel 4.13 Ringkasan *ladder* (bahan BAB 3/4)", ""]
        lines += ladder_summary
    return "\n".join(lines) + "\n"


# ── Figures ───────────────────────────────────────────────────────────────────

def _style(ax, title, label):
    ax.set_title(title, color=INK, fontsize=10, loc="left")
    ax.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=8)
    ax.figure.text(0.99, 0.01, label, ha="right", va="bottom", fontsize=7, color="#a32121")


def figures(results: Path, cfg, rows, cells, inf):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = results / "analysis" / "figures"
    out.mkdir(parents=True, exist_ok=True)
    label = cfg.get("data_label", "")
    made = []
    # Gambar 4.1: fraction bad per configuration, one panel per stratum.
    fig, axes = plt.subplots(2, 2, figsize=(9, 6), sharey=False)
    for i, service in enumerate(SERVICES):
        for j, pattern in enumerate(PATTERNS):
            ax = axes[i][j]
            for k, c in enumerate(CONFIGS):
                x = [conf[c]["fraction_bad"] for (s, p, _), conf in cells.items() if s == service and p == pattern and c in conf]
                if x:
                    ax.scatter([k] * len(x), x, s=36, color=COLOR[c], marker=MARKER[c], edgecolor="white", linewidth=1, zorder=3)
                    ax.hlines(np.median(x), k - 0.25, k + 0.25, color=INK, linewidth=2, zorder=4)
            ax.set_xticks(range(len(CONFIGS)), [LABEL[c] for c in CONFIGS])
            ax.set_ylabel("fraksi permintaan buruk", fontsize=8, color=INK2)
            _style(ax, f"{SVC_LABEL[service]} · {pattern}", "")
    fig.text(0.99, 0.005, label, ha="right", va="bottom", fontsize=7, color="#a32121")
    fig.suptitle("Gambar 4.1 Fraksi permintaan buruk per konfigurasi (titik = blok, garis = median)", fontsize=10, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.02, 1, 0.95))
    p = out / "gambar-4-1-fraksi-buruk.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    made.append(p.name)
    # Gambar 4.2: forest plot of S and E with HL intervals and delta_min.
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ylab, y = [], 0
    dmin = inf["delta_min"]
    for key, pattern in (("primary_spike", "spike"), ("secondary_gradual", "gradual")):
        for service in SERVICES:
            e = inf[key][service]
            for name, hl, col in (("S = H2p − H3", e["HL_S"], COLOR["h2p"]), ("E = K1 − H3", e["HL_E"], COLOR["k1"])):
                if hl.get("estimate") is not None:
                    lo = hl["lower"] if np.isfinite(hl["lower"]) else hl["estimate"]
                    hi = hl["upper"] if np.isfinite(hl["upper"]) else hl["estimate"]
                    ax.hlines(y, lo, hi, color=col, linewidth=2)
                    ax.plot(hl["estimate"], y, marker="o", color=col, markersize=7, markeredgecolor="white")
                diffs = e["S"] if name.startswith("S") else e["E"]
                ax.scatter(diffs, [y + 0.18] * len(diffs), s=10, color=INK2, zorder=3)
                ylab.append(f"{SVC_LABEL[service]} · {pattern} · {name}")
                y += 1
    ax.axvline(0, color=INK2, linewidth=1)
    for d, ls in ((dmin, "--"), (dmin / 2, ":"), (2 * dmin, ":")):
        ax.axvline(d, color="#a32121", linewidth=1, linestyle=ls)
    ax.set_yticks(range(len(ylab)), ylab, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("selisih fraksi buruk di dalam blok (positif = konfigurasi pertama lebih buruk)\n"
                  "bulatan = HL, garis = interval 95%, titik abu = selisih per blok\n"
                  "merah putus = δ_min; merah titik-titik = ½ × dan 2 × δ_min",
                  fontsize=8, color=INK2)
    _style(ax, "Gambar 4.2 S dan E per strata", label)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    p = out / "gambar-4-2-kontras-s-e.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    made.append(p.name)
    # Gambar 4.3: replica timelines (first block of each stratum), direct-labelled.
    for service in SERVICES:
        for pattern in PATTERNS:
            blocks = sorted(b for (s, p, b) in cells if s == service and p == pattern)
            if not blocks:
                continue
            confs = cells[(service, pattern, blocks[0])]
            present = [c for c in CONFIGS if c in confs]
            fig, axes = plt.subplots(len(present), 1, figsize=(8, 1.1 * len(present) + 1.2), sharex=True, sharey=True,
                                     squeeze=False)
            from matplotlib.ticker import MaxNLocator
            for ax, c in zip(axes[:, 0], present):
                r = confs[c]
                snaps = jsonl(results / "runs" / r["run_id"] / "pod-timeline.jsonl")
                t = [s["ts"] - r["t0"] for s in snaps]
                n = [sum(1 for p_ in s["pods"] if p_.get("app") == service and not p_.get("deleting")) for s in snaps]
                ax.axvspan(120, 540, color=GRID, alpha=0.5, zorder=0)
                ax.step(t, n, where="post", color=COLOR[c], linewidth=2)
                ax.text(0.005, 0.85, LABEL[c], transform=ax.transAxes, fontsize=8, color=INK, va="top")
                ax.yaxis.set_major_locator(MaxNLocator(integer=True, nbins=4))
                _style(ax, "", "")
            axes[-1, 0].set_xlabel("waktu k6 (s); area abu = jendela beban [120, 540)", fontsize=8, color=INK2)
            fig.text(0.005, 0.5, "replika", rotation=90, va="center", fontsize=8, color=INK2)
            fig.suptitle(f"Gambar 4.3 Replika per konfigurasi — {SVC_LABEL[service]} · {pattern} · blok {blocks[0]}",
                         fontsize=10, x=0.01, ha="left")
            fig.text(0.99, 0.005, label, ha="right", va="bottom", fontsize=7, color="#a32121")
            fig.tight_layout(rect=(0.02, 0.02, 1, 0.95))
            p = out / f"gambar-4-3-replika-{SVC_LABEL[service]}-{pattern}.png"
            fig.savefig(p, dpi=150)
            plt.close(fig)
            made.append(p.name)
    # Gambar 4.4: the two signals per pod at the onset (H2p run vs H3 run), shipping spike.
    blocks = sorted(b for (s, p, b) in cells if s == "shipping-rate-service" and p == "spike")
    if blocks:
        confs = cells[("shipping-rate-service", "spike", blocks[0])]
        fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
        for ax, c, series, ylabel in ((axes[0], "h2p", "k2_cpu_ready", "CPU per pod (core), deret H2p"),
                                      (axes[1], "h3", "k2_arrived", "laju kedatangan per pod (req/s), deret H3")):
            if c not in confs:
                continue
            r = confs[c]
            for key, (ts, vs) in prom_series(results / "runs" / r["run_id"], series).items():
                ax.plot(ts - r["t0"], vs, color=COLOR[c], linewidth=1.5, alpha=0.9)
            ax.axvline(120, color=INK2, linewidth=1, linestyle="--")
            ax.set_xlim(60, 400)
            ax.set_xlabel("waktu k6 (s)", fontsize=8, color=INK2)
            ax.set_ylabel(ylabel, fontsize=8, color=INK2)
            _style(ax, f"{LABEL[c]}", "")
        fig.text(0.99, 0.005, label, ha="right", va="bottom", fontsize=7, color="#a32121")
        fig.suptitle("Gambar 4.4 Sinyal yang dibaca HPA di sekitar onset (shipping · spike)", fontsize=10, x=0.01, ha="left")
        fig.tight_layout(rect=(0, 0.02, 1, 0.93))
        p = out / "gambar-4-4-sinyal-onset.png"
        fig.savefig(p, dpi=150)
        plt.close(fig)
        made.append(p.name)
    return made


# ── Ladders ───────────────────────────────────────────────────────────────────

def ladder_steps(ladder_dir: Path, slo_ms: float, counter="arrived"):
    """counter: the counter whose shortfall makes one pod 'blind' (K2: arrivals = served + shed; topik A: received,
    Part 23 §23.8 definitions). The received columns appear only when the ladder exported them (topik A)."""
    meta = read_json(ladder_dir / "metadata.json", {})
    raw = k2_raw.load(ladder_dir)
    step_s = k2_raw_duration(meta.get("step", "2m"))
    start, ms, st = (np.array(raw[k]) for k in ("start", "ms", "status"))
    scn = np.array(raw["scenario"], dtype=object)
    ok = (st >= 200) & (st < 400)
    cpu = prom_series(ladder_dir, "k2_cpu_all")
    arrived = prom_series(ladder_dir, "k2_arrived")
    shed = prom_series(ladder_dir, "k2_shed")
    inflight = prom_series(ladder_dir, "inflight")
    waiting = prom_series(ladder_dir, "bulkhead_waiting")
    thr = prom_series(ladder_dir, "cpu_throttled_ratio")
    up = prom_series(ladder_dir, "up_services")
    ready = prom_series(ladder_dir, "pod_ready")
    received = prom_series(ladder_dir, "k2_received") if (ladder_dir / "prom_k2_received.json").exists() else None
    steps = []
    for name, t_start in sorted(raw["starts"].items(), key=lambda kv: kv[1]):
        rate = float(name.split("_")[1].replace("rps", "").replace("p", "."))
        a, b = t_start + 30.0, t_start + step_s     # skip the first 30 s of each step
        m = (scn == name) & (start >= a) & (start < b)
        n = int(m.sum())
        lat = np.where(ok[m], ms[m], np.inf)

        def mean_over(series, lo, hi, agg=np.sum):
            vals = []
            for ts, vs in series.values():
                sel = (ts >= lo) & (ts < hi)
                if sel.any():
                    vals.append(vs[sel])
            if not vals:
                return None
            ln = min(len(v) for v in vals)
            return float(np.mean(agg(np.vstack([v[:ln] for v in vals]), axis=0)))
        steps.append({
            "rate": rate, "requests": n, "attempted_rps": n / (b - a), "goodput_rps": float(ok[m].sum()) / (b - a),
            "error_pct": 100.0 * float((~ok[m]).mean()) if n else None,
            "shed_pct": 100.0 * float((st[m] == 503).mean()) if n else None,
            "p50_ms": pctl(lat, 50), "p95_ms": pctl(lat, 95), "p99_ms": pctl(lat, 99),
            "p95_ok_ms": pctl(ms[m][ok[m]], 95),
            "fraction_bad": float(((~ok[m]) | (ms[m] > slo_ms)).mean()) if n else None,
            "cpu_cores_total": mean_over(cpu, t_start + 60, b),
            "arrived_recorded_rps": mean_over(arrived, t_start + 75, b + 5),
            "k6_rps_same_window": float(((scn == name) & (start >= t_start + 15) & (start < b)).sum()) / (b - t_start - 15),
            "shed_recorded_rps": mean_over(shed, t_start + 75, b + 5),
            "inflight_mean": mean_over(inflight, t_start + 30, b, np.max),
            "bulkhead_waiting_mean": mean_over(waiting, t_start + 30, b, np.max),
            "throttled_ratio": mean_over(thr, t_start + 60, b, np.max),
            "up_min": min((float(vs[(ts >= a) & (ts < b)].min()) for ts, vs in up.values()
                           if ((ts >= a) & (ts < b)).any()), default=None),
            "ready_min": min((float(vs[(ts >= a) & (ts < b)].min()) for ts, vs in ready.values()
                              if ((ts >= a) & (ts < b)).any()), default=None),
        })
        st_ = steps[-1]
        if received is not None:
            st_["received_recorded_rps"] = mean_over(received, t_start + 75, b + 5)
        # §19.3.3: one pod is "blind" when the arrival counter, the scrape or the readiness probe fails.
        rec = st_["received_recorded_rps"] if counter == "received" and received is not None else st_["arrived_recorded_rps"]
        st_["counter_blind"] = (rec is not None and st_["k6_rps_same_window"] > 0
                                and rec < 0.95 * st_["k6_rps_same_window"])
        st_["blind"] = bool(st_["counter_blind"] or (st_["up_min"] is not None and st_["up_min"] < 1)
                            or (st_["ready_min"] is not None and st_["ready_min"] < 1))
    return meta, steps


def k2_raw_duration(text):
    total, num = 0.0, ""
    for ch in str(text):
        if ch.isdigit() or ch == ".":
            num += ch
        else:
            total += float(num) * {"s": 1, "m": 60, "h": 3600}[ch]
            num = ""
    return total + (float(num) if num else 0.0)


REPLICATES_NEAR_C = 3       # §19.3.3: 3 replicates per step around C_SLO [DEC v0.7]
NEAR_C = 0.10               # "langkah rapat" = within 10% of C_SLO
CENSOR_GRID_TOP = 6.0       # m-6: an unreached collapse may be censored only after the grid reached 6 x C_SLO (§19.3.5 d)
SESSION_SPREAD_MAX = 0.20   # §19.3.3: > 20% between the two ladder sessions -> r recomputed with the measured margin
CPU_REPEAT_TOL = 0.03       # K-2 (c): CPU(1.1 L*) of the two ladder sessions within +-3% (trigger tolerance)
TRIGGER_TOL = 0.03          # §19.3.1: metric/target at 1.1 L* within 1.10 +- 0.03


def step_passes(s, slo_ms):
    return s["p95_ms"] is not None and s["p95_ms"] <= slo_ms and (s["error_pct"] or 0) <= 1.0


def by_rate(steps):
    groups = {}
    for s in steps:
        groups.setdefault(s["rate"], []).append(s)
    return dict(sorted(groups.items()))


def mean_of(reps, key):
    vals = [s[key] for s in reps if s.get(key) is not None and np.isfinite(s[key])]
    return float(np.mean(vals)) if vals else None


def c_slo_rule(steps, slo_ms):
    """M-4 (2026-10-22): a rate passes when every replicate passes; C_SLO = the highest passing rate whose
    lower rates all pass (the walk stops at the first failing rate)."""
    c = None
    for rate, reps in by_rate(steps).items():
        if not all(step_passes(s, slo_ms) for s in reps):
            break
        c = rate
    return c


def derive(steps, slo_ms, f=0.8):
    """Numbers the frozen rules derive from the N = 1 steps of one K round (indicative in kind).
    Replicates of a rate are pooled by their mean (CPU, shed) and judged by the all-replicates rule."""
    groups = by_rate(steps)
    c_slo = c_slo_rule(steps, slo_ms)
    plateau = max((s["goodput_rps"] for s in steps), default=None)
    curve = [(rate, mean_of(reps, "cpu_cores_total")) for rate, reps in groups.items()
             if mean_of(reps, "cpu_cores_total") is not None]
    out = {"C_SLO": c_slo, "goodput_plateau": plateau, "cpu_curve": curve,
           "replicates": {rate: len(reps) for rate, reps in groups.items()}}
    if not c_slo:
        return out
    l_star = f * c_slo
    low = [(x, y) for x, y in curve if x <= c_slo * 1.05]
    t_cpu = float(np.interp(1.1 * l_star, *zip(*low))) / 1.1 if len(low) >= 2 else None
    cpu_c = mean_of(groups[c_slo], "cpu_cores_total")
    taus = []
    for rate, reps in groups.items():
        cpu, shed = mean_of(reps, "cpu_cores_total"), mean_of(reps, "shed_recorded_rps")
        if rate > c_slo and cpu and cpu_c is not None and shed:
            taus.append({"rate": rate, "c_tolak_ms": 1000.0 * (cpu - cpu_c) / shed,
                         "throttled": mean_of(reps, "throttled_ratio")})
    # lambda_runtuh components (§19.3.3; v0.8.3 K-1 b): the lowest rate at which counter, scrape or probe go
    # blind, and the lowest rate above C_SLO at which goodput falls below C_SLO (acceptance criterion of K,
    # §19.3.3) in any replicate.
    blind = next((rate for rate, reps in groups.items() if any(s.get("blind") for s in reps)), None)
    goodput = next((rate for rate, reps in groups.items()
                    if rate > c_slo and any(s["goodput_rps"] < c_slo for s in reps)), None)
    above = [r for r in groups if r > c_slo]
    near = [r for r in groups if c_slo * (1 - NEAR_C) <= r <= c_slo * (1 + NEAR_C)]
    out.update(L_star=l_star, T_CPU_cores=t_cpu, lambda0=0.2 * c_slo, K=math.ceil(c_slo * slo_ms / 1000.0),
               cpu_at_C=cpu_c, c_tolak=taus, lambda_collapse_first_step=blind, goodput_collapse_first_step=goodput,
               next_rate_above_C=min(above) if above else None,
               replicates_near_C_ok=(bool(above) and min(above) <= c_slo * (1 + NEAR_C)
                                     and all(len(groups[r]) >= REPLICATES_NEAR_C for r in near + [min(above)])),
               highest_step=max(groups))
    return out


def ladder_k(meta, cfg):
    """K the ladder ran with: --max-inflight, else the session default of the service."""
    k = meta.get("max_inflight")
    if k is None:
        k = ((cfg.get("services") or {}).get(meta.get("service")) or {}).get("max_inflight")
    return k


def ladder_session(meta):
    if meta.get("session"):
        return str(meta["session"])
    start = meta.get("start")
    return time.strftime("%Y-%m-%d", time.gmtime(start)) if start else "?"


def r_rule(ratios, f=0.8):
    """r = min over services of 0.8 x lambda_collapse / C_SLO, floored to 0.1, then shifted off r/f integers."""
    r = math.floor(min(ratios) * 0.8 * 10 + 1e-9) / 10
    while abs(r / f - round(r / f)) <= 0.05 * (r / f):
        r = round(r - 0.1, 1)
    return r


def informativity(r, f, cpu1_at_peak, t_cpu):
    rate_req = min(math.ceil(r / f), 4)
    cpu_req = min(math.ceil(cpu1_at_peak / t_cpu), 4) if (cpu1_at_peak and t_cpu) else None
    return {"rate_requests": rate_req, "cpu_requests": cpu_req, "informative": cpu_req is not None and rate_req != cpu_req}


def ladder_cmd(args):
    results = Path(args.dir)
    cfg = read_json(results / "k2-config.json", {})
    if cfg.get("design") == "topik-a":
        import k2_topik_a
        return k2_topik_a.ladder_cmd(results, cfg)
    slo = float(cfg.get("slo_ms", 1000))
    out, md = {}, []
    for d in sorted((results / "ladders").glob("*")):
        if not (d / "k6-results.json.gz").exists():
            continue
        meta, steps = ladder_steps(d, slo)
        derived = derive(steps, slo, cfg.get("f", 0.8)) if meta.get("replicas", 1) == 1 else {}
        out[d.name] = {"meta": {k: meta.get(k) for k in ("service", "replicas", "rates", "cpu_limit", "max_inflight", "slots",
                                                          "start", "session")},
                       "steps": steps, "derived": derived}
        md += [f"### {d.name} — {meta.get('service')} N={meta.get('replicas')} limit {meta.get('cpu_limit')} "
               f"K={meta.get('max_inflight')} W={meta.get('slots')}", "",
               "| req/s | attempted | goodput | error % | shed % | p50 | p95 | p95 ok | CPU (core) | arrived rec. | k6 | shed rec. | inflight | waiting | throttled | up min | ready min | blind |",
               "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for s in steps:
            md.append("| " + " | ".join(fmt(s[k], 2) if isinstance(s[k], float) else fmt(s[k]) for k in (
                "rate", "attempted_rps", "goodput_rps", "error_pct", "shed_pct", "p50_ms", "p95_ms", "p95_ok_ms",
                "cpu_cores_total", "arrived_recorded_rps", "k6_rps_same_window", "shed_recorded_rps", "inflight_mean",
                "bulkhead_waiting_mean", "throttled_ratio", "up_min", "ready_min", "blind")) + " |")
        if derived:
            md += ["", "Turunan aturan (indikatif): " + json.dumps(derived, default=str), ""]
        md.append("")
    (results / "analysis").mkdir(parents=True, exist_ok=True)
    (results / "analysis" / "ladders.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    (results / "analysis" / "ladders.md").write_text(f"# Ladder — {cfg.get('data_label', '')}\n\n" + "\n".join(md), encoding="utf-8")
    print("\n".join(md))
    return md


def transient_rows(results: Path, slo_ms: float, design="k2"):
    """K-1 (a): B1/B2 runs lambda0 -> lambda_p (k2_runner.py transient), one row per run. design "topik-a" adds the
    R03 inputs of Part 23 in the R59 window (k6 t 190-540 s): up, Ready and received counter / k6 rate."""
    rows = []
    for d in sorted((results / "transients").glob("*")):
        meta = read_json(d / "metadata.json", {})
        run = meta.get("run", {})
        if not run or not (d / "k6-results.json.gz").exists():
            continue
        raw = k2_raw.load(d)
        t0 = raw["t0"]
        if t0 is None:
            continue
        start, ms, st = (np.array(raw[k]) for k in ("start", "ms", "status"))
        ok = (st >= 200) & (st < 400)
        w = (start >= t0 + k2_raw.LOAD_WINDOW[0]) & (start < t0 + k2_raw.LOAD_WINDOW[1])
        late = (start >= t0 + k2_raw.ONSET + 70) & (start < t0 + k2_raw.LOAD_WINDOW[1])   # 60 s after the 10 s rise
        span = k2_raw.LOAD_WINDOW[1] - k2_raw.ONSET - 70
        aq = jsonl(d / "accept-queue.jsonl")
        per_pod = {}
        for q in aq:
            if q.get("listen_overflows") is not None:
                per_pod.setdefault(q["pod"], []).append(q["listen_overflows"])
        overflows = sum(v[-1] - v[0] for v in per_pod.values()) if per_pod else None
        rows.append({"name": d.name, "service": run.get("service"), "config": run.get("config"),
                     "replicas": meta.get("replicas"), "peak_rate": meta.get("peak_rate"), "base_rate": meta.get("base_rate"),
                     "K": meta.get("max_inflight"), "session": meta.get("session"),
                     "fraction_bad": float(((~ok[w]) | (ms[w] > slo_ms)).mean()) if w.any() else None,
                     "goodput_after_60s_rps": float(ok[late].sum()) / span,
                     "accept_queue_max": max((q.get("max_recv_q", 0) for q in aq), default=None),
                     "listen_overflows": overflows})
        if design == "topik-a":
            import k2_topik_a
            rows[-1].update(k2_topik_a.transient_extras(d, t0, start))
    return rows


def round_summary(ladders, slo, f):
    """One K round: steps of every ladder of the round, per session and pooled."""
    per_session = {}
    for name, d in ladders:
        per_session.setdefault(ladder_session(d["meta"]), []).extend(d["steps"])
    sessions = {sess: derive(steps, slo, f) for sess, steps in sorted(per_session.items())}
    pooled = derive([s for _, d in ladders for s in d["steps"]], slo, f)
    cs = [v["C_SLO"] for v in sessions.values() if v.get("C_SLO")]
    return {"ladders": [n for n, _ in ladders], "sessions": sessions, "pooled": pooled,
            "C_SLO": min(cs) if cs else None,                      # the lower of the sessions (§19.3.3)
            "C_SLO_session_spread": (max(cs) - min(cs)) / min(cs) if len(cs) >= 2 else None}


def k_rounds(ladders, cfg, slo, f):
    """M-4 / F21: N = 1 ladders grouped by (K, W) in time order = the rounds of the K <-> C loop."""
    groups = {}
    for name, d in ladders:
        key = (ladder_k(d["meta"], cfg), d["meta"].get("slots"))
        groups.setdefault(key, []).append((name, d))
    ordered = sorted(groups.items(), key=lambda kv: min(d["meta"].get("start") or 0 for _, d in kv[1]))
    rounds = [{"K": k, "W": w, **round_summary(lads, slo, f)} for (k, w), lads in ordered]
    status = {"rounds": len(rounds)}
    if not rounds or rounds[-1]["C_SLO"] is None:
        return rounds, {**status, "converged": False, "K_final": None, "reason": "tidak ada C_SLO"}
    last = rounds[-1]
    k_implied = math.ceil(last["C_SLO"] * slo / 1000.0)
    if len(rounds) >= 2 and rounds[-2]["C_SLO"] and abs(last["C_SLO"] - rounds[-2]["C_SLO"]) <= NEAR_C * rounds[-2]["C_SLO"]:
        conv, reason = True, "C_SLO berubah <= 10% antara dua putaran berurutan"
    elif last["K"] == k_implied:
        conv, reason = True, "titik tetap: K putaran = ceil(C_SLO x SLO)"
    elif len(rounds) >= 3:
        conv, reason = False, "3 putaran tanpa konvergensi: K putaran terakhir dipakai, deviasi bertanggal"
    else:
        return rounds, {**status, "converged": False, "K_final": None, "next_K": k_implied,
                        "reason": f"putaran berikutnya diperlukan dengan K = {k_implied}"}
    return rounds, {**status, "converged": conv, "K_final": last["K"], "K_implied_by_last_C": k_implied, "reason": reason}


def per_pod_curve(d, n):
    """(per-pod rate, per-pod CPU) of an N-pod ladder."""
    return [(rate / n, mean_of(reps, "cpu_cores_total") / n) for rate, reps in by_rate(d["steps"]).items()
            if mean_of(reps, "cpu_cores_total") is not None]


def n_pod_checks(lad_n, curve1, l_star, t_cpu, cfg):
    """§19.3.1 trigger equivalence on N pods and g(N) (K-2 b): per-pod metric/target at 1.1 L* for H2p (CPU)
    and H3/K1 (arrivals), and g(N) = CPU per pod(N) / CPU per pod(1) at L*."""
    out = {}
    if not curve1 or not l_star or not t_cpu:
        return out
    cpu1_l = float(np.interp(l_star, *zip(*curve1)))
    for name, d in lad_n:
        n = d["meta"]["replicas"]
        pts = per_pod_curve(d, n)
        if len(pts) < 2:
            continue
        cpu_n = lambda x: float(np.interp(x, *zip(*pts)))  # noqa: E731
        arr = [(rate / n, mean_of(reps, "arrived_recorded_rps") / n) for rate, reps in by_rate(d["steps"]).items()
               if mean_of(reps, "arrived_recorded_rps") is not None]
        ratio_h3 = float(np.interp(1.1 * l_star, *zip(*arr))) / l_star if len(arr) >= 2 else None
        ratio_h2p = cpu_n(1.1 * l_star) / t_cpu
        out[f"N={n}"] = {"ladder": name, "g_N": cpu_n(l_star) / cpu1_l if cpu1_l else None,
                         "ratio_h2p_at_1.1L": ratio_h2p, "ratio_h3_at_1.1L": ratio_h3,
                         "equivalent": all(x is not None and abs(x - 1.1) <= TRIGGER_TOL for x in (ratio_h2p, ratio_h3))}
    return out


def calibrate(results: Path, cfg: dict):
    """The numbers the frozen rules give (§19.3.1, §19.3.3, §19.3.5 c), with the v0.8.3 guards: all-replicates
    rule for C_SLO, K rounds and K final, lower of two sessions, lambda_runtuh = min(blind, goodput collapse,
    transient collapse) only from K final, censoring only after 6 x C_SLO, CPU1(lambda_p) interpolated on K final,
    HPA replay for informativity, g(N), CPU-per-request repeatability."""
    slo, f = float(cfg.get("slo_ms", 1000)), float(cfg.get("f", 0.8))
    base_limit = cfg.get("cpu_limit", "500m")
    lad = read_json(results / "analysis" / "ladders.json", {})
    trans = transient_rows(results, slo)
    out = {"label": cfg.get("data_label"), "f": f, "slo_ms": slo, "services": {}, "transients": trans}
    ratios, blocked = [], []
    for service in SERVICES:
        mine = [(n, d) for n, d in sorted(lad.items()) if d["meta"].get("service") == service]
        n1 = [(n, d) for n, d in mine if d["meta"].get("replicas", 1) == 1
              and (d["meta"].get("cpu_limit") or base_limit) == base_limit]
        if not n1:
            continue
        rounds, k_status = k_rounds(n1, cfg, slo, f)
        e = {"rounds": [{k: v for k, v in r.items() if k != "pooled"} | {"C_SLO_pooled": r["pooled"].get("C_SLO")}
                        for r in rounds], "K_status": k_status}
        out["services"][service] = e
        k_final = k_status.get("K_final")
        if k_final is None:
            e["guard"] = "K final belum ada: lambda_runtuh, c_tolak dan CPU1(lambda_p) tidak dihitung (M-4)"
            blocked.append(service)
            continue
        fin = rounds[-1]
        d = fin["pooled"]
        c = fin["C_SLO"]
        l_star = f * c
        low = [(x, y) for x, y in d["cpu_curve"] if x <= c * 1.05]
        t_cpu = float(np.interp(1.1 * l_star, *zip(*low))) / 1.1 if len(low) >= 2 else None
        sess = fin["sessions"]
        blind = [v.get("lambda_collapse_first_step") for v in sess.values() if v.get("lambda_collapse_first_step")]
        good = [v.get("goodput_collapse_first_step") for v in sess.values() if v.get("goodput_collapse_first_step")]
        b1_fail = [t["peak_rate"] for t in trans if t["service"] == service and t["config"] == "b1"
                   and t["K"] == k_final and t["goodput_after_60s_rps"] < c]
        observed = [x for x in (min(blind, default=None), min(good, default=None), min(b1_fail, default=None)) if x]
        top = max(v.get("highest_step") or 0 for v in sess.values())
        if observed:
            lam, censored, valid = min(observed), False, True
        else:
            lam, censored = top, True
            valid = top >= CENSOR_GRID_TOP * c
        e.update({"K_final": k_final, "C_SLO": c, "C_SLO_session_spread": fin["C_SLO_session_spread"],
                  "session_spread_exceeds_20pct": (fin["C_SLO_session_spread"] or 0) > SESSION_SPREAD_MAX,
                  "replicates_near_C_ok": all(v.get("replicates_near_C_ok") for v in sess.values()),
                  "L_star": l_star, "T_CPU_m": round(1000 * t_cpu) if t_cpu else None, "lambda0": round(0.2 * c, 1),
                  "K_implied": math.ceil(c * slo / 1000.0),
                  "lambda_runtuh": lam, "lambda_runtuh_parts": {"buta": min(blind, default=None),
                                                                "runtuh_goodput": min(good, default=None),
                                                                "transien_B1": min(b1_fail, default=None)},
                  "lambda_runtuh_censored": censored, "lambda_runtuh_valid": valid, "highest_step": top,
                  "c_tolak": d.get("c_tolak"), "cpu_at_C": d.get("cpu_at_C"), "goodput_plateau_500m": d.get("goodput_plateau"),
                  "cpu_curve": d["cpu_curve"]})
        if not valid:
            e["guard"] = f"lambda_runtuh tidak tercapai dan grid hanya sampai {top} < 6 x C_SLO: naikkan grid (m-6)"
            blocked.append(service)
        else:
            ratios.append(lam / c)
        # K-2 (c): CPU per request at 1.1 L* in each session.
        cpu_s = {}
        for sname, v in sess.items():
            if len(v["cpu_curve"]) >= 2:
                cpu_s[sname] = float(np.interp(1.1 * l_star, *zip(*v["cpu_curve"])))
        e["cpu_at_1.1L_per_session"] = cpu_s
        if len(cpu_s) >= 2:
            vals = list(cpu_s.values())
            e["cpu_repeatability_ok"] = (max(vals) - min(vals)) / min(vals) <= CPU_REPEAT_TOL
        # Check (c): plateau at limit 1000m on K final.
        hi = [dd for _, dd in mine if dd["meta"].get("replicas", 1) == 1 and dd["meta"].get("cpu_limit") == "1000m"
              and ladder_k(dd["meta"], cfg) == k_final]
        plateau_hi = max((s["goodput_rps"] for dd in hi for s in dd["steps"]), default=None)
        e["goodput_plateau_1000m"] = plateau_hi
        ratio_c = plateau_hi / d["goodput_plateau"] if plateau_hi and d.get("goodput_plateau") else None
        e["check_c_ratio_1000_over_500"] = ratio_c
        e["check_c_slot_or_cpu_limited"] = (None if ratio_c is None else
                                            ("dibatasi CPU (>= 1.5)" if ratio_c >= 1.5 else "dibatasi slot (< 1.5)"))
        # §19.3.1 / K-2 (b): N-pod ladders on K final.
        lad_n = [(n, dd) for n, dd in mine if (dd["meta"].get("replicas") or 1) > 1 and ladder_k(dd["meta"], cfg) == k_final]
        e["n_pod"] = n_pod_checks(lad_n, d["cpu_curve"], l_star, t_cpu, cfg)
    if ratios and not blocked:
        r = r_rule(ratios, f)
        out["r"], out["delta_min"] = r, S.delta_min(r)
        import k2_replay as R
        for service, e in out["services"].items():
            peak = round(r * e["C_SLO"], 1)
            e["lambda_p"] = peak
            # M-1 (b): CPU of one pod at the peak interpolated on the K-final curve (incl. the cost of shedding).
            cpu1 = float(np.interp(peak, *zip(*e["cpu_curve"])))
            e["cpu1_at_peak_cores"] = cpu1
            e["informativity_static"] = informativity(r, f, cpu1, (e["T_CPU_m"] or 0) / 1000.0 or None)
            trans_b1 = [t for t in trans if t["service"] == service and t["config"] == "b1" and t["K"] == e["K_final"]
                        and t["peak_rate"] == peak]
            e["transient_b1_at_lambda_p"] = trans_b1[-1] if trans_b1 else None
            if e["T_CPU_m"]:
                # M-1 (a): replay with the K-final curve; the B1 transient series replace it for the lone pod.
                traces = transient_traces(results, trans_b1[-1]["name"]) if trans_b1 else None
                e["informativity_replay"] = R.replay(
                    c_slo=e["C_SLO"], l_star=e["L_star"], t_cpu=e["T_CPU_m"] / 1000.0, lambda0=e["lambda0"],
                    lambda_p=peak, cpu_curve=R.interp_curve(e["cpu_curve"]), d_ready=float(cfg.get("pod_ready_s", 17.0)),
                    traces=traces, samples=int(cfg.get("replay_samples", 400)))
        # K-1 (d): B2 transient at lambda_p vs the steady N-pod step at the same total rate.
        for t in trans:
            if t["config"] != "b2":
                continue
            e = out["services"].get(t["service"], {})
            floor = None
            for name, dd in sorted(lad.items()):
                m = dd["meta"]
                if m.get("service") == t["service"] and m.get("replicas") == t["replicas"]:
                    reps = by_rate(dd["steps"]).get(t["peak_rate"])
                    if reps:
                        floor = mean_of(reps, "fraction_bad")
            t["floor_fraction_bad"] = floor
            t["passes_floor_plus_delta_min"] = (None if floor is None or t["fraction_bad"] is None else
                                                t["fraction_bad"] <= floor + out["delta_min"])
    else:
        out["r"] = None
        out["r_blocked_by"] = blocked or ["tidak ada ladder"]
    return out


def transient_traces(results: Path, name):
    """One-pod recording-rule series of a B1 transient run for the replay (k6 time)."""
    import k2_replay as R
    d = results / "transients" / name
    t0 = k2_raw.load(d)["t0"]
    out = {}
    for sig, series in (("h2p", "k2_cpu_ready"), ("h3", "k2_arrived")):
        cand = [tv for tv in prom_series(d, series).values()
                if len(tv[0]) and (tv[0] - t0).min() < 100 and (tv[0] - t0).max() > 400]
        if cand:
            out[sig] = R.trace_from_series(cand[0][0], cand[0][1], t0)
    return out


def calibrate_cmd(args):
    results = Path(args.dir)
    cfg = read_json(results / "k2-config.json", {})
    if cfg.get("design") == "topik-a":
        import k2_topik_a
        out = k2_topik_a.calibrate(results, cfg)
    else:
        out = calibrate(results, cfg)
    (results / "analysis" / "calibration.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    print(json.dumps(out, indent=1, default=str))


def report_cmd(args):
    results = Path(args.dir)
    cfg = read_json(results / "k2-config.json", {})
    if cfg.get("design") == "topik-a":
        import k2_topik_a
        return k2_topik_a.report(results, cfg)
    slo = float(cfg["slo_ms"])
    rows = collect(results, slo)
    skip = interrupted_blocks(results)
    cells = final_cells(rows, exclude=skip)
    if cfg.get("r") is None:
        sys.exit("k2-config.json has no r: delta_min (and every decision level) depends on it (Part 19 §19.3.7)")
    dmin = S.delta_min(float(cfg["r"]))
    testable = {k: (True if v is None and cfg.get("platform") == "kind" else v) for k, v in (cfg.get("testable") or {}).items()}
    # K-1 (e): the auth reading pattern is fixed from the pilot (pilot-rules) before the freeze.
    auth_pattern = cfg.get("auth_reading_pattern") or "spike"
    inf = inference(cells, dmin, testable, auth_pattern)
    inf["interrupted_blocks_excluded"] = sorted(skip)
    sens = sensitivity(rows, cells, dmin, skip)
    rq3 = rq3_vs_b2(cells)
    reps = repeats_table(rows)
    ladder_md = []
    if (results / "analysis" / "ladders.md").exists():
        ladder_md = (results / "analysis" / "ladders.md").read_text(encoding="utf-8").splitlines()[2:]
    md = tables_md(cfg, rows, cells, inf, sens, rq3, reps, ladder_md)
    (results / "analysis" / "tables.md").write_text(md, encoding="utf-8")
    made = figures(results, cfg, rows, cells, inf)
    res = {"label": cfg.get("data_label"), "runs": rows, "inference": inf, "sensitivity": sens, "rq3": rq3,
           "repeats": reps, "figures": made}
    (results / "analysis" / "results.json").write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    print(md)
    print("figures:", made)


def pilot_rules_cmd(args):
    """K-1 (d, e): rules read from the pilot runs of DIR (analysis/pilot-rules.json). The auth reading pattern
    is then copied into k2-config.json of the campaign by the operator before the freeze (gate 5)."""
    results = Path(args.dir)
    cfg = read_json(results / "k2-config.json", {})
    cells = final_cells(collect(results, float(cfg["slo_ms"])), exclude=interrupted_blocks(results))
    out = pilot_rules(cells, read_json(results / "analysis" / "calibration.json", {}))
    (results / "analysis" / "pilot-rules.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("ladder", "calibrate", "report", "pilot-rules"):
        p = sub.add_parser(name)
        p.add_argument("dir")
    args = ap.parse_args()
    {"ladder": ladder_cmd, "calibrate": calibrate_cmd, "report": report_cmd, "pilot-rules": pilot_rules_cmd}[args.cmd](args)


if __name__ == "__main__":
    main()
