#!/usr/bin/env python3
"""
Topik A (Part 23 v0.5.1) analysis — load shedding x scaling signal, implemented exactly as written in §23.4-§23.8.

k2_analysis.py dispatches here when k2-config.json has "design": "topik-a" (ladder, calibrate, report); the K2
code paths stay as they are. Pieces (Part 23 §23.12 butir 4):

  run_outcomes     K2 per-run outcomes + the topik A mechanism outputs of §23.5.5: three-component signal status
                   (metric unavailable to the HPA; available but short; pod NotReady), T_cukup-Ready and
                   T_cukup-sehat (censored at 420 s), composition (shed / other failures / slow), O1, error rate,
                   goodput, replica-seconds, CPU-seconds, g(N), age of the first pod at the onset, Ready transitions
  inference        RM1 = Holm over {H1, H5, H2} with p_H1 = max(p_H1a, p_TOST,H1b) (one-sided alpha 0.025),
                   RM2 = H3, RM4 = H4a (conditional on the saturation ratio); decision levels with the alpha of the
                   Holm step; H1b read on the 1 - 2 alpha HL interval of its step (four levels); H1 verdict; floor
                   note; delta = delta_min(r) with the levels at 1/2 x and 2 x delta; the pre-written sentences of
                   §23.6; HL of H3 per block type; protective effect B1-mati - B1-hidup
  descriptive      §23.5.6 A (lambda_p2 blocks) and B (dilayani-mati), per-block differences, medians and the R51
                   reading ("searah" only with every block on the reference sign; chance (1/2)^n, 0.125 at n = 3)
  calibrate        §23.8: C_SLO with the pooled-sample rule (R08), K rounds and the K acceptance criterion (R11),
                   plateau P, collapse threshold P / 2 (R45), lambda_buta_mati, lambda_runtuh_hidup, the lambda_p
                   margin 1.25 (R03) and R04, L*, T_CPU, lambda0, r, delta, b_perlu, N_perlu, saturation ratios for
                   L* = 0.7 / 0.8 / 0.9 x C, lambda_p2 conditions (R48), trigger tolerances per path (R18), the
                   laju-mati-T steps of round 1b
  transient_extras R03 inputs of a B1 transient in the R59 window (k6 t 190-540 s)

Part 23 v0.5.5 (2026-10-31, must-fix items of the post-ladder review, owner decision "Terapkan 4 must fix dulu"):
  MF-1  T_CPU of a session from the trigger check on its own sut node (session_t_cpu); per session the T_CPU in
        force, the CPU headroom (H2p CPU per pod of B1-hidup / T_CPU) and the rate headroom (lambda_p / L*), and the
        HL of H3 per session, reported with the RM2 sentence
  MF-2  H5 'didukung (kecil)' has its own sentence (the endpoint sentence needs HL >= delta); floor note
        'ketiganya runtuh' when laju-mati-T is at the floor too
  MF-3  the RM4 row is chosen from the saturation ratio of the campaign's own B1-hidup blocks (completed rate per pod
        in the R59 window / (1.1 x L*)): all < 1, all >= 1, or both sides ('campuran')

Naming (2026-11-01, owner decision "pisahkan hipotesis yang perlu dipisahkan"): the hypothesis H1c is H5, contrast S5;
H1 = H1a ∧ H1b stays one hypothesis (the claim "shedding is a prerequisite" needs both sides).

Part 23 v0.6 (2026-10-31, owner decision "Terapkan ke Part 23"): RM2 = H3', equivalence of CPU and rate within
m = one HPA cycle (bad fraction of B1-hidup x 15 / 420, frozen from the pilot as k2-config "h3_margin"), read on
the exact HL 95 % interval (TOST); b_H3' from b_rule_equiv; the combined claim of RM1 + RM2 with every branch
written in advance (combined_claim). The directional H3 of v0.5 is history (Part 23 §23.19).

Every table carries cfg["data_label"]. Statistics: scripts/k2/k2_stats.py (frozen, cross-checked with scipy).
"""

import json
import math
from pathlib import Path

import numpy as np

import k2_analysis as A
import k2_raw
import k2_stats as S
import k2lib as L

ALPHA = S.ALPHA_ONE_SIDED
SERVICE = "shipping-rate-service"
CONFIGS = ["b1-mati", "cpu-mati", "laju-mati", "laju-mati-t", "b1-hidup", "cpu-hidup", "laju-hidup", "dilayani-hidup",
           "dilayani-mati"]
LABEL = {"b1-mati": "B1-mati", "cpu-mati": "CPU-mati", "laju-mati": "laju-mati", "laju-mati-t": "laju-mati-T",
         "b1-hidup": "B1-hidup", "cpu-hidup": "CPU-hidup", "laju-hidup": "laju-hidup",
         "dilayani-hidup": "dilayani-hidup", "dilayani-mati": "dilayani-mati"}
# S = first - second; positive = the second configuration is better (fewer bad requests), Part 23 §23.4.
CONTRASTS = {"S1a": ("b1-hidup", "laju-hidup"), "S1b": ("b1-mati", "laju-mati"), "S5": ("laju-mati", "laju-mati-t"),
             "S2": ("laju-mati", "cpu-mati"), "S3": ("cpu-hidup", "laju-hidup"), "S4a": ("dilayani-hidup", "laju-hidup"),
             "S4b": ("dilayani-mati", "laju-mati"), "S4b_B1": ("dilayani-mati", "b1-mati"),
             "proteksi": ("b1-mati", "b1-hidup")}
LEVEL_MULTIPLIERS = (("delta", 1.0), ("half", 0.5), ("double", 2.0))
CENSOR_S = 420.0                      # T_cukup censoring: the load window after the onset (§23.5.5)
FLOOR_COLLAPSE = 0.95                 # §23.6 floor note
RATE_TEMPLATES = ("h3-received", "h3-served")
MIN_PAIRS = {"RM1_first_step": 7, "other": 6}   # §23.6: 1/2^n <= 0.0083 needs n >= 7; <= 0.025 needs n >= 6
CACHE_VERSION = 104                   # topik A per-run outcomes (separate from the K2 cache versions)
R59_WINDOW = (190.0, 540.0)           # k6 t window of the one-pod plateau (R59; MF-1, MF-3)
HPA_SYNC_S, WINDOW_S = 15.0, 420.0    # H3' margin m = one HPA cycle in the primary outcome (Part 23 v0.6, R61)


# ── Small helpers ─────────────────────────────────────────────────────────────

def _quantity(text):
    if text is None:
        return None
    text = str(text)
    if text.endswith("m"):
        return float(text[:-1]) / 1000.0
    if text.endswith("k"):
        return float(text[:-1]) * 1000.0
    return float(text)


def _metric_value(entry):
    """(kind, value) of one status.currentMetrics entry of an HPA."""
    kind = entry.get("type")
    if kind == "Pods":
        cur = (entry.get("pods") or {}).get("current") or {}
        return "Pods", (entry.get("pods") or {}).get("metric", {}).get("name"), _quantity(cur.get("averageValue"))
    if kind == "Resource":
        cur = (entry.get("resource") or {}).get("current") or {}
        return "Resource", (entry.get("resource") or {}).get("name"), _quantity(cur.get("averageValue"))
    return kind, None, None


def _latest(series, t):
    """Value of a (ts, vs) series at the last sample <= t, or None."""
    ts, vs = series
    i = np.searchsorted(ts, t, side="right") - 1
    return float(vs[i]) if i >= 0 and t - ts[i] <= 30.0 else None


def _pod_of(label):
    return json.loads(label).get("pod")


def _per_pod(run_dir, name):
    return {_pod_of(k): v for k, v in A.prom_series(run_dir, name).items() if _pod_of(k)}


def hl(d, conf=0.95):
    return S.hodges_lehmann(d, conf=conf)


# ── Per-run outcomes (§23.5.5) ────────────────────────────────────────────────

