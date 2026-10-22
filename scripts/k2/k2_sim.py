#!/usr/bin/env python3
"""
Kampanye 2 (K2) simulations frozen in Part 19 (checks 13-16 of §19.12.2).

Subcommands
  k1-proxy   K1 numbers the K2 design uses: fraction bad per K1 run at SLO 1000 ms in the load window,
             SD of the paired H2 - H3 spike differences per service (the power basis, §19.3.7), B2 SD
             per stratum (B2-drift rule, §19.3.11). Reads experiment-results-openloop/analysis/cache.
  sizecov    checks 13-14: size of the exact signed-rank test under a weak H0 (equal centres, K1
             residual shapes) and coverage of the 95% Hodges-Lehmann interval; b = 10 (§19.4.8).
  power      check 16 / rule b: power table and b = min(max(10, b_perlu), b_max) (§19.3.7).
  falsepos   check 15: rate of the reading "sinyal > mekanisme" on the boundary S = |E| (§19.4.2).

Run on Windows with the bundled interpreter, e.g.
  PYTHONUTF8=1 tools/python312/python.exe scripts/k2/k2_sim.py power --r 2.5 --b-max 22
"""

import argparse
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import k2_stats as S  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent.parent
K1_DIR = ROOT / "experiment-results-openloop"
LOAD_WINDOW = (120.0, 540.0)


# ── K1 as an external pilot ───────────────────────────────────────────────────

def k1_fraction_bad(slo_ms=1000.0, patterns=("spike", "gradual")):
    """{(service, config, pattern): [fraction bad rep1..rep5]} from the K1 raw-data cache."""
    out = {}
    for path in sorted((K1_DIR / "analysis" / "cache").glob("*_rep*.npz")):
        m = re.match(r"(auth-service|shipping-rate-service)_(\w+?)_(\w+)_rep(\d)\.npz", path.name)
        if not m or m.group(3) not in patterns:
            continue
        service, config, pattern, rep = m.group(1), m.group(2), m.group(3), int(m.group(4))
        log = (K1_DIR / service / config / pattern / f"rep{rep}" / "k6-output.log").read_text(errors="ignore")
        start = re.search(r"SCENARIO_START name=(\S+) start_ms=(\d+)", log)
        t0, scn_name = int(start.group(2)) / 1000.0, start.group(1)
        z = np.load(path)
        scn = list(z["scenarios"]).index(scn_name)
        begin = z["e_end"] - z["e_ms"] / 1000.0
        m_ = (z["e_scn"] == scn) & (begin >= t0 + LOAD_WINDOW[0]) & (begin < t0 + LOAD_WINDOW[1])
        bad = (~z["e_ok"][m_]) | (z["e_ms"][m_] > slo_ms)
        out.setdefault((service, config, pattern), {})[rep] = float(bad.mean())
    return {k: [v[r] for r in sorted(v)] for k, v in out.items()}


def k1_proxy(args):
    fb = k1_fraction_bad(args.slo)
    res = {"slo_ms": args.slo, "paired_sd_h2_minus_h3": {}, "b2_sd": {}, "b2_mean": {}, "cells": {}}
    for (svc, cfg, pat), vals in sorted(fb.items()):
        res["cells"][f"{svc}/{cfg}/{pat}"] = [round(v, 5) for v in vals]
    for svc in ("auth-service", "shipping-rate-service"):
        for pat in ("spike", "gradual"):
            d = np.array(fb[(svc, "h2", pat)]) - np.array(fb[(svc, "h3", pat)])
            u_sd = math.sqrt(np.var(fb[(svc, "h2", pat)], ddof=1) + np.var(fb[(svc, "h3", pat)], ddof=1))
            res["paired_sd_h2_minus_h3"][f"{svc}/{pat}"] = {
                "paired": round(float(np.std(d, ddof=1)), 4), "unpaired": round(float(u_sd), 4)}
            b2 = np.array(fb[(svc, "b2", pat)])
            res["b2_sd"][f"{svc}/{pat}"] = round(float(np.std(b2, ddof=1)), 5)
            res["b2_mean"][f"{svc}/{pat}"] = round(float(b2.mean()), 4)
    print(json.dumps(res, indent=1))
    if args.out:
        Path(args.out).write_text(json.dumps(res, indent=1), encoding="utf-8")
    return res


# ── Fast exact signed-rank for continuous simulated data ─────────────────────

def critical_upper(n, alpha=S.ALPHA_ONE_SIDED):
    """Smallest c with P(W+ >= c) <= alpha (no ties)."""
    dist = S._null_distribution(np.arange(1, n + 1) * 2)[::2]
    sf = np.cumsum(dist[::-1])[::-1]  # sf[c] = P(W+ >= c)
    ok = np.nonzero(sf <= alpha)[0]
    return int(ok[0]) if len(ok) else None


