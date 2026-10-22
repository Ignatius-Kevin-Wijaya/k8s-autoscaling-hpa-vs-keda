#!/usr/bin/env python3
"""
Offline HPA replay for the informativity condition (Part 19 §19.3.3, v0.8.3; red-team M-1 a, 2026-10-22).

The static condition min(ceil(r/f), 4) != min(ceil(CPU1(lambda_p)/T_CPU), 4) assumed that the first HPA decision
sees the peak value. Both signals are rate(...[1m]) series, so after the onset they ramp up for about 60 s and
the first decision falls as soon as the ratio passes 1.1 (red team, kind data). This module replays the HPA
algorithm on a 1 s grid for H2p (CPU per pod) and H3 (arrivals per pod) with the same inputs and compares the
replica trajectories 0-120 s after the onset. "Informative" = the two trajectories differ by >= 1 pod for
>= 15 s in at least half of the sampled phase combinations [DEC, 2026-10-22].

What is emulated (no behavior block, as in infrastructure/k2/templates):
  load      lambda(t) of k6 (spike: lambda0 until 120 s, linear to lambda_p in 10 s; gradual: 300 s ramp);
            split evenly over Ready pods (noConnectionReuse + kube-proxy)
  pods      created at a decision, Ready after d_ready s (measured in the ladder or pilot)
  signals   H3: arrivals per pod; H2p: CPU per pod = g(N) x cpu_curve(arrivals per pod), or a measured
            one-pod CPU trace while only the first pod is Ready; counters integrated on the 1 s grid
  path      scrape every 15 s; rate over the samples in (t - 60, t] (>= 2 samples); recording rule every
            15 s (H2p only for pods Ready >= 60 s, F9); adapter relist every 15 s (new series visible only
            after a relist); HPA sync every 15 s; the four phases are drawn independently from U(0, 15)
  HPA       calcPlainMetricReplicas (replica_calculator.go): ratio = mean(metric of pods with metrics) /
            target; tolerance 0.1; missing pods count as 0 on a scale-up; desired = ceil(ratio x pods with
            metrics); legacy scale-up limit max(2 x current, 4) (horizontal.go, behavior == nil); no
            scale-down inside the window (300 s stabilisation)

Usage:
  scripts/k2/k2_replay.py --c-slo 25 --l-star 20 --t-cpu 0.089 --lambda0 5 --lambda-p 47.5 \
      --cpu-curve "0:0.02,5:0.04,25:0.12,40:0.16,60:0.2" --d-ready 18 [--pattern spike] [--samples 400]
"""

import argparse
import json
import math
import random

import numpy as np

SYNC = 15.0
SCRAPE = 15.0
RULE = 15.0
RELIST = 15.0
RATE_WINDOW = 60.0
READY_FILTER = 60.0
TOLERANCE = 0.1
ONSET = 120.0
HORIZON = 120.0      # compare 0-120 s after the onset (red team M-1 a)
MIN_DIFF_S = 15.0    # >= 15 s with a difference of >= 1 pod [DEC]


def load_fn(pattern, lambda0, lambda_p):
    if pattern == "spike":
        return lambda t: lambda0 if t < ONSET else (lambda0 + (lambda_p - lambda0) * min(1.0, (t - ONSET) / 10.0))
    if pattern == "gradual":
        return lambda t: lambda0 if t < ONSET else (lambda0 + (lambda_p - lambda0) * min(1.0, (t - ONSET) / 300.0))
    raise ValueError(pattern)


def interp_curve(points):
    xs = np.array([p[0] for p in points], float)
    ys = np.array([p[1] for p in points], float)
    return lambda x: float(np.interp(x, xs, ys))


def simulate(signal, *, lambda_t, target, cpu_curve, d_ready, d_running=2.0, g=None, trace=None, phases,
             t_end=ONSET + HORIZON):
    """Replica trajectory {t: replicas} of one HPA (signal 'h2p' or 'h3') on a 1 s grid.

    trace: measured recording-rule series of the lone first pod (k6 time -> value), used while no other pod
    has been Ready inside the rate window. A new pod is Pending (ignored by groupPods) for d_running s, then
    Running but not Ready (missing: 0 on a scale-up), then Ready (receives traffic) at d_ready s."""
    ph_scrape, ph_rule, ph_relist, ph_sync = phases
    g = g or (lambda n: 1.0)
    pods = [{"created": -1e9, "ready": -1e9, "cum": 0.0, "samples": [], "rule": None, "visible": False}]
    traj = {}
    recs = []
    for step in range(int(t_end) + 1):
        t = float(step)
        ready = [p for p in pods if p["ready"] <= t]
        lam = lambda_t(t)
        per_pod = lam / len(ready) if ready else 0.0
        for p in pods:
            a = per_pod if p["ready"] <= t else 0.0
            v = a if signal == "h3" else (g(len(ready)) * cpu_curve(a) if p["ready"] <= t else 0.0)
            p["cum"] += v
        if (t - ph_scrape) % SCRAPE == 0:
            for p in pods:
                if p["ready"] <= t:          # metrics endpoint answers once the pod is Ready
                    p["samples"].append((t, p["cum"]))
        if (t - ph_rule) % RULE == 0:
            alone = not any(p["ready"] > t - RATE_WINDOW and p["ready"] <= t for p in pods[1:])
            for i, p in enumerate(pods):
                if i == 0 and trace is not None and alone:
                    p["rule"] = trace(t)
                    continue
                s = [x for x in p["samples"] if t - RATE_WINDOW < x[0] <= t]
                ok = len(s) >= 2 and (signal == "h3" or t - p["ready"] >= READY_FILTER)
                p["rule"] = (s[-1][1] - s[0][1]) / (s[-1][0] - s[0][0]) if ok else None
        if (t - ph_relist) % RELIST == 0:
            for p in pods:
                p["visible"] = p["visible"] or p["rule"] is not None
        if (t - ph_sync) % SYNC == 0 and t >= 0:
            current = len(pods)
            pending = sum(1 for p in pods if t < p["created"] + d_running)
            vals = [p["rule"] for p in pods if p["visible"] and p["rule"] is not None]
            missing = current - pending - len(vals)
            desired = current
            if vals:
                ratio = float(np.mean(vals)) / target
                if missing == 0:
                    if abs(ratio - 1.0) > TOLERANCE:
                        desired = math.ceil(ratio * len(vals))
                else:
                    filled = vals + ([0.0] * missing if ratio >= 1.0 else [target] * missing)
                    new_ratio = float(np.mean(filled)) / target
                    if not (abs(new_ratio - 1.0) <= TOLERANCE or (ratio > 1.0 and new_ratio < 1.0)
                            or (ratio < 1.0 and new_ratio > 1.0)):
                        desired = math.ceil(new_ratio * len(filled))
            recs.append((t, desired))
            desired = max(d for tt, d in recs if t - tt < 300.0)        # scale-down stabilisation 300 s
            desired = min(desired, max(2 * current, 4))                 # legacy scale-up limit
            for _ in range(desired - current):
                pods.append({"created": t, "ready": t + d_ready, "cum": 0.0, "samples": [], "rule": None,
                             "visible": False})
        traj[t] = len(pods)
    return traj