def run_outcomes(run_dir: Path, slo_ms: float, cfg: dict) -> dict:
    run_dir = Path(run_dir)
    raw = k2_raw.load(run_dir)
    out = A.run_outcomes(run_dir, slo_ms, raw=raw)
    meta = A.read_json(run_dir / "metadata.json", {})
    run = meta.get("run", {})
    config = run.get("config")
    spec = L.TOPIK_A.get(config) or {}
    sc = (cfg.get("services") or {}).get(SERVICE) or {}
    out.update(block_type=run.get("block_type"), full_number=run.get("full_number"), peak_rate=meta.get("peak_rate"),
               max_inflight=meta.get("max_inflight"), shedding=spec.get("shedding"), metrics_mode=spec.get("metrics"))
    t0 = raw["t0"]
    if t0 is None:
        return out
    onset = t0 + k2_raw.ONSET
    a, b = t0 + k2_raw.LOAD_WINDOW[0], t0 + k2_raw.LOAD_WINDOW[1]
    start, ms, st = (np.array(raw[k]) for k in ("start", "ms", "status"))
    ok = (st >= 200) & (st < 400)
    m = (start >= a) & (start < b)
    n = int(m.sum())
    span = b - a
    # Composition and the proposal outcomes (RM1 proposal: error rate, goodput, O1 is in the K2 row).
    out.update(fraction_failed_other=float(((~ok[m]) & (st[m] != 503)).mean()) if n else None,
               error_rate=float((~ok[m]).mean()) if n else None,
               goodput_rps=float(ok[m].sum()) / span, k6_rate_rps=n / span)
    # Clock covariate (Part 24 F-T1): k6 t (wall clock) at which the offered rate first passes half-way between lambda0
    # and lambda_p; nominal 125 s (onset 120 s + half of the 10 s rise). Larger on a host whose monotonic clock is slow.
    base, peak_ = meta.get("base_rate"), meta.get("peak_rate")
    if base and peak_ and len(start):
        edges = np.arange(t0, t0 + 720.0, 5.0)
        counts = np.histogram(start, bins=np.append(edges, edges[-1] + 5.0))[0] / 5.0
        above = np.nonzero(counts > (base + peak_) / 2.0)[0]
        out["k6_half_ramp_wall_s"] = float(edges[above[0]] - t0 + 2.5) if len(above) else None

    snaps = A.jsonl(run_dir / "pod-timeline.jsonl")
    hsnaps = A.jsonl(run_dir / "hpa-timeline.jsonl")

    def service_pods(snap):
        return [p for p in snap["pods"] if p.get("app") == SERVICE and not p.get("deleting")]

    def is_ready(p):
        return (p.get("conditions") or {}).get("Ready", {}).get("status") == "True"

    # Age of the first pod at the onset (R22, R43) and Ready transitions in the load window.
    initial = meta.get("pods_at_start") or []
    created = [p.get("created") for p in initial if p.get("created")]
    out["first_pod_age_at_onset_s"] = (onset - min(created)) if created else None
    transitions, last_state = [], {}
    for snap in snaps:
        for p in service_pods(snap):
            r = is_ready(p)
            if p["name"] in last_state and last_state[p["name"]] != r and a <= snap["ts"] < b:
                transitions.append({"pod": p["name"], "t_s": round(snap["ts"] - onset, 1), "ready": r})
            last_state[p["name"]] = r
    out["ready_transitions"] = len(transitions)
    out["ready_transitions_first"] = transitions[:8]

    # Component 3: pods NotReady (Running, not deleting) in the window.
    notready_s, first_nr, prev = 0.0, None, None
    for snap in snaps:
        t = snap["ts"]
        if a <= t < b:
            dt = (t - prev) if prev is not None and prev >= a else 5.0
            nr = [p for p in service_pods(snap) if p.get("phase") == "Running" and not is_ready(p)]
            notready_s += len(nr) * dt
            if nr and first_nr is None:
                first_nr = t - onset
        prev = t
    out.update(notready_pod_s=notready_s, t_first_notready_s=first_nr)

    # T_cukup (two definitions, censored at 420 s), Part 23 §23.5.5, R36.
    c_slo = sc.get("c_slo")
    peak = out["peak_rate"] or sc.get("peak_rate")
    n_need = math.ceil(peak / c_slo) if peak and c_slo else None
    out["N_perlu"] = n_need
    served, received = _per_pod(run_dir, "k2_served"), _per_pod(run_dir, "k2_received")
    t_ready = t_healthy = None
    for snap in snaps:
        t = snap["ts"]
        if t < onset or t >= onset + CENSOR_S or n_need is None:
            continue
        ready = [p for p in service_pods(snap) if is_ready(p)]
        if t_ready is None and len(ready) >= n_need:
            t_ready = t - onset
        healthy = 0
        for p in ready:
            sv = _latest(served[p["name"]], t) if p["name"] in served else None
            rc = _latest(received[p["name"]], t) if p["name"] in received else None
            # A pod counts as healthy only when both rates are known (missing series = not shown healthy).
            if sv is not None and rc is not None and sv >= 0.5 * rc:
                healthy += 1
        if t_healthy is None and healthy >= n_need:
            t_healthy = t - onset
    out.update(t_cukup_ready_s=t_ready if t_ready is not None else CENSOR_S, t_cukup_ready_censored=t_ready is None,
               t_cukup_sehat_s=t_healthy if t_healthy is not None else CENSOR_S, t_cukup_sehat_censored=t_healthy is None)

    # Component 1 (metric unavailable to the HPA) and 2 (available but short), per HPA snapshot in the window.
    template = spec.get("autoscaler")
    l_star, t_cpu = sc.get("l_star"), (sc.get("t_cpu_m") or 0) / 1000.0 or None
    target = l_star if template in RATE_TEMPLATES else t_cpu
    up = A.prom_series(run_dir, "up_services")
    up_vals = [(float(t), float(v)) for ts, vs in up.values() for t, v in zip(ts, vs) if a <= t < b]
    out["up0_fraction"] = (sum(1 for _, v in up_vals if v < 1) / len(up_vals)) if up_vals else None
    first_up0 = min((t for t, v in up_vals if v < 1), default=None)
    out["t_first_up0_s"] = (first_up0 - onset) if first_up0 is not None else None
    out["up_min_load"] = min((v for _, v in up_vals), default=None)
    k6_starts = np.sort(start)
    unavailable = short = blind = total = 0
    first_unav = first_over = first_blind = None
    ratios = []
    for snap in hsnaps:
        t = snap["ts"]
        if not (a <= t < b) or template is None:
            continue
        mine = [h for h in snap["hpas"] if h.get("target") == SERVICE]
        if not mine:
            continue
        h = mine[0]
        total += 1
        sa = (h.get("conditions") or {}).get("ScalingActive", {})
        unav = sa.get("status") == "False" and str(sa.get("reason", "")).startswith("FailedGet")
        # up = 0 of a service target also makes the metric unavailable (component 1) when the signal is read from
        # the app's /metrics (received or completed rate). CPU (Resource, or H2p from cAdvisor) does not pass through
        # that scrape, so for CPU configurations up is reported (up0_fraction) but not counted here (Part 24 I-5).
        if template in RATE_TEMPLATES:
            up_now = [v for ts, vs in up.values() for v in [_latest((ts, vs), t)] if v is not None]
            unav = unav or any(v < 1 for v in up_now)
        if unav:
            unavailable += 1
            first_unav = first_unav if first_unav is not None else t - onset
        vals = [_metric_value(e) for e in h.get("current_metrics") or []]
        value = next((v for _, _, v in vals if v is not None), None)
        pod_snap = min(snaps, key=lambda s_: abs(s_["ts"] - t)) if snaps else None
        n_ready = len([p for p in service_pods(pod_snap) if is_ready(p)]) if pod_snap else 0
        k6_rate = (np.searchsorted(k6_starts, t) - np.searchsorted(k6_starts, t - 60.0)) / 60.0
        per_pod = k6_rate / n_ready if n_ready else None
        if value is not None and target:
            if value / target > 1.1 and first_over is None:
                first_over = t - onset
            if template in RATE_TEMPLATES and per_pod:
                ratios.append(value / per_pod)
        if template in RATE_TEMPLATES and l_star:
            is_short = value is not None and per_pod is not None and per_pod > 1.1 * l_star and value < 1.1 * l_star
            short += bool(is_short)
            if unav or is_short:
                blind += 1
                first_blind = first_blind if first_blind is not None else t - onset
    out.update(hpa_snapshots_load=total,
               unavailable_fraction=(unavailable / total) if total else None, t_first_unavailable_s=first_unav,
               short_fraction=(short / total) if total and template in RATE_TEMPLATES else None,
               blind_fraction=(blind / total) if total and template in RATE_TEMPLATES else None,
               t_first_blind_s=first_blind,
               metric_to_k6_per_pod_median=float(np.median(ratios)) if ratios else None,
               t_first_ratio_over_1_1_s=first_over)

    # g(N) (R38): CPU per request and CPU per pod per number of Ready pods in the window.
    cpu = A.prom_series(run_dir, "k2_cpu_all")
    by_n = {}
    times = sorted({float(t) for ts, _ in cpu.values() for t in ts if a + A.CPU_SHIFT <= t < b + A.CPU_SHIFT})
    for t in times:
        tot = sum(v for ts, vs in cpu.values() for v in [_latest((ts, vs), t)] if v is not None)
        tc = t - A.CPU_SHIFT                       # the 1 m rate window is centred 30 s earlier
        snap = min(snaps, key=lambda s_: abs(s_["ts"] - tc)) if snaps else None
        n_r = len([p for p in service_pods(snap) if is_ready(p)]) if snap else 0
        rate = (np.searchsorted(k6_starts, t) - np.searchsorted(k6_starts, t - 60.0)) / 60.0
        if n_r and rate > 0:
            by_n.setdefault(n_r, []).append((1000.0 * tot / rate, tot / n_r))
    out["g_N"] = {str(k): {"cpu_per_request_ms": float(np.median([x for x, _ in v])),
                           "cpu_per_pod_cores": float(np.median([y for _, y in v])), "samples": len(v)}
                  for k, v in sorted(by_n.items())}
    # MF-1 / MF-3 (v0.5.5): the parameters in force for this run, and the one-pod plateau in the R59 window (read
    # from B1-hidup: completed rate per pod for the saturation ratio, H2p CPU per pod for the CPU headroom).
    psvc = (meta.get("params") or {}).get("service") or {}
    out["t_cpu_m_run"] = psvc.get("t_cpu_m", sc.get("t_cpu_m"))
    out["l_star_run"] = psvc.get("l_star", sc.get("l_star"))
    lo59, hi59 = t0 + R59_WINDOW[0], t0 + R59_WINDOW[1]
    for key, name in (("served_per_pod_r59", "k2_served"), ("cpu_ready_per_pod_r59", "k2_cpu_ready")):
        vals = [float(v) for ts, vs in A.prom_series(run_dir, name).values() for t, v in zip(ts, vs) if lo59 <= t < hi59]
        out[key] = float(np.median(vals)) if vals else None
    # SR-9 (gate 5, 2026-11-01): before the first scale-up, the times at which the received rate per pod passes
    # 1.1 x L* and the H2p CPU per pod passes 1.1 x T_CPU, and their difference in rule evaluations (15 s). Read in
    # every run; B1-hidup (no HPA) shows both signals over the whole window.
    t_up = min((s_["ts"] for s_ in snaps if s_["ts"] >= onset and len(service_pods(s_)) > 1), default=b)
    l_run = out["l_star_run"]
    t_run = (out["t_cpu_m_run"] or 0) / 1000.0 or None

    def first_cross(name, thr):
        if not thr:
            return None
        pts = sorted((float(t), float(v)) for ts, vs in A.prom_series(run_dir, name).values() for t, v in zip(ts, vs)
                     if onset <= t < t_up)
        return next((t - onset for t, v in pts if v > 1.1 * thr), None)
    t_rate, t_cpu_x = first_cross("k2_received", l_run), first_cross("k2_cpu_ready", t_run)
    out.update(t_received_over_1_1_s=t_rate, t_h2p_over_1_1_s=t_cpu_x,
               delta_eval_s=(t_cpu_x - t_rate) if t_rate is not None and t_cpu_x is not None else None)
    out["delta_eval_n"] = round(out["delta_eval_s"] / HPA_SYNC_S) if out["delta_eval_s"] is not None else None
    # SR-18: CPU per request at lambda0 (k6 t 60-120 s, after the 1 m rate window has filled), a per-run covariate of
    # the host (Part 24 §24.16.6).
    cpu_all = A.prom_series(run_dir, "k2_cpu_all")
    cpr = []
    for t in sorted({float(t) for ts, _ in cpu_all.values() for t in ts if t0 + 60.0 <= t < onset}):
        tot = sum(v for ts, vs in cpu_all.values() for v in [_latest((ts, vs), t)] if v is not None)
        rate = (np.searchsorted(k6_starts, t) - np.searchsorted(k6_starts, t - 60.0)) / 60.0
        if rate > 0:
            cpr.append(1000.0 * tot / rate)
    out["cpu_per_request_lambda0_ms"] = float(np.median(cpr)) if cpr else None
    dq = A.read_json(run_dir / "dq.json", {})
    out["dq6_shares_outcome"] = (dq.get("DQ6") or {}).get("shares_outcome")
    out["ready_pods_max"] = max((len([p for p in service_pods(s_) if is_ready(p)]) for s_ in snaps
                                 if a <= s_["ts"] < b), default=0)
    return out


def collect(results: Path, cfg: dict):
    slo = float(cfg["slo_ms"])
    return A.collect(results, slo, outcomes=lambda d, s: run_outcomes(d, s, cfg), version=CACHE_VERSION)


def blocks(rows, first_attempt=False, exclude=frozenset()):
    """{session:block: {"type", "full_number", "configs": {config: row}}} with the DQ-passing attempt of every cell."""
    cells = A.final_cells([r for r in rows if r.get("config") in L.TOPIK_A], first_attempt, exclude)
    out = {}
    for (_, _, key), confs in sorted(cells.items()):
        any_row = next(iter(confs.values()), {})
        out[key] = {"type": any_row.get("block_type"), "full_number": any_row.get("full_number"), "configs": confs}
    return out


def diffs(blks, contrast, types, key="fraction_bad"):
    a, b = CONTRASTS[contrast]
    out = []
    for name, blk in blks.items():
        c = blk["configs"]
        if blk["type"] in types and a in c and b in c and c[a].get(key) is not None and c[b].get(key) is not None:
            out.append((name, c[a][key] - c[b][key]))
    return out


# ── Inference exactly as written (§23.6) ──────────────────────────────────────

def holm(pvals: dict, alpha=ALPHA):
    """Holm step-down: the k-th smallest p is compared with alpha / (m - k + 1); after the first non-rejection no
    later hypothesis is rejected. Ties are ordered by name, so the result is deterministic."""
    order = sorted(pvals, key=lambda k: (pvals[k], k))
    m, still, out = len(order), True, {}
    for i, k in enumerate(order):
        step = alpha / (m - i)
        rejected = still and pvals[k] <= step
        still = still and rejected
        out[k] = {"p": pvals[k], "rank": i + 1, "alpha_step": step, "rejected": rejected}
    return out


def tost(d, delta):
    """Two one-sided exact signed-rank tests for |median| < delta (Schuirmann 1987): S + delta > 0 and delta - S > 0."""
    lo = S.wilcoxon_exact([x + delta for x in d])
    hi = S.wilcoxon_exact([x - delta for x in d])
    return {"p_lower": lo["p_greater"], "p_upper": hi["p_less"], "p_tost": max(lo["p_greater"], hi["p_less"]),
            "min_p_one_sided": min(lo["min_p_one_sided"], hi["min_p_one_sided"])}