def w_plus_rows(d):
    """W+ per row of a (reps, n) array of continuous differences."""
    ranks = np.argsort(np.argsort(np.abs(d), axis=1), axis=1) + 1
    return (ranks * (d > 0)).sum(axis=1)


def hl_cover_rows(d, target, conf=0.95):
    n = d.shape[1]
    i, j = np.triu_indices(n)
    walsh = np.sort((d[:, i] + d[:, j]) / 2.0, axis=1)
    k = S._signed_rank_critical(n, (1 - conf) / 2)
    lo, hi = walsh[:, k - 1], walsh[:, walsh.shape[1] - k]
    return (lo <= target) & (target <= hi)


# ── Checks 13-14 ──────────────────────────────────────────────────────────────

def sizecov(args):
    fb = k1_fraction_bad(args.slo)
    rng = np.random.default_rng(args.seed)
    b, reps = args.b, args.reps
    c = critical_upper(b)
    contrasts = {"S": ("h2", "h3"), "E": ("k1", "h3")}
    rows = []
    for svc in ("shipping-rate-service", "auth-service"):
        for pat in ("spike", "gradual"):
            for name, (a, z) in contrasts.items():
                xa, xz = np.array(fb[(svc, a, pat)]), np.array(fb[(svc, z, pat)])
                ra, rz = xa - xa.mean(), xz - xz.mean()     # weak H0: equal centres, K1 shapes
                sd_d = float(np.std(xa - xz, ddof=1))
                jitter = 0.3 * sd_d
                out = {"contrast": name, "service": svc, "pattern": pat, "b": b, "reps": reps,
                       "critical_w_plus": c}
                for mode in ("paired", "separate"):
                    if mode == "paired":
                        idx = rng.integers(0, len(ra), size=(reps, b))
                        d = ra[idx] - rz[idx]
                    else:
                        d = ra[rng.integers(0, len(ra), size=(reps, b))] - rz[rng.integers(0, len(rz), size=(reps, b))]
                    d = d + rng.normal(0.0, jitter, size=d.shape)
                    w = w_plus_rows(d)
                    m = b * (b + 1) // 2
                    out[f"size_upper_{mode}"] = round(float((w >= c).mean()), 4)
                    out[f"size_lower_{mode}"] = round(float((m - w >= c).mean()), 4)
                    out[f"coverage_{mode}"] = round(float(hl_cover_rows(d, 0.0).mean()), 4)
                rows.append(out)
    for r in rows:
        print(f"{r['contrast']} {r['service']:<22} {r['pattern']:<8} paired {r['size_upper_paired']:.3f}/{r['size_lower_paired']:.3f}"
              f"  separate {r['size_upper_separate']:.3f}/{r['size_lower_separate']:.3f}"
              f"  coverage {r['coverage_paired']:.3f}/{r['coverage_separate']:.3f}")
    verdict = {"size_criterion": 0.03, "coverage_criterion": 0.93,
               "confirmatory_S_shipping_spike_max_size": max(
                   r[k] for r in rows if r["contrast"] == "S" and r["service"] == "shipping-rate-service"
                   and r["pattern"] == "spike" for k in ("size_upper_paired", "size_lower_paired",
                                                         "size_upper_separate", "size_lower_separate")),
               "min_coverage": min(min(r["coverage_paired"], r["coverage_separate"]) for r in rows)}
    print(json.dumps(verdict, indent=1))
    if args.out:
        Path(args.out).write_text(json.dumps({"rows": rows, "verdict": verdict, "seed": args.seed}, indent=1),
                                  encoding="utf-8")


# ── Check 16 / rule b ─────────────────────────────────────────────────────────

def power_at(b, effect, sd, reps, rng):
    c = critical_upper(b)
    if c is None:
        return 0.0
    d = rng.normal(effect, sd, size=(reps, b))
    return float((w_plus_rows(d) >= c).mean())