def compare(a, b):
    """Seconds in [onset, onset + 120] with |replicas H2p - replicas H3| >= 1."""
    return sum(1 for t in a if ONSET <= t <= ONSET + HORIZON and abs(a[t] - b[t]) >= 1)


def replay(*, c_slo, l_star, t_cpu, lambda0, lambda_p, cpu_curve, d_ready, d_running=2.0, pattern="spike", g=None,
           traces=None, samples=400, seed=20261022):
    """traces: {'h2p': f, 'h3': f} measured one-pod recording-rule series (k6 time), e.g. from the B1 transient."""
    rng = random.Random(seed)
    lam = load_fn(pattern, lambda0, lambda_p)
    traces = traces or {}
    diff_s, informative, first = [], 0, {"h2p": [], "h3": []}
    at = {"h2p": {60: [], 120: []}, "h3": {60: [], 120: []}}
    for _ in range(samples):
        phases = tuple(float(rng.randrange(15)) for _ in range(4))
        tr = {sig: simulate(sig, lambda_t=lam, target=(t_cpu if sig == "h2p" else l_star), cpu_curve=cpu_curve,
                            d_ready=d_ready, d_running=d_running, g=g, trace=traces.get(sig), phases=phases)
              for sig in ("h2p", "h3")}
        d = compare(tr["h2p"], tr["h3"])
        diff_s.append(d)
        informative += d >= MIN_DIFF_S
        for sig in tr:
            up = [t for t in sorted(tr[sig]) if t >= ONSET and tr[sig][t] > 1]
            first[sig].append(up[0] - ONSET if up else None)
            for k in at[sig]:
                at[sig][k].append(tr[sig][ONSET + k])
    med = lambda xs: float(np.median([x for x in xs if x is not None])) if any(x is not None for x in xs) else None  # noqa: E731
    return {"pattern": pattern, "samples": samples, "seed": seed,
            "fraction_informative": informative / samples, "informative": informative / samples >= 0.5,
            "median_seconds_with_difference": float(np.median(diff_s)),
            "median_first_scale_up_s": {k: med(v) for k, v in first.items()},
            "median_replicas": {sig: {f"onset+{k}s": float(np.median(v)) for k, v in at[sig].items()} for sig in at},
            "inputs": {"c_slo": c_slo, "l_star": l_star, "t_cpu": t_cpu, "lambda0": lambda0, "lambda_p": lambda_p,
                       "d_ready": d_ready, "d_running": d_running, "traces": sorted(traces), "g": g is not None}}


def trace_from_series(ts, vs, t0):
    """Step function (last value at or before t) of an exported Prometheus series, in k6 time."""
    rel = np.asarray(ts, float) - t0
    vals = np.asarray(vs, float)

    def f(t):
        i = int(np.searchsorted(rel, t, side="right")) - 1
        return float(vals[i]) if i >= 0 else float(vals[0])
    return f


def parse_points(text):
    return [tuple(float(x) for x in item.split(":")) for item in text.split(",") if item]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--c-slo", type=float, required=True)
    ap.add_argument("--l-star", type=float, required=True)
    ap.add_argument("--t-cpu", type=float, required=True, help="H2p target, cores per pod")
    ap.add_argument("--lambda0", type=float, required=True)
    ap.add_argument("--lambda-p", type=float, required=True)
    ap.add_argument("--cpu-curve", required=True, help='one-pod CPU (cores) vs offered rate: "rate:cores,..."')
    ap.add_argument("--g", default="", help='CPU-per-pod factor vs Ready pods: "N:g,..." (default 1)')
    ap.add_argument("--d-ready", type=float, required=True)
    ap.add_argument("--d-running", type=float, default=2.0)
    ap.add_argument("--pattern", default="spike", choices=("spike", "gradual"))
    ap.add_argument("--samples", type=int, default=400)
    args = ap.parse_args()
    g = interp_curve(parse_points(args.g)) if args.g else None
    out = replay(c_slo=args.c_slo, l_star=args.l_star, t_cpu=args.t_cpu, lambda0=args.lambda0, lambda_p=args.lambda_p,
                 cpu_curve=interp_curve(parse_points(args.cpu_curve)), d_ready=args.d_ready, d_running=args.d_running,
                 pattern=args.pattern,
                 g=g, samples=args.samples)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