def directional(d, alpha, delta, holm_rejected=None):
    """Decision level of a directional test (S > 0) read at `alpha`, with the HL interval at 1 - 2 alpha. A level
    'didukung' that the Holm step-down does not reach (an earlier hypothesis was not rejected) becomes 'tidak dapat
    disimpulkan' and is flagged."""
    test = S.wilcoxon_exact(d)
    h = hl(d, conf=1 - 2 * alpha)
    level = S.decision_level(test, h["estimate"], h["upper"], delta, alpha) if d else "tidak dapat diputuskan"
    flag = None
    if holm_rejected is False and level.startswith("didukung"):
        level, flag = "tidak dapat disimpulkan", "p <= alpha langkah, tetapi Holm berhenti lebih awal"
    return {"level": level, "test": test, "HL": h, "alpha": alpha, "holm_note": flag}


def h1b_reading(d, alpha, delta):
    h = hl(d, conf=1 - 2 * alpha)
    lo, up = h["lower"], h["upper"]
    if h["estimate"] is None or not (np.isfinite(lo) and np.isfinite(up)):
        reading = "tidak dapat disimpulkan"
    elif -delta < lo and up < delta:
        reading = "setara secara praktis"
    elif lo > delta:
        reading = "terbantah"
    elif 0 < lo <= delta:
        reading = "membantu kecil"
    else:
        reading = "tidak dapat disimpulkan"
    return {"reading": reading, "HL": h, "conf": 1 - 2 * alpha}


def h1_verdict(h1a_level, h1b, p_h1_rejected):
    if h1b == "terbantah" or h1a_level in ("tidak terbukti", "berlawanan"):
        return "tidak didukung"
    if h1a_level.startswith("didukung") and h1b == "setara secara praktis" and p_h1_rejected:
        return "didukung"
    if h1a_level.startswith("didukung") and h1b == "membantu kecil":
        return "didukung sebagian"
    return "tidak dapat disimpulkan"


SENT_RM1_H1 = {
    ("didukung", "tidak terbukti"): "Tanpa *shedding*, HPA laju yang dihitung aplikasi tidak memberi manfaat praktis "
                                    "(keduanya runtuh), juga bila metrik dilayani di *thread* terpisah. *Shedding* adalah "
                                    "prasyarat sinyal laju yang dihitung aplikasi pada layanan ini, pada ambang di atas "
                                    "laju penerimaan aplikasi saat kewalahan (S14).",
    ("didukung", "didukung"): "Tanpa *shedding*, HPA laju buta karena *endpoint* metrik berbagi jalur permintaan: dengan "
                              "*endpoint* terpisah, laju lebih baik. *Shedding* adalah prasyarat hanya untuk metrik yang "
                              "dilayani jalur permintaan.",
    # Added 2026-10-31 (owner decision, MF-2): H5 'didukung (kecil)' at the floor no longer maps to the endpoint
    # sentence above, which now needs H5 'didukung (bermakna)' (HL >= delta).
    ("didukung", "didukung (kecil)"): "Dengan *endpoint* metrik terpisah, fraksi buruk lebih rendah secara statistik, tetapi "
                                      "selisihnya < δ: letak *endpoint* tidak terbukti memulihkan penskalaan. *Shedding* tetap "
                                      "prasyarat sinyal laju yang dihitung aplikasi pada ambang ini.",
    ("didukung", "lain"): "*Shedding* tampak sebagai prasyarat, tetapi peran letak *endpoint* metrik tidak dapat "
                          "disimpulkan; klaim dibatasi pada metrik yang dilayani jalur permintaan (S1).",
    ("didukung sebagian", None): "Tanpa *shedding*, laju sedikit membantu (< δ); prasyarat tidak mutlak. H5 dibaca "
                                 "menurut tingkatnya.",
    ("tidak didukung", None): "*Shedding* bukan prasyarat sinyal laju pada rancangan ini (laju jelas membantu tanpa "
                              "*shedding*, atau tidak membantu dengan *shedding*).",
    ("tidak dapat disimpulkan", None): "Peran *shedding* sebagai prasyarat tidak dapat disimpulkan; efek terkecil yang "
                                       "terdeteksi dilaporkan.",
}
SENT_RM1_H2 = {"didukung (bermakna)": "Tanpa *shedding*, HPA CPU lebih andal daripada HPA laju, dengan selisih ≥ δ "
                                      "(±setengah siklus HPA pada sistem ini).",
               "didukung (kecil)": "Tanpa *shedding*, HPA CPU lebih baik secara statistik, tetapi selisihnya < δ.",
               "tidak terbukti": "Tanpa *shedding*, HPA CPU tidak lebih andal (keduanya gagal, atau CPU lebih buruk).",
               "berlawanan": "Tanpa *shedding*, HPA CPU tidak lebih andal (keduanya gagal, atau CPU lebih buruk).",
               "tidak dapat disimpulkan": "Tidak dapat disimpulkan; efek terkecil yang terdeteksi dilaporkan."}
# Part 23 v0.6 (owner decision 2026-10-31): RM2 = H3', equivalence of the two signals within m = one HPA cycle; the
# directional H3 of v0.5 and its sentences are history (Part 23 §23.19).
SENT_RM2 = {"setara secara praktis": "Dengan *shedding*, pada beban satu langkah penskalaan, jenis sinyal (CPU vs laju) "
                                     "tidak mengubah fraksi buruk lebih dari satu siklus HPA, pada jalur dan titik pemicu "
                                     "tunak yang sama.",
            "laju unggul secara praktis": "Dengan *shedding*, laju mengungguli CPU lebih dari satu siklus HPA pada jalur dan "
                                          "titik pemicu tunak yang sama.",
            "CPU unggul secara praktis": "Dengan *shedding*, CPU mengungguli laju lebih dari satu siklus HPA pada jalur dan "
                                         "titik pemicu tunak yang sama.",
            "tidak dapat disimpulkan": "Tidak dapat disimpulkan: interval selisih tidak seluruhnya di dalam ±m dan tidak "
                                       "seluruhnya di luar ±m; estimasi dan interval dilaporkan."}
# The combined claim of RM1 + RM2 (Part 23 v0.6): two findings side by side, not an interaction test.
SENT_COMBINED = {"penyamaan": "*Shedding* menyamakan sinyal: tanpa *shedding* CPU lebih andal daripada laju, dan dengan "
                              "*shedding* keunggulan itu hilang (kedua sinyal setara dalam satu siklus HPA).",
                 "berbalik": "Urutan sinyal berbalik: tanpa *shedding* CPU lebih andal, dengan *shedding* laju lebih andal "
                             "lebih dari satu siklus HPA.",
                 "cpu_tetap": "*Shedding* tidak menghapus keunggulan CPU: CPU lebih andal, dengan maupun tanpa *shedding*.",
                 "h3_terbuka": "Tanpa *shedding* CPU lebih andal; dengan *shedding* perbedaan laju dan CPU tidak dapat "
                               "disimpulkan atau diputuskan. Tidak ada klaim gabungan.",
                 "tanpa": "Tidak ada klaim gabungan: keunggulan CPU tanpa *shedding* tidak bermakna."}
SENT_RM4 = {"<1 bermakna": "Pada ambang laju di atas plato satu *pod* (L\\* ≥ P / 1,1), HPA laju yang dihitung sesudah "
                           "titik *shedding* tidak dapat memicu penskalaan dari satu *pod*, jadi pada ambang itu penghitung "
                           "harus berada sebelum titik *shedding*. Pada ambang lebih rendah (K1: 0,3 × C) laju selesai bekerja.",
            "<1 lain": "Prediksi aritmetika ambang tidak terlihat pada keluaran sebesar δ; dilaporkan dengan lintasan "
                       "replika dilayani-hidup.",
            ">=1": "HPA laju selesai dapat menskalakan pada ambang ini (rasio ≥ 1). Hasil H4a dilaporkan menurut tingkatnya, "
                   "dengan catatan bahwa syarat S13 tidak terpenuhi, jadi tidak ada klaim \"harus sebelum titik *shedding*\".",
            # Added 2026-10-28 (owner decision, Part 24 G-1): the ratio < 1 row for 'berlawanan'.
            "<1 berlawanan": "Dengan *shedding*, laju selesai lebih baik daripada laju diterima pada ambang ini; prediksi "
                             "aritmetika ambang tidak terlihat.",
            # Added 2026-10-31 (owner decision, MF-3): per-block ratios of the campaign on both sides of 1.
            "campuran": "Ambang berada di tepi plato satu *pod*: rasio jenuh per blok berada di kedua sisi 1, jadi laju "
                        "selesai menskalakan di sebagian *run* dan terlambat. Hasil H4a dilaporkan menurut tingkatnya "
                        "bersama lintasan replika dilayani-hidup; tidak ada klaim \"harus sebelum titik *shedding*\"."}
# Added 2026-10-28 (owner decision, Part 24 G-2): 'tidak dapat diputuskan' (pairs below the minimum n of §23.6 after DQ)
# has its own sentence in RM1, RM2 and RM4, distinct from 'tidak dapat disimpulkan' (enough pairs, inconclusive).
SENT_UNDECIDABLE = ("Tidak dapat diputuskan: jumlah pasangan di bawah n minimum setelah DQ (23.6), jadi uji ini tidak "
                    "memberi kesimpulan.")


def rm1_sentence(h1, h5_level, undecidable=False):
    """undecidable: H1a or the TOST of H1b cannot reach the alpha of the H1 Holm step with the pairs left (G-2)."""
    if undecidable and h1 == "tidak dapat disimpulkan":
        return SENT_UNDECIDABLE
    if h1 == "didukung":
        if h5_level == "tidak terbukti":
            key = ("didukung", "tidak terbukti")
        elif h5_level == "didukung (bermakna)":
            key = ("didukung", "didukung")
        elif h5_level == "didukung (kecil)":
            key = ("didukung", "didukung (kecil)")              # MF-2
        else:
            key = ("didukung", "lain")
        return SENT_RM1_H1[key]
    return SENT_RM1_H1[(h1 if h1 in ("didukung sebagian", "tidak didukung") else "tidak dapat disimpulkan", None)]


def rm4_regime(block_ratios, fallback):
    """MF-3 (v0.5.5): the RM4 row comes from the saturation ratios of the campaign's own full blocks (B1-hidup): all
    < 1, all >= 1, or both sides ('campuran'). Without them the ladder ratio is used and marked provisional.
    Returns (regime, ratio reported, source)."""
    vals = [v for v in block_ratios if v is not None]
    if vals:
        regime = "<1" if all(v < 1 for v in vals) else (">=1" if all(v >= 1 for v in vals) else "campuran")
        return regime, float(np.median(vals)), "kampanye (B1-hidup per blok penuh)"
    if fallback is None:
        return None, None, None
    return ("<1" if fallback < 1 else ">=1"), fallback, "ladder (sementara; aturan MF-3 butuh B1-hidup kampanye)"


def rm4_sentence(ratio, level, regime=None):
    if regime is None:
        if ratio is None:
            return "rasio jenuh belum diukur: kalimat RM4 belum dapat dipilih"
        regime = "<1" if ratio < 1 else ">=1"
    if regime == ">=1":
        return SENT_RM4[">=1"]
    if regime == "campuran":
        return SENT_RM4["campuran"]                              # MF-3, row "kedua sisi 1 | apa pun"
    if level == "didukung (bermakna)":
        return SENT_RM4["<1 bermakna"]
    if level in ("didukung (kecil)", "tidak terbukti", "tidak dapat disimpulkan"):
        return SENT_RM4["<1 lain"]
    if level == "berlawanan":
        return SENT_RM4["<1 berlawanan"]
    return SENT_UNDECIDABLE        # 'tidak dapat diputuskan' (G-2)