def b_rule(r, sd=0.024, b_max=None, reps=200000, seed=20261020, b_floor=10, b_cap=80):
    rng = np.random.default_rng(seed)
    dmin = S.delta_min(r)
    b_perlu, table = None, []
    for b in range(6, b_cap + 1):
        p = power_at(b, dmin, sd, reps, rng)
        table.append((b, round(p, 3)))
        if p >= 0.8:
            b_perlu = b
            break
    b_sel = max(b_floor, b_perlu if b_perlu else b_cap)
    capped = b_max is not None and b_sel > b_max
    if capped:
        b_sel = b_max
    out = {"r": r, "delta_min": round(dmin, 4), "sd": sd, "b_perlu": b_perlu, "b_max": b_max, "b": b_sel,
           "power_at_b10": round(power_at(10, dmin, sd, reps, rng), 3),
           "power_at_b": round(power_at(b_sel, dmin, sd, reps, rng), 3) if b_sel >= 6 else None,
           "capped_by_b_max": capped, "deviation_needed": b_max is not None and b_max < b_floor}
    if capped:
        # Smallest effect detectable with power 0.8 at the chosen b (frozen in advance, §19.3.7).
        lo, hi = dmin, 0.2
        for _ in range(30):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if power_at(b_sel, mid, sd, reps // 4, rng) < 0.8 else (lo, mid)
        out["min_detectable_effect"] = round(hi, 4)
    return out


def b_max_budget(a_left, f_left, c_hour, h_pilot):
    """b_anggaran = floor((0.9 A_sisa - F_sisa - c h_pilot) / (7 c)) (§19.3.7); 7 node-hours per block set."""
    return math.floor((0.9 * a_left - f_left - c_hour * h_pilot) / (7 * c_hour))


def power(args):
    rows = []
    rs = args.r if args.r else [1.8, 2.0, 2.5, 3.0, 4.0]
    b_max = args.b_max
    if args.budget:
        a_left, f_left, c_hour, h_pilot = args.budget
        b_budget = b_max_budget(a_left, f_left, c_hour, h_pilot)
        b_max = min(b_budget, args.b_calendar) if args.b_calendar else b_budget
    for r in rs:
        rows.append(b_rule(r, args.sd, b_max, args.reps, args.seed))
    print(f"{'r':>4} {'delta_min':>9} {'power b=10':>10} {'b_perlu':>7} {'b':>4} {'power b':>8}")
    for o in rows:
        print(f"{o['r']:>4} {o['delta_min']:>9.3f} {o['power_at_b10']:>10.2f} {str(o['b_perlu']):>7} {o['b']:>4} "
              f"{str(o['power_at_b']):>8}{'  capped, MDE ' + str(o.get('min_detectable_effect')) if o['capped_by_b_max'] else ''}")
    if args.out:
        Path(args.out).write_text(json.dumps({"rows": rows, "b_max": b_max}, indent=1), encoding="utf-8")


# ── Check 15 ──────────────────────────────────────────────────────────────────

def falsepos(args):
    rng = np.random.default_rng(args.seed)
    b = args.b
    rows = []
    for sd_s, sd_e, label in ((0.024, 0.024, "shipping SD"), (0.033, 0.033, "auth SD")):
        for v in (0.0, 0.01, 0.02, 0.03, 0.05):
            hits = 0
            for _ in range(args.reps):
                ds = rng.normal(v, sd_s, b)
                de = rng.normal(v, sd_e, b) * (1 if rng.random() < 0.5 else -1)
                reading = S.h2_reading(S.hodges_lehmann(ds), S.hodges_lehmann(de))
                hits += reading == "sinyal > mekanisme"
            rows.append({"sd": label, "S_eq_absE": v, "b": b, "rate_signal_gt_mechanism": round(hits / args.reps, 4)})
            print(rows[-1])
    if args.out:
        Path(args.out).write_text(json.dumps(rows, indent=1), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("k1-proxy")
    a.add_argument("--slo", type=float, default=1000.0)
    a.add_argument("--out")
    z = sub.add_parser("sizecov")
    z.add_argument("--slo", type=float, default=1000.0)
    z.add_argument("--b", type=int, default=10)
    z.add_argument("--reps", type=int, default=200000)
    z.add_argument("--seed", type=int, default=20261020)
    z.add_argument("--out")
    p = sub.add_parser("power")
    p.add_argument("--r", type=float, nargs="*")
    p.add_argument("--sd", type=float, default=0.024)
    p.add_argument("--b-max", type=int)
    p.add_argument("--b-calendar", type=int)
    p.add_argument("--budget", type=float, nargs=4, metavar=("A_SISA", "F_SISA", "C_PER_HOUR", "H_PILOT"),
                   help="b_anggaran inputs (private numbers: pass on the command line, never commit them)")
    p.add_argument("--reps", type=int, default=200000)
    p.add_argument("--seed", type=int, default=20261020)
    p.add_argument("--out")
    f = sub.add_parser("falsepos")
    f.add_argument("--b", type=int, default=10)
    f.add_argument("--reps", type=int, default=4000)
    f.add_argument("--seed", type=int, default=20261021)
    f.add_argument("--out")
    args = ap.parse_args()
    {"k1-proxy": k1_proxy, "sizecov": sizecov, "power": power, "falsepos": falsepos}[args.cmd](args)


if __name__ == "__main__":
    main()