def rm1_family(blks, delta):
    """RM1 = Holm over {H1, H5, H2} at one-sided 0.025, p_H1 = max(p_H1a, p_TOST,H1b); full blocks only."""
    d1a = [x for _, x in diffs(blks, "S1a", ("full",))]
    d1b = [x for _, x in diffs(blks, "S1b", ("full",))]
    d5 = [x for _, x in diffs(blks, "S5", ("full",))]
    d2 = [x for _, x in diffs(blks, "S2", ("full",))]
    t1a = S.wilcoxon_exact(d1a)
    t1b = tost(d1b, delta)
    p = {"H1": max(t1a["p_greater"], t1b["p_tost"]), "H5": S.wilcoxon_exact(d5)["p_greater"],
         "H2": S.wilcoxon_exact(d2)["p_greater"]}
    hm = holm(p)
    a1 = hm["H1"]["alpha_step"]
    h1a = directional(d1a, a1, delta)
    h1b = h1b_reading(d1b, a1, delta)
    h5 = directional(d5, hm["H5"]["alpha_step"], delta, hm["H5"]["rejected"])
    h2 = directional(d2, hm["H2"]["alpha_step"], delta, hm["H2"]["rejected"])
    verdict = h1_verdict(h1a["level"], h1b["reading"], hm["H1"]["rejected"])
    b1m = [blk["configs"]["b1-mati"]["fraction_bad"] for blk in blks.values()
           if blk["type"] == "full" and "b1-mati" in blk["configs"]]
    lm = [blk["configs"]["laju-mati"]["fraction_bad"] for blk in blks.values()
          if blk["type"] == "full" and "laju-mati" in blk["configs"]]
    lmt = [blk["configs"]["laju-mati-t"]["fraction_bad"] for blk in blks.values()
           if blk["type"] == "full" and "laju-mati-t" in blk["configs"]]
    floor = (h1b["reading"] == "setara secara praktis" and b1m and lm
             and np.median(b1m) >= FLOOR_COLLAPSE and np.median(lm) >= FLOOR_COLLAPSE)
    # MF-2 (v0.5.5): the floor note covers laju-mati-T too.
    floor3 = floor and lmt and np.median(lmt) >= FLOOR_COLLAPSE
    return {"delta": delta, "n": {"S1a": len(d1a), "S1b": len(d1b), "S5": len(d5), "S2": len(d2)},
            "diffs": {"S1a": d1a, "S1b": d1b, "S5": d5, "S2": d2},
            "p": {"H1a": t1a["p_greater"], "H1b_tost": t1b, **p}, "holm": hm,
            "H1a": h1a, "H1b": h1b, "H5": h5, "H2": h2, "H1_verdict": verdict,
            "floor_note": ("ketiganya runtuh (B1-mati, laju-mati, laju-mati-T)" if floor3
                           else "keduanya runtuh" if floor else None),
            "sentence_H1_H5": rm1_sentence(verdict, h5["level"], h1a["level"] == "tidak dapat diputuskan"
                                            or t1b["min_p_one_sided"] > a1),
            "sentence_H2": (SENT_UNDECIDABLE if h2["level"] == "tidak dapat diputuskan"
                            else SENT_RM1_H2.get(h2["level"], SENT_RM1_H2["tidak dapat disimpulkan"]))}


def b1_hidup_plateaus(blks):
    """MF-1 / MF-3 (v0.5.5). Per full block, from B1-hidup in the R59 window: the saturation ratio P / (1.1 x L*) with
    P = completed rate per pod, and the CPU headroom = H2p CPU per pod / T_CPU. Per session (block key 'session:n'):
    the T_CPU values in force (one per session is the rule), the median CPU headroom and the rate headroom
    lambda_p / L*."""
    per_block, acc = {}, {}
    for name, blk in blks.items():
        ses = acc.setdefault(name.split(":")[0], {"t_cpu_m": set(), "rate_headroom": set(), "cpu_headroom": []})
        for row in blk["configs"].values():
            if row.get("t_cpu_m_run") is not None:
                ses["t_cpu_m"].add(row["t_cpu_m_run"])
            if row.get("peak_rate") and row.get("l_star_run"):
                ses["rate_headroom"].add(round(row["peak_rate"] / row["l_star_run"], 3))
        b1 = blk["configs"].get("b1-hidup")
        if blk["type"] != "full" or not b1:
            continue
        l_star, t_cpu = b1.get("l_star_run"), b1.get("t_cpu_m_run")
        served, cpu = b1.get("served_per_pod_r59"), b1.get("cpu_ready_per_pod_r59")
        per_block[name] = {"saturation_ratio": served / (1.1 * l_star) if served is not None and l_star else None,
                           "cpu_headroom": cpu / (t_cpu / 1000.0) if cpu is not None and t_cpu else None}
        if per_block[name]["cpu_headroom"] is not None:
            ses["cpu_headroom"].append(per_block[name]["cpu_headroom"])
    sessions = {k: {"t_cpu_m": sorted(v["t_cpu_m"]), "rate_headroom": sorted(v["rate_headroom"]),
                    "cpu_headroom_median": float(np.median(v["cpu_headroom"])) if v["cpu_headroom"] else None,
                    "one_t_cpu": len(v["t_cpu_m"]) <= 1}
                for k, v in sorted(acc.items())}
    return per_block, sessions


def calibration_note(sessions):
    """MF-1: the conditions the RM2 sentence is read under (T_CPU per session, CPU and rate headroom)."""
    parts = []
    for ses, v in sessions.items():
        t = "/".join(f"{x}m" for x in v["t_cpu_m"]) or "—"
        rate = "/".join(fmt(x, 3) for x in v["rate_headroom"]) or "—"
        parts.append(f"sesi {ses}: T_CPU {t}, batas rasio CPU {fmt(v['cpu_headroom_median'], 2)}, batas rasio laju {rate}"
                     + ("" if v["one_t_cpu"] else " (PERINGATAN: lebih dari satu T_CPU dalam sesi ini)"))
    return "; ".join(parts) or "kalibrasi per sesi belum tercatat"


def h3_margin_value(blks, frozen=None):
    """Part 23 v0.6 (R61): m = one HPA cycle in the primary outcome = bad fraction of B1-hidup x 15 s / 420 s, frozen
    from the pilot before gate 5 (k2-config "h3_margin"). Without the frozen value the median B1-hidup of these data
    gives a provisional m, labelled as such. Returns (m, source)."""
    if frozen is not None:
        return float(frozen), "dibekukan (k2-config h3_margin)"
    fb = [blk["configs"]["b1-hidup"]["fraction_bad"] for blk in blks.values()
          if blk["type"] == "full" and "b1-hidup" in blk["configs"]
          and blk["configs"]["b1-hidup"].get("fraction_bad") is not None]
    if not fb:
        return None, None
    return float(np.median(fb)) * HPA_SYNC_S / WINDOW_S, "sementara (median B1-hidup data ini; aturan: dibekukan dari pilot)"


def h3_equivalence(d, margin, alpha=ALPHA):
    """H3' (Part 23 v0.6): equivalence of CPU and rate within +-m, read on the exact HL interval at 1 - 2 alpha (TOST,
    Schuirmann 1987): 'setara secara praktis' inside (-m, m); 'laju / CPU unggul secara praktis' entirely beyond +m /
    -m; otherwise 'tidak dapat disimpulkan'; fewer than 6 pairs: 'tidak dapat diputuskan'."""
    h = hl(d, conf=1 - 2 * alpha)
    lo, up = h.get("lower"), h.get("upper")
    if len(d) < MIN_PAIRS["other"]:
        level = "tidak dapat diputuskan"
    elif margin is None or h.get("estimate") is None or not (np.isfinite(lo) and np.isfinite(up)):
        level = "tidak dapat disimpulkan"
    elif -margin < lo and up < margin:
        level = "setara secara praktis"
    elif lo > margin:
        level = "laju unggul secara praktis"
    elif up < -margin:
        level = "CPU unggul secara praktis"
    else:
        level = "tidak dapat disimpulkan"
    return {"level": level, "label": level, "HL": h, "alpha": alpha, "margin": margin,
            "tost": tost(d, margin) if margin is not None and d else None, "test": S.wilcoxon_exact(d)}


def combined_claim(h2_level, h3_level):
    """Part 23 v0.6: the claim of RM1 + RM2 read together, with every branch written in advance."""
    if h2_level != "didukung (bermakna)":
        branch = "tanpa"
    else:
        branch = {"setara secara praktis": "penyamaan", "laju unggul secara praktis": "berbalik",
                  "CPU unggul secara praktis": "cpu_tetap"}.get(h3_level, "h3_terbuka")
    return {"branch": branch, "sentence": SENT_COMBINED[branch]}


def rm2(blks, margin, sessions=None, margin_source=None):
    d = diffs(blks, "S3", ("full", "h3"))
    r = h3_equivalence([x for _, x in d], margin)
    r["margin_source"] = margin_source
    r["sentence"] = SENT_UNDECIDABLE if r["level"] == "tidak dapat diputuskan" else SENT_RM2[r["level"]]
    r["n"] = len(d)
    # Pre-registered sensitivity (§23.5.3): HL of H3 per block type; the verdict uses all blocks.
    r["HL_per_block_type"] = {t: {"n": len(x), **hl([v for _, v in x])}
                              for t in ("full", "h3") for x in [diffs(blks, "S3", (t,))]}
    # MF-1 (v0.5.5): HL of H3 per session (T_CPU is calibrated per sut node) and the conditions of the sentence.
    r["HL_per_session"] = {ses: {"n": len(x), **hl(x)} for ses in sorted({k.split(":")[0] for k, _ in d})
                           for x in [[v for k, v in d if k.split(":")[0] == ses]]}
    r["calibration_note"] = calibration_note(sessions or {})
    return r


def rm4(blks, delta, ratio, per_block=None):
    d = diffs(blks, "S4a", ("full",))
    r = directional([x for _, x in d], ALPHA, delta)
    r["n"] = len(d)
    regime, value, source = rm4_regime([v["saturation_ratio"] for v in (per_block or {}).values()], ratio)
    r["saturation_ratio"] = value
    r["saturation_ratio_source"] = source
    r["saturation_ratio_per_block"] = {k: v["saturation_ratio"] for k, v in (per_block or {}).items()}
    r["regime"] = regime
    r["condition_S13"] = None if regime is None else regime == "<1"
    r["sentence"] = rm4_sentence(value, r["level"], regime)
    return r


def inference(blks, r, ratio, margin=None):
    """margin: the frozen H3' margin m (k2-config "h3_margin"); None = provisional from B1-hidup (labelled)."""
    delta0 = S.delta_min(r)
    m0, m_source = h3_margin_value(blks, margin)
    per_block, sessions = b1_hidup_plateaus(blks)
    res = {"r": r, "delta": delta0, "h3_margin": m0, "h3_margin_source": m_source, "levels": {},
           "b1_hidup_per_blok": per_block, "kalibrasi_cpu_per_sesi": sessions}
    for name, k in LEVEL_MULTIPLIERS:
        d = delta0 * k
        mk = m0 * k if m0 is not None else None
        f1, f2, f4 = rm1_family(blks, d), rm2(blks, mk, sessions, m_source), rm4(blks, d, ratio, per_block)
        claim = combined_claim(f1["H2"]["level"], f2["level"])
        res["levels"][name] = {"delta": d, "margin": mk, "RM1": f1, "RM2": f2, "RM4": f4, "klaim_gabungan": claim,
                               "urutan_sinyal_berbalik": claim["branch"] == "berbalik"}
    prot = diffs(blks, "proteksi", ("full",))
    res["proteksi_langsung"] = {"n": len(prot), "diffs": prot, **hl([x for _, x in prot])}
    return res


# ── Descriptive extensions (§23.5.6, R51) ─────────────────────────────────────

def r51(values, ref_sign):
    """R51: 'searah' only when every block difference has the reference sign; chance under no effect (1/2)^n."""
    if not values or ref_sign == 0 or ref_sign is None:
        return {"reading": "tidak dapat dibaca", "n": len(values), "chance": None}
    same = all(np.sign(v) == ref_sign for v in values)
    return {"reading": "searah" if same else "campuran", "n": len(values), "chance": 0.5 ** len(values),
            "note": "aturan R51 ditulis untuk 3 blok" if len(values) != 3 else None}


def descriptive(blks, inf):
    main = inf["levels"]["delta"]
    ref = {"S1a": main["RM1"]["H1a"]["HL"]["estimate"], "S1b": main["RM1"]["H1b"]["HL"]["estimate"],
           "S2": main["RM1"]["H2"]["HL"]["estimate"], "S3": main["RM2"]["HL"]["estimate"]}
    a_part = {"delta_r2": S.delta_min(1.5), "configs": {}, "contrasts": {}}
    lp2 = {k: v for k, v in blks.items() if v["type"] == "lp2"}
    for c in L.TOPIK_A_BLOCKS["lp2"]:
        x = [blk["configs"][c]["fraction_bad"] for blk in lp2.values() if c in blk["configs"]]
        a_part["configs"][c] = {"n": len(x), "values": x, "median": float(np.median(x)) if x else None,
                                "status": status_summary([blk["configs"][c] for blk in lp2.values() if c in blk["configs"]])}
    for name in ("S1a", "S1b", "S2", "S3"):
        d = diffs(blks, name, ("lp2",))
        vals = [v for _, v in d]
        sign = None if ref[name] is None else float(np.sign(ref[name]))
        a_part["contrasts"][name] = {"per_block": d, "median": float(np.median(vals)) if vals else None,
                                     "reference_sign": sign, **r51(vals, sign)}
    b_part = {}
    for name in ("S4b", "S4b_B1"):
        d = diffs(blks, name, ("full",))
        vals = [v for _, v in d]
        b_part[name] = {"per_block": d, "median": float(np.median(vals)) if vals else None,
                        "reference_sign": 1.0 if name == "S4b" else None,
                        **(r51(vals, 1.0) if name == "S4b" else {"reading": "dilaporkan", "n": len(vals)})}
    runs = [blk["configs"][L.TOPIK_A_SERVED_OFF] for blk in blks.values() if L.TOPIK_A_SERVED_OFF in blk["configs"]]
    b_part["runs"] = [{"run_id": r_["run_id"], "fraction_bad": r_["fraction_bad"]} for r_ in runs]
    b_part["status"] = status_summary(runs)
    return {"A_lambda_p2": a_part, "B_dilayani_mati": b_part}


def status_summary(rows):
    keys = ("unavailable_fraction", "blind_fraction", "short_fraction", "up0_fraction", "notready_pod_s",
            "t_first_unavailable_s", "t_first_blind_s", "t_first_notready_s", "t_first_ratio_over_1_1_s")
    out = {}
    for k in keys:
        v = [r_.get(k) for r_ in rows if r_.get(k) is not None]
        out[k] = float(np.median(v)) if v else None
    return out


# ── Report ────────────────────────────────────────────────────────────────────

def fmt(x, nd=4):
    return A.fmt(x, nd)


def _interval(h):
    return f"[{fmt(h.get('lower'))}, {fmt(h.get('upper'))}]"


def h3_mechanism(blks):
    """SR-9 (gate 5, 2026-11-01): descriptive H3' mechanism per block. Delta_trigger = first time over 1.1 x target of
    CPU-hidup minus laju-hidup (HPA reading); Delta_eval = rule evaluations between the received rate and H2p passing
    1.1 x their targets in B1-hidup, where no HPA changes the pod count."""
    d_trig, d_eval = [], []
    for blk in blks.values():
        c = blk["configs"]
        cpu, rate, b1 = c.get("cpu-hidup"), c.get("laju-hidup"), c.get("b1-hidup")
        if cpu and rate and cpu.get("t_first_ratio_over_1_1_s") is not None and rate.get("t_first_ratio_over_1_1_s") is not None:
            d_trig.append(cpu["t_first_ratio_over_1_1_s"] - rate["t_first_ratio_over_1_1_s"])
        if b1 and b1.get("delta_eval_n") is not None:
            d_eval.append(b1["delta_eval_n"])
    return {"delta_trigger_s": d_trig, "delta_trigger_median_s": float(np.median(d_trig)) if d_trig else None,
            "delta_eval_n": d_eval, "delta_eval_median": float(np.median(d_eval)) if d_eval else None,
            "share_delta_eval_ge_1": (sum(1 for x in d_eval if x >= 1) / len(d_eval)) if d_eval else None}


def h3_mechanism_line(blks):
    m = h3_mechanism(blks)
    return (f"- Mekanisme H3′ (SR-9, deskriptif): Δ_pemicu CPU-hidup − laju-hidup median {fmt(m['delta_trigger_median_s'], 1)} s "
            f"(n = {len(m['delta_trigger_s'])}); Δ_eval B1-hidup median {fmt(m['delta_eval_median'], 1)} evaluasi, "
            f"porsi ≥ 1 = {fmt(m['share_delta_eval_ge_1'], 2)} (n = {len(m['delta_eval_n'])}).")


def block_rule_lines(calib):
    """Block-rule line of Table 23.7. A calibration.json written before v0.6 has no `b_perlu_H3_berarah`: its b_perlu is
    the directional H3 number, so the report warns instead of printing it as b′_perlu (gate 3 offline check 2026-11-01)."""
    b = (calib or {}).get("blocks") or {}
    lines = [f"- Aturan blok (R31, R47 v0.6): blok penuh = 10; b_H3′ = min(maks(10, b′_perlu), b_max), b′_perlu = b "
             f"terkecil dengan P(setara) ≥ 0,8 bila S3 = δ; dari *ladder*: r = {fmt(b.get('r'), 3)}, "
             f"δ = {fmt(b.get('delta'))}, m sementara = {fmt(b.get('h3_margin_provisional'))}, "
             f"b′_perlu = {b.get('b_perlu', '—')}, b_H3′ (tanpa b_max) = {b.get('b_H3_without_b_max', '—')} "
             f"(riwayat H3 berarah: b_perlu = {b.get('b_perlu_H3_berarah', '—')})."]
    if b and "b_perlu_H3_berarah" not in b:
        lines.append("- PERINGATAN: `calibration.json` dibuat kode sebelum v0.6, jadi b_perlu di atas adalah b H3 berarah, "
                     "bukan b′_perlu. Jalankan `k2_analysis.py calibrate` ulang.")
    return lines


def tables_md(cfg, rows, blks, inf, desc, calib):
    label = cfg.get("data_label", "")
    d0 = inf["delta"]
    lines = [f"# Draf tabel BAB 4 topik A — {label}", "",
             f"> {label}. Dibuat oleh `scripts/k2/k2_topik_a.py` (Part 23 v0.5.1); angka hanya menguji bahwa *pipeline* benar.",
             f"> r = {inf['r']}; δ = δ_min(r) = {fmt(d0)}; SLO {cfg['slo_ms']} ms; jendela beban k6 t [120, 540) s; "
             f"uji Wilcoxon *signed-rank* eksak satu sisi, α = 0,025.", ""]
    # Inventory.
    lines += ["## Tabel A.1 Inventaris *run* dan mutu data", "",
              "| Jenis blok | Konfigurasi | *Run* | Lolos DQ | Ulang | DQ gagal |", "|---|---|---|---|---|---|"]
    for btype in ("full", "h3", "lp2"):
        for c in CONFIGS:
            rs = [r for r in rows if r.get("config") == c and r.get("block_type") == btype]
            if not rs:
                continue
            failed = {}
            for r in rs:
                for q in r.get("dq_failed") or []:
                    failed[q] = failed.get(q, 0) + 1
            lines.append(f"| {btype} | {LABEL[c]} | {len(rs)} | {sum(1 for r in rs if r.get('dq_pass'))} | "
                         f"{sum(1 for r in rs if r.get('attempt', 1) > 1)} | "
                         f"{', '.join(f'{k}×{v}' for k, v in sorted(failed.items())) or '—'} |")
    # Primary outcome.
    lines += ["", "## Tabel A.2 Fraksi permintaan buruk per konfigurasi (median [min, maks] atas blok)", "",
              "| Jenis blok | " + " | ".join(LABEL[c] for c in CONFIGS) + " |", "|---|" + "---|" * len(CONFIGS)]
    for btype in ("full", "h3", "lp2"):
        vals = []
        for c in CONFIGS:
            x = [blk["configs"][c]["fraction_bad"] for blk in blks.values() if blk["type"] == btype and c in blk["configs"]]
            vals.append(f"{np.median(x):.4f} [{min(x):.4f}, {max(x):.4f}] (n={len(x)})" if x else "—")
        lines.append(f"| {btype} | " + " | ".join(vals) + " |")
    # Table 23.6: decisions.
    lines += ["", "## Tabel 23.6 Putusan uji konfirmatori (aturan 23.6)", "",
              "| Keluarga | Hipotesis | Kontras | n | p satu sisi | α langkah Holm | Holm menolak | Estimasi HL | Interval (1 − 2α) | "
              "Tingkat pada δ | ½ × δ | 2 × δ |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    lv = inf["levels"]
    f = lv["delta"]["RM1"]
    for hyp, key, contrast in (("H1a", "H1a", "S1a = B1-hidup − laju-hidup"), ("H5", "H5", "S5 = laju-mati − laju-mati-T"),
                               ("H2", "H2", "S2 = laju-mati − CPU-mati")):
        e = f[key]
        hname = "H1" if hyp == "H1a" else hyp
        lines.append(f"| RM1 | {hyp} | {contrast} | {e['test'].get('n', 0)} | {fmt(e['test']['p_greater'])} | "
                     f"{fmt(f['holm'][hname]['alpha_step'])} | {f['holm'][hname]['rejected']} | {fmt(e['HL']['estimate'])} | "
                     f"{_interval(e['HL'])} | {e['level']} | {lv['half']['RM1'][key]['level']} | {lv['double']['RM1'][key]['level']} |")
    e = f["H1b"]
    lines.append(f"| RM1 | H1b (TOST) | S1b = B1-mati − laju-mati | {f['n']['S1b']} | {fmt(f['p']['H1b_tost']['p_tost'])} | "
                 f"{fmt(f['holm']['H1']['alpha_step'])} | — | {fmt(e['HL']['estimate'])} | {_interval(e['HL'])} | {e['reading']} | "
                 f"{lv['half']['RM1']['H1b']['reading']} | {lv['double']['RM1']['H1b']['reading']} |")
    lines.append(f"| RM1 | H1 (p_H1 = maks) | H1a ∧ H1b | — | {fmt(f['p']['H1'])} | {fmt(f['holm']['H1']['alpha_step'])} | "
                 f"{f['holm']['H1']['rejected']} | — | — | {f['H1_verdict']} | {lv['half']['RM1']['H1_verdict']} | "
                 f"{lv['double']['RM1']['H1_verdict']} |")
    e = lv["delta"]["RM2"]
    lines.append(f"| RM2 | H3′ (TOST, ±m) | S3 = CPU-hidup − laju-hidup | {e['n']} | "
                 f"{fmt((e['tost'] or {}).get('p_tost'))} | {fmt(ALPHA)} | — | {fmt(e['HL']['estimate'])} | "
                 f"{_interval(e['HL'])} | {e['level']} (m) | {lv['half']['RM2']['level']} (½ m) | {lv['double']['RM2']['level']} (2 m) |")
    e = lv["delta"]["RM4"]
    lines.append(f"| RM4 | H4a | S4a = dilayani-hidup − laju-hidup | {e['n']} | {fmt(e['test']['p_greater'])} | "
                 f"{fmt(ALPHA)} | — | {fmt(e['HL']['estimate'])} | {_interval(e['HL'])} | {e['level']} | "
                 f"{lv['half']['RM4']['level']} | {lv['double']['RM4']['level']} |")
    lines += ["", f"- Margin kesetaraan H3′ m = {fmt(inf['h3_margin'])} (satu siklus HPA = fraksi buruk B1-hidup × 15 / 420; "
                  f"sumber: {inf['h3_margin_source'] or '—'}). Kolom RM2 dibaca pada m, ½ m, dan 2 m; uji berarah Wilcoxon "
                  f"S3 > 0 (deskriptif): p = {fmt(lv['delta']['RM2']['test']['p_greater'])}.",
              f"- Catatan lantai H1b: {f['floor_note'] or 'tidak berlaku'}.",
              f"- Catatan Holm: H5 {f['H5']['holm_note'] or '—'}; H2 {f['H2']['holm_note'] or '—'}.",
              f"- RM4 bersyarat rasio jenuh P / (1,1 × L\\*) = {fmt(lv['delta']['RM4']['saturation_ratio'], 3)} "
              f"(sumber: {lv['delta']['RM4']['saturation_ratio_source'] or '—'}; baris tabel: {lv['delta']['RM4']['regime'] or '—'}; "
              f"S13 terpenuhi: {lv['delta']['RM4']['condition_S13']}). Rasio per blok penuh (MF-3): "
              + (", ".join(f"{k} {fmt(v, 3)}" for k, v in lv["delta"]["RM4"]["saturation_ratio_per_block"].items()) or "—") + ".",
              f"- Kalibrasi CPU per sesi (MF-1): {lv['delta']['RM2']['calibration_note']}.",
              h3_mechanism_line(blks),
              f"- HL H3 per sesi (kepekaan pra-registrasi, MF-1): "
              + ("; ".join(f"{s_}: n = {v['n']}, HL = {fmt(v.get('estimate'))} {_interval(v)}"
                           for s_, v in lv["delta"]["RM2"]["HL_per_session"].items()) or "—") + ".",
              f"- Klaim gabungan (H2 dan H3′, dua temuan berdampingan; galat gabungan ≤ 0,05): cabang "
              f"\"{lv['delta']['klaim_gabungan']['branch']}\".",
              f"- HL H3 per jenis blok (kepekaan pra-registrasi): "
              + "; ".join(f"{t}: n = {v['n']}, HL = {fmt(v.get('estimate'))} {_interval(v)}"
                          for t, v in lv["delta"]["RM2"]["HL_per_block_type"].items()) + ".",
              f"- Efek perlindungan langsung *shedding* B1-mati − B1-hidup (deskriptif, HL 95%): n = {inf['proteksi_langsung']['n']}, "
              f"{fmt(inf['proteksi_langsung'].get('estimate'))} {_interval(inf['proteksi_langsung'])}.", "",
              "### Kalimat simpulan (ditetapkan di muka, 23.6; tingkat pada δ)", "",
              f"- **RM1, H1 dan H5** (H1 = {f['H1_verdict']}, H5 = {f['H5']['level']}): {f['sentence_H1_H5']}",
              f"- **RM1, H2** ({f['H2']['level']}): {f['sentence_H2']}",
              f"- **RM2** ({lv['delta']['RM2']['label']}): {lv['delta']['RM2']['sentence']} "
              f"Syarat tafsir (MF-1): {lv['delta']['RM2']['calibration_note']}.",
              f"- **RM4** ({lv['delta']['RM4']['level']}): {lv['delta']['RM4']['sentence']}",
              f"- **Klaim gabungan** ({lv['delta']['klaim_gabungan']['branch']}): {lv['delta']['klaim_gabungan']['sentence']}"]
    # Table 23.7: blocks and pairs.
    lines += ["", "## Tabel 23.7 Jumlah blok, pasangan, dan p minimum per uji", "",
              "| Uji | Jenis blok | n pasangan | α langkah | p minimum 1/2ⁿ | Dapat diputuskan | n minimum (23.6) |",
              "|---|---|---|---|---|---|---|"]
    for name, n, alpha, types in (("H1a (RM1)", f["n"]["S1a"], f["holm"]["H1"]["alpha_step"], "penuh"),
                                  ("H1b TOST (RM1)", f["n"]["S1b"], f["holm"]["H1"]["alpha_step"], "penuh"),
                                  ("H5 (RM1)", f["n"]["S5"], f["holm"]["H5"]["alpha_step"], "penuh"),
                                  ("H2 (RM1)", f["n"]["S2"], f["holm"]["H2"]["alpha_step"], "penuh"),
                                  ("H3′ (RM2)", lv["delta"]["RM2"]["n"], ALPHA, "penuh + H3"),
                                  ("H4a (RM4)", lv["delta"]["RM4"]["n"], ALPHA, "penuh")):
        lines.append(f"| {name} | {types} | {n} | {fmt(alpha)} | {fmt(0.5 ** n if n else 1.0, 5)} | "
                     f"{(0.5 ** n if n else 1.0) <= alpha} | {MIN_PAIRS['RM1_first_step'] if 'RM1' in name else MIN_PAIRS['other']} |")
    lines += [""] + block_rule_lines(calib)
    # Table 23.5.5: secondary and mechanism outputs.
    lines += ["", "## Tabel 23.5.5 Keluaran sekunder dan mekanisme (median atas blok penuh dan H3)", "",
              "| Konfigurasi | n | T_cukup-Ready (s) [disensor] | T_cukup-sehat (s) [disensor] | tak tersedia (fraksi) | "
              "buta (fraksi) | `up` = 0 (fraksi) | NotReady (pod-s) | rasio metrik/k6 per pod | pertama > 1,1 × target (s) | "
              "ditolak | gagal lain | lambat | O1 (s) | *error rate* | *goodput* (req/s) | replika-detik | CPU-detik | "
              "Ready maks | umur *pod* pertama (s) | transisi Ready |",
              "|---|" + "---|" * 20]
    for c in CONFIGS:
        rs = [blk["configs"][c] for blk in blks.values() if blk["type"] in ("full", "h3") and c in blk["configs"]]
        if not rs:
            continue

        def med(k):
            v = [r_.get(k) for r_ in rs if r_.get(k) is not None]
            return float(np.median(v)) if v else None

        cens = lambda k: sum(1 for r_ in rs if r_.get(k))  # noqa: E731
        lines.append(f"| {LABEL[c]} | {len(rs)} | {fmt(med('t_cukup_ready_s'), 0)} [{cens('t_cukup_ready_censored')}] | "
                     f"{fmt(med('t_cukup_sehat_s'), 0)} [{cens('t_cukup_sehat_censored')}] | {fmt(med('unavailable_fraction'), 3)} | "
                     f"{fmt(med('blind_fraction'), 3)} | {fmt(med('up0_fraction'), 3)} | {fmt(med('notready_pod_s'), 0)} | "
                     f"{fmt(med('metric_to_k6_per_pod_median'), 3)} | {fmt(med('t_first_ratio_over_1_1_s'), 0)} | "
                     f"{fmt(med('fraction_shed'), 3)} | {fmt(med('fraction_failed_other'), 3)} | {fmt(med('fraction_slow'), 3)} | "
                     f"{fmt(med('o1_s'), 0)} | {fmt(med('error_rate'), 3)} | {fmt(med('goodput_rps'), 1)} | "
                     f"{fmt(med('replica_s'), 0)} | {fmt(med('cpu_s'), 1)} | {fmt(med('ready_pods_max'), 0)} | "
                     f"{fmt(med('first_pod_age_at_onset_s'), 0)} | {fmt(med('ready_transitions'), 0)} |")
    lines += ["", "g(N) per *run* (CPU per permintaan, ms, per jumlah *pod* Ready; kovariat R38):", ""]
    for r_ in sorted(rows, key=lambda x: x.get("run_id") or ""):
        if r_.get("g_N"):
            lines.append(f"- {r_['run_id']}: " + ", ".join(f"N={k}: {v['cpu_per_request_ms']:.2f} ms ({v['cpu_per_pod_cores'] * 1000:.0f}m/pod)"
                                                          for k, v in r_["g_N"].items()))
    # Table 23.5.6: descriptive.
    a_part, b_part = desc["A_lambda_p2"], desc["B_dilayani_mati"]
    lines += ["", "## Tabel 23.5.6 A Tingkat beban kedua λp2 (DESKRIPTIF, tanpa uji; aturan bacaan R51)", "",
              f"Garis acuan δ(r2) = δ_min(1,5) = {fmt(a_part['delta_r2'])}.", "",
              "| Konfigurasi | n | fraksi buruk per blok | median | tak tersedia | buta | NotReady (pod-s) |", "|---|---|---|---|---|---|---|"]
    for c, v in a_part["configs"].items():
        st_ = v["status"]
        lines.append(f"| {LABEL[c]} | {v['n']} | {', '.join(f'{x:.4f}' for x in v['values']) or '—'} | {fmt(v['median'])} | "
                     f"{fmt(st_['unavailable_fraction'], 3)} | {fmt(st_['blind_fraction'], 3)} | {fmt(st_['notready_pod_s'], 0)} |")
    lines += ["", "| Kontras | selisih per blok | median | tanda acuan (HL tingkat utama) | bacaan R51 | peluang kebetulan |",
              "|---|---|---|---|---|---|"]
    for name, v in a_part["contrasts"].items():
        lines.append(f"| {name} | {', '.join(f'{x:.4f}' for _, x in v['per_block']) or '—'} | {fmt(v['median'])} | "
                     f"{fmt(v['reference_sign'], 0)} | {v['reading']} | {fmt(v.get('chance'), 3)} |")
    lines += ["", "## Tabel 23.5.6 B Laju selesai tanpa *shedding* (dilayani-mati; DESKRIPTIF, bacaan H4b)", "",
              "| Kontras | selisih per blok | median | tanda acuan | bacaan R51 | peluang kebetulan |", "|---|---|---|---|---|---|"]
    for name in ("S4b", "S4b_B1"):
        v = b_part[name]
        lines.append(f"| {name} = {' − '.join(LABEL[c] for c in CONTRASTS[name])} | "
                     f"{', '.join(f'{x:.4f}' for _, x in v['per_block']) or '—'} | {fmt(v['median'])} | "
                     f"{fmt(v.get('reference_sign'), 0)} | {v['reading']} | {fmt(v.get('chance'), 3)} |")
    st_ = b_part["status"]
    lines += ["", f"*Run* dilayani-mati: {', '.join(f'{x['run_id']} ({x['fraction_bad']:.4f})' for x in b_part['runs']) or '—'}; "
                  f"status sinyal (median): tak tersedia {fmt(st_['unavailable_fraction'], 3)}, buta {fmt(st_['blind_fraction'], 3)}, "
                  f"NotReady {fmt(st_['notready_pod_s'], 0)} pod-s."]
    return "\n".join(lines) + "\n"


def report(results: Path, cfg: dict):
    results = Path(results)
    rows = collect(results, cfg)
    blks = blocks(rows, exclude=A.interrupted_blocks(results))
    if cfg.get("r") is None:
        raise SystemExit("k2-config.json has no r: delta = delta_min(r) depends on it (Part 23 §23.6)")
    calib = A.read_json(results / "analysis" / "calibration.json", {})
    ratio = cfg.get("saturation_ratio")
    if ratio is None:
        ratio = ((calib.get("saturation_ratio") or {}).get("0.8") or {}).get("ratio")
    inf = inference(blks, float(cfg["r"]), ratio, cfg.get("h3_margin"))
    desc = descriptive(blks, inf)
    md = tables_md(cfg, rows, blks, inf, desc, calib)
    (results / "analysis").mkdir(parents=True, exist_ok=True)
    (results / "analysis" / "tables.md").write_text(md, encoding="utf-8")
    res = {"label": cfg.get("data_label"), "design": "topik-a", "runs": rows, "blocks": {k: {"type": v["type"],
           "full_number": v["full_number"], "configs": sorted(v["configs"])} for k, v in blks.items()},
           "inference": inf, "descriptive": desc}
    (results / "analysis" / "results.json").write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    print(md)
    return res


# ── Ladders and calibration (§23.8) ───────────────────────────────────────────

def ladder_cmd(results: Path, cfg: dict):
    slo = float(cfg.get("slo_ms", 1000))
    out, md = {}, []
    for d in sorted((Path(results) / "ladders").glob("*")):
        if not (d / "k6-results.json.gz").exists():
            continue
        meta, steps = A.ladder_steps(d, slo, counter="received")
        aq = A.jsonl(d / "accept-queue.jsonl")
        for st_ in steps:
            # Accept queue of the pod during the step (laju-mati-T steps of round 1b sample it).
            t_lo = meta.get("start", 0)
            st_["accept_queue_max"] = None
        if aq:
            raw_starts = k2_raw.scenario_starts(d)
            step_s = A.k2_raw_duration(meta.get("step", "2m"))
            for st_, (name, ts) in zip(steps, sorted(raw_starts.items(), key=lambda kv: kv[1])):
                vals = [q.get("max_recv_q", 0) for q in aq if ts <= q["ts"] < ts + step_s]
                st_["accept_queue_max"] = max(vals) if vals else None
        # Wall-clock spacing of the k6 steps vs the nominal step + gap: 1.0 on a sound clock; on kind 2026-10-27/28 the
        # WSL monotonic clock ran ~8 % slow, so k6 stretched every step (Part 24 F-T1). Reported, never corrected.
        starts = sorted(k2_raw.scenario_starts(d).values())
        nominal = A.k2_raw_duration(meta.get("step", "2m")) + A.k2_raw_duration(meta.get("gap", "30s"))
        spacing = float(np.median(np.diff(starts))) if len(starts) >= 2 else None
        out[d.name] = {"meta": {k: meta.get(k) for k in ("service", "replicas", "rates", "cpu_limit", "max_inflight", "slots",
                                                          "start", "session", "metrics_mode", "metrics_port")},
                       "steps": steps, "k6_step_spacing_s": spacing,
                       "k6_clock_stretch": (spacing / nominal) if spacing else None}
        md += [f"### {d.name} — K={meta.get('max_inflight')} metrik={meta.get('metrics_mode')} limit {meta.get('cpu_limit')}; "
               f"jarak langkah k6 {fmt(spacing, 1)} s (nominal {nominal:.0f} s)", "",
               "| req/s | goodput | error % | shed % | p95 | p95 ok | CPU (core) | diterima rec. | k6 | up min | ready min | antrean accept | buta |",
               "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for s_ in steps:
            md.append("| " + " | ".join(fmt(s_.get(k), 2) if isinstance(s_.get(k), float) else fmt(s_.get(k)) for k in (
                "rate", "goodput_rps", "error_pct", "shed_pct", "p95_ms", "p95_ok_ms", "cpu_cores_total",
                "received_recorded_rps", "k6_rps_same_window", "up_min", "ready_min", "accept_queue_max", "blind")) + " |")
        md.append("")
    (Path(results) / "analysis").mkdir(parents=True, exist_ok=True)
    (Path(results) / "analysis" / "ladders.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    (Path(results) / "analysis" / "ladders.md").write_text(f"# Ladder topik A — {cfg.get('data_label', '')}\n\n" + "\n".join(md),
                                                            encoding="utf-8")
    print("\n".join(md))
    return md


def pooled_rates(results: Path, ladder_names, slo_ms):
    """R08: per rate, p95 and error over the POOLED requests of all replicates (steady part: 30 s skipped)."""
    pool = {}
    for name in ladder_names:
        d = Path(results) / "ladders" / name
        meta = A.read_json(d / "metadata.json", {})
        raw = k2_raw.load(d)
        step_s = A.k2_raw_duration(meta.get("step", "2m"))
        start, ms, st = (np.array(raw[k]) for k in ("start", "ms", "status"))
        scn = np.array(raw["scenario"], dtype=object)
        ok = (st >= 200) & (st < 400)
        for sname, t_start in raw["starts"].items():
            rate = float(sname.split("_")[1].replace("rps", "").replace("p", "."))
            m = (scn == sname) & (start >= t_start + 30.0) & (start < t_start + step_s)
            e = pool.setdefault(rate, {"lat": [], "ok": [], "shed": [], "replicates": 0})
            e["lat"].append(np.where(ok[m], ms[m], np.inf))
            e["ok"].append(ok[m])
            e["shed"].append(st[m] == 503)
            e["replicates"] += 1
    out = {}
    for rate, e in sorted(pool.items()):
        lat, okk, shed = np.concatenate(e["lat"]), np.concatenate(e["ok"]), np.concatenate(e["shed"])
        n = len(lat)
        out[rate] = {"replicates": e["replicates"], "requests": n, "p95_ms": A.pctl(lat, 95),
                     "error_pct": 100.0 * float((~okk).mean()) if n else None,
                     "shed_pct": 100.0 * float(shed.mean()) if n else None}
    return out


def c_slo_pooled(pooled, slo_ms):
    """Highest rate whose pooled p95 <= SLO and pooled error <= 1 % while every lower rate passes too (R07, R08)."""
    c = None
    for rate, e in sorted(pooled.items()):
        if not (e["p95_ms"] is not None and e["p95_ms"] <= slo_ms and (e["error_pct"] or 0) <= 1.0):
            break
        c = rate
    return c


def plateau(steps, lo, hi):
    """Plateau P (§23.8): median goodput of the overload steps between lo and hi that did not collapse. 'Collapsed'
    needs P itself (goodput < P / 2), so the median is taken once over all steps of the range and once more after
    dropping the steps below half of it (Part 24, implementation note I-2)."""
    g = [s_["goodput_rps"] for s_ in steps if lo <= s_["rate"] <= hi]
    if not g:
        return None, []
    p0 = float(np.median(g))
    keep = [x for x in g if x >= 0.5 * p0]
    return (float(np.median(keep)) if keep else p0), g


def first_bad(steps, half_p, above, include_blind=True):
    """Lowest step that collapsed (goodput < P / 2, R45) or went blind (§23.8). "Collapsed" is read only on overload
    steps, rate > `above` (C of the round): below capacity the goodput equals the offered rate, which is < P / 2 at
    the low steps without anything collapsing (Part 24, implementation note I-3)."""
    for s_ in sorted(steps, key=lambda x: x["rate"]):
        collapsed = half_p is not None and s_["rate"] > above and s_["goodput_rps"] < half_p
        if collapsed or (include_blind and s_.get("blind")):
            return s_["rate"], ("runtuh" if collapsed else "buta")
    return None, None


def transient_extras(d: Path, t0, start):
    """R03 inputs of one transient in the R59 window k6 t [190, 540) s: up, Ready and received counter / k6 rate."""
    lo, hi = t0 + k2_raw.ONSET + 70, t0 + k2_raw.LOAD_WINDOW[1]
    up = A.prom_series(d, "up_services")
    up_vals = [float(v) for ts, vs in up.values() for t, v in zip(ts, vs) if lo <= t < hi]
    ready = []
    for snap in A.jsonl(d / "pod-timeline.jsonl"):
        if lo <= snap["ts"] < hi:
            pods = [p for p in snap["pods"] if p.get("app") == SERVICE and not p.get("deleting")]
            ready.append(all((p.get("conditions") or {}).get("Ready", {}).get("status") == "True" for p in pods) and bool(pods))
    rec = A.prom_series(d, "k2_received_total")
    rec_vals = [float(v) for ts, vs in rec.values() for t, v in zip(ts, vs) if lo <= t < hi]
    k6 = float(((np.asarray(start) >= lo) & (np.asarray(start) < hi)).sum()) / (hi - lo)
    return {"up_min_r59": min(up_vals) if up_vals else None, "ready_all_r59": all(ready) if ready else None,
            "received_rps_r59": float(np.mean(rec_vals)) if rec_vals else None, "k6_rps_r59": k6,
            "received_over_k6_r59": (float(np.mean(rec_vals)) / k6) if rec_vals and k6 else None}


def session_t_cpu(paths: dict):
    """MF-1 (v0.5.5; R17 with the CPU measured directly, R09 per new sut node): T_CPU of a session = H2p CPU measured
    at 1.1 x L* on the session's sut node / 1.1. The trigger check reads the ratio to the target in force, so
    T_CPU = target x mean ratio / 1.1 (ladder 2026-10-31: 0.304 x 1.0405 / 1.1 -> 288m)."""
    v = (paths or {}).get("h2p") or {}
    reps = [x for x in v.get("replicate_ratios", []) if x is not None]
    if not reps or not v.get("target"):
        return None
    mean = float(np.mean(reps))
    se = float(np.std(reps, ddof=1)) / math.sqrt(len(reps)) if len(reps) >= 2 else None
    return {"t_cpu_m": round(1000.0 * v["target"] * mean / 1.1), "target_in_force_m": round(1000.0 * v["target"]),
            "h2p_ratio_mean": mean, "se_relative": (se / mean) if se is not None else None, "replicates": len(reps),
            "rule": "R17: T_CPU = CPU H2p terukur pada 1,1 × L* / 1,1 di node sut sesi (Part 23 v0.5.5, MF-1)"}


def trigger_tolerances(results: Path):
    """R18: tolerance per path = max(0.03, 2 x SD of the metric/target ratio of the 3 replicates at 1.1 L*); with the
    session T_CPU of MF-1."""
    res = A.read_json(Path(results) / "checks" / "trigger-check-ship.json")
    if not res:
        return None
    out = {}
    for path, v in (res.get("paths") or {}).items():
        reps = [x for x in v.get("replicate_ratios", []) if x is not None]
        sd = float(np.std(reps, ddof=1)) if len(reps) >= 2 else None
        tol = max(0.03, 2 * sd) if sd is not None else None
        mean = float(np.mean(reps)) if reps else None
        out[path] = {"replicate_ratios": reps, "mean": mean, "sd": sd, "tolerance": tol,
                     "within_1.10_pm_tol": (abs(mean - 1.1) <= tol) if mean is not None and tol is not None else None}
    return {"paths": out, "all_current_metrics_reported": res.get("all_current_metrics_reported"),
            "fallback_sequential_needed": res.get("fallback_sequential_needed"),
            "t_cpu_session": session_t_cpu(res.get("paths"))}


def _p_equiv(true_effect, margin, sd, b, reps, rng, chunk=5000):
    """P(exact HL interval at 95 % inside (-m, m)) for normal block differences (H3', Part 23 v0.6)."""
    i, j = np.triu_indices(b)
    k = S._signed_rank_critical(b, ALPHA)
    hits = done = 0
    while done < reps:
        n = min(chunk, reps - done)
        d = rng.normal(true_effect, sd, (n, b))
        w = np.sort((d[:, i] + d[:, j]) / 2.0, axis=1)
        hits += int(((w[:, k - 1] > -margin) & (w[:, w.shape[1] - k] < margin)).sum())
        done += n
    return hits / reps


def b_rule_equiv(true_effect, margin, sd=0.024, reps=20000, seed=20261031, b_cap=60):
    """R47 (v0.6): smallest b with P(setara) >= 0.8 for H3' when S3 = true_effect (delta_min(r)), SD from the K1 proxy
    0.024 as in v0.5 (§23.7); the power at b = 10 is reported too."""
    rng = np.random.default_rng(seed)
    b_perlu = None
    for b in range(6, b_cap + 1):
        if _p_equiv(true_effect, margin, sd, b, reps, rng) >= 0.8:
            b_perlu = b
            break
    return {"b_perlu": b_perlu, "power_at_b10": round(_p_equiv(true_effect, margin, sd, 10, reps, rng), 3),
            "true_effect": true_effect, "margin": margin, "sd": sd}


def calibrate(results: Path, cfg: dict):
    """The numbers the written rules of Part 23 §23.8 give (indicative on kind)."""
    import k2_sim
    results = Path(results)
    slo, f = float(cfg.get("slo_ms", 1000)), float(cfg.get("f", 0.8))
    lad = A.read_json(results / "analysis" / "ladders.json", {})
    trans = A.transient_rows(results, slo, design="topik-a")
    out = {"label": cfg.get("data_label"), "design": "topik-a", "slo_ms": slo, "f": f, "transients": trans, "notes": []}
    mine = sorted(((n, d) for n, d in lad.items() if d["meta"].get("service") == SERVICE
                   and (d["meta"].get("replicas") or 1) == 1 and (d["meta"].get("cpu_limit") or "500m") == cfg.get("cpu_limit", "500m")),
                  key=lambda kv: kv[1]["meta"].get("start") or 0)
    r1 = [(n, d) for n, d in mine if d["meta"].get("max_inflight") == 0 and d["meta"].get("metrics_mode") != "thread"]
    r1b = [(n, d) for n, d in mine if d["meta"].get("metrics_mode") == "thread"]
    rounds = {}
    for n, d in mine:
        k = d["meta"].get("max_inflight")
        if k and d["meta"].get("metrics_mode") != "thread":
            rounds.setdefault(k, []).append((n, d))
    if not r1:
        out["guard"] = "putaran 1 (--max-inflight 0) belum ada"
        return out
    pooled1 = pooled_rates(results, [n for n, _ in r1], slo)
    c1 = c_slo_pooled(pooled1, slo)
    out["round1"] = {"ladders": [n for n, _ in r1], "C1": c1, "pooled": pooled1}
    k_rounds = [{"K": k, "ladders": [n for n, _ in lads], "start": min(d["meta"].get("start") or 0 for _, d in lads)}
                for k, lads in rounds.items()]
    k_rounds.sort(key=lambda x: x["start"])
    prev_c = c1
    for kr in k_rounds:
        kr["pooled"] = pooled_rates(results, kr["ladders"], slo)
        kr["C"] = c_slo_pooled(kr["pooled"], slo)
        kr["K_implied"] = math.ceil(kr["C"] * slo / 1000.0) if kr["C"] else None
        kr["change_vs_previous"] = (abs(kr["C"] - prev_c) / prev_c) if kr["C"] and prev_c else None
        prev_c = kr["C"]
    out["k_rounds"] = [{k: v for k, v in kr.items() if k != "pooled"} | {"pooled": kr["pooled"]} for kr in k_rounds]
    if c1 is None:
        out["guard"] = "C1 tidak terdefinisi: laju terendah putaran 1 sudah gagal SLO"
        return out
    if not k_rounds:
        out["guard"] = f"putaran 2 diperlukan dengan K = ceil(C1 x SLO) = {math.ceil(c1 * slo / 1000.0)}"
        out["next_K"] = math.ceil(c1 * slo / 1000.0)
        return out
    last = k_rounds[-1]
    converged = last["change_vs_previous"] is not None and last["change_vs_previous"] <= 0.10
    out["K_status"] = {"rounds_with_K": len(k_rounds), "converged": converged, "K_final": last["K"] if converged or len(k_rounds) >= 3 else None,
                       "reason": ("C_SLO berubah <= 10% terhadap putaran sebelumnya" if converged else
                                  "3 putaran tanpa konvergensi: K putaran terakhir dipakai, deviasi bertanggal" if len(k_rounds) >= 3 else
                                  f"putaran berikutnya diperlukan dengan K = {last['K_implied']}")}
    if out["K_status"]["K_final"] is None:
        out["next_K"] = last["K_implied"]
        out["guard"] = out["K_status"]["reason"]
        return out
    k_final = out["K_status"]["K_final"]
    c = last["C"]
    steps_k = [s_ for n, d in rounds[k_final] for s_ in d["steps"]]
    steps_1 = [s_ for _, d in r1 for s_ in d["steps"]]
    lam_p_cand = round(2.1 * c, 1)
    p_val, p_steps = plateau(steps_k, 1.2 * c1, lam_p_cand)
    half_p = 0.5 * p_val if p_val else None
    buta_mati, why_mati = first_bad(steps_1, half_p, c1)
    runtuh_hidup, why_hidup = first_bad(steps_k, half_p, c)
    top_k = max(s_["rate"] for s_ in steps_k)
    # K acceptance (R11): shed at C_SLO <= 1 % (pooled) and no collapse at any step up to lambda_p.
    shed_at_c = last["pooled"].get(c, {}).get("shed_pct")
    collapse_to_lp = [s_["rate"] for s_ in steps_k if c < s_["rate"] <= lam_p_cand and half_p and s_["goodput_rps"] < half_p]
    k_accepted = shed_at_c is not None and shed_at_c <= 1.0 and not collapse_to_lp
    # CPU curve of the K-final round (mean over replicates) and T_CPU = CPU(1.1 L*) / 1.1 (R17).
    curve = sorted((rate, A.mean_of(reps, "cpu_cores_total")) for rate, reps in A.by_rate(steps_k).items()
                   if A.mean_of(reps, "cpu_cores_total") is not None)
    curve1 = sorted((rate, A.mean_of(reps, "cpu_cores_total")) for rate, reps in A.by_rate(steps_1).items()
                    if A.mean_of(reps, "cpu_cores_total") is not None)
    l_star = f * c
    low = [(x, y) for x, y in curve if x <= c * 1.05]
    t_cpu = float(np.interp(1.1 * l_star, *zip(*low))) / 1.1 if len(low) >= 2 else None
    low1 = [(x, y) for x, y in curve1 if x <= c1 * 1.05]
    t_cpu_off = float(np.interp(1.1 * l_star, *zip(*low1))) / 1.1 if len(low1) >= 2 else None
    # lambda_p with the R03 margin and the R04 fallback 2.1 -> 1.8 -> 1.5 x C (transients decide the rest).
    chosen = None
    candidates = []
    for ratio in (2.1, 1.8, 1.5):
        lp = round(ratio * c, 1)
        margin_ok = (runtuh_hidup >= 1.25 * lp) if runtuh_hidup is not None else (top_k >= 1.25 * lp)
        tm = [t for t in trans if t.get("peak_rate") == lp and t.get("config") == "b1-mati"]
        th = [t for t in trans if t.get("peak_rate") == lp and t.get("config") == "b1-hidup"]
        mati_collapses = (tm[-1]["goodput_after_60s_rps"] < half_p) if tm and half_p else None
        hidup = th[-1] if th else None
        hidup_ok = None if hidup is None or not half_p else (
            hidup["goodput_after_60s_rps"] >= half_p and (hidup.get("up_min_r59") or 0) >= 1
            and bool(hidup.get("ready_all_r59")) and (hidup.get("received_over_k6_r59") or 0) >= 0.95)
        cand = {"r": ratio, "lambda_p": lp, "margin_1.25_ok": margin_ok, "transient_b1_mati_collapses": mati_collapses,
                "transient_b1_hidup_holds": hidup_ok,
                "transients_present": {"b1-mati": bool(tm), "b1-hidup": bool(th)}}
        cand["R03_ok"] = bool(margin_ok and mati_collapses and hidup_ok)
        candidates.append(cand)
        if cand["R03_ok"]:
            chosen = cand
            break
        if margin_ok and (mati_collapses is None or hidup_ok is None):
            break            # transients at this lambda_p are still missing: R04 cannot move on yet
    out["lambda_p_candidates"] = candidates
    r = chosen["r"] if chosen else None
    lam_p = chosen["lambda_p"] if chosen else None
    out.update({
        "C1": c1, "K_final": k_final, "K_implied": last["K_implied"], "K_accepted_R11": k_accepted,
        "K_acceptance": {"shed_pct_at_C_SLO": shed_at_c, "collapse_steps_up_to_lambda_p": collapse_to_lp},
        "C_SLO": c, "L_star": l_star, "T_CPU_m": round(1000 * t_cpu) if t_cpu else None,
        "T_CPU_m_round1_off": round(1000 * t_cpu_off) if t_cpu_off else None,
        "lambda0": round(0.2 * c, 1), "plateau_P": p_val, "plateau_steps_goodput": p_steps, "collapse_threshold": half_p,
        "lambda_buta_mati": buta_mati, "lambda_buta_mati_reason": why_mati,
        "lambda_runtuh_hidup": runtuh_hidup, "lambda_runtuh_hidup_reason": why_hidup,
        "lambda_runtuh_hidup_censored_at": None if runtuh_hidup is not None else top_k,
        "cpu_curve_K_final": curve, "cpu_curve_round1": curve1,
        "cpu_per_request_at_C_ms": (1000.0 * float(np.interp(c, *zip(*curve))) / c) if len(curve) >= 2 else None,
        "r": r, "lambda_p": lam_p})
    out["saturation_ratio"] = {f"{x:.1f}": {"L_star": x * c, "ratio": (p_val / (1.1 * x * c)) if p_val else None}
                               for x in (0.7, 0.8, 0.9)}
    if r:
        rule = k2_sim.b_rule(r, sd=0.024, reps=int(cfg.get("power_reps", 200000)))
        # Part 23 v0.6 (R47, R61): b for H3' (equivalence within m); m provisional from the B1-hidup transient at
        # lambda_p (frozen from the pilot before gate 5). The directional b of v0.5 is kept as history.
        fb = [t["fraction_bad"] for t in trans if t.get("config") == "b1-hidup" and t.get("peak_rate") == lam_p
              and t.get("fraction_bad") is not None]
        m_prov = fb[-1] * HPA_SYNC_S / WINDOW_S if fb else None
        eq = b_rule_equiv(S.delta_min(r), m_prov, reps=int(cfg.get("power_reps_equiv", 20000))) if m_prov else None
        b_eq = eq["b_perlu"] if eq else None
        out["blocks"] = {"r": r, "delta": S.delta_min(r), "h3_margin_provisional": m_prov,
                         "b_perlu": b_eq, "power_at_b10": eq["power_at_b10"] if eq else None,
                         "b_H3_without_b_max": max(10, b_eq or 60), "b_full": 10,
                         "b_perlu_H3_berarah": rule["b_perlu"], "power_at_b10_H3_berarah": rule["power_at_b10"],
                         "note": "b_max (anggaran/kalender) hanya dari catatan privat pemilik; b_H3′ = min(maks(10, b′_perlu), b_max)"}
        out["N_perlu"] = math.ceil(lam_p / c)
        lp2 = round(1.5 * c, 1)
        step15 = [s_ for s_ in steps_k if abs(s_["rate"] - 1.5 * c1) <= 0.051 * c1]
        out["lambda_p2"] = {"lambda_p2": lp2,
                            "cond_above_buta_mati": (lp2 >= buta_mati + 0.1 * c) if buta_mati is not None else None,
                            "cond_b1_hidup_holds_at_1.5C1_step": (all(s_["goodput_rps"] >= half_p for s_ in step15)
                                                                 if step15 and half_p else None),
                            "cond_lambda_p_ge_1.8C": lam_p >= 1.8 * c}
        out["lambda_p2"]["all_ok"] = all(v is True for k, v in out["lambda_p2"].items() if k.startswith("cond_"))
    else:
        out["guard"] = "lambda_p belum dapat dipilih (R03/R04): lihat lambda_p_candidates"
    # Round 1b (laju-mati-T): did the scrape of the separate port survive?
    out["round1b_laju_mati_t"] = [{"ladder": n, "steps": [{k: s_.get(k) for k in ("rate", "goodput_rps", "up_min", "ready_min",
                                                                                  "received_recorded_rps", "k6_rps_same_window",
                                                                                  "accept_queue_max", "blind")}
                                                          for s_ in d["steps"]]} for n, d in r1b]
    out["trigger_check"] = trigger_tolerances(results)
    return out
