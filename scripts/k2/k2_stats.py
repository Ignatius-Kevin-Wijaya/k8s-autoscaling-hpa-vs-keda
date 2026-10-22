"""
Kampanye 2 (K2) statistics frozen in Part 19 §19.4.8 (numpy only; scipy is used only in the unit
tests as an independent cross-check).

  wilcoxon_exact   Wilcoxon signed-rank on the within-block differences: zeros dropped (Wilcoxon's
                   rule), midranks for ties, exact null distribution of W+ over all 2^n sign flips.
                   The distribution is built by dynamic programming over the (doubled, integer)
                   midranks, which gives exactly the same probabilities as enumerating the 2^n
                   assignments, for any n.
  hodges_lehmann   median of the Walsh averages, with the exact 95% interval from the no-ties null
                   distribution (Hollander & Wolfe).
  sign_test        exact sign test and the order-statistic interval for the median difference
                   (used for the secondary gradual test, §19.4.8 decision of 2026-10-20).
  decision_level   the five levels of §19.4.8 for a directional test of S > 0.
  auth_reading, h2_reading, h1_verdict, h2_verdict   the pre-registered readings (§19.4.1, §19.4.2).
  delta_min(r)     (1 - 1/r) x 15 / 420 (§19.3.7).
"""

import math

import numpy as np

ALPHA_ONE_SIDED = 0.025


def delta_min(r: float) -> float:
    return (1.0 - 1.0 / r) * 15.0 / 420.0


def _midranks(values):
    order = np.argsort(values, kind="mergesort")
    ranks = np.empty(len(values), dtype=float)
    sorted_vals = np.asarray(values)[order]
    i = 0
    while i < len(values):
        j = i
        while j + 1 < len(values) and sorted_vals[j + 1] == sorted_vals[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j + 2) / 2.0
        i = j + 1
    return ranks


def _null_distribution(ranks2):
    """P(W2 = k) for W2 = sum of a random subset of the integer weights ranks2 (each in w.p. 1/2)."""
    total = int(sum(ranks2))
    dist = np.zeros(total + 1)
    dist[0] = 1.0
    for w in ranks2:
        w = int(w)
        shifted = np.zeros_like(dist)
        shifted[w:] = dist[: total + 1 - w]
        dist = (dist + shifted) / 2.0
    return dist


def wilcoxon_exact(d):
    """Exact signed-rank test. Returns n, W+, p_greater, p_less, p_two_sided, min attainable p."""
    d = np.asarray([x for x in d if x is not None and not math.isnan(x)], dtype=float)
    nz = d[d != 0]
    n = len(nz)
    if n == 0:
        return {"n": 0, "w_plus": None, "p_greater": 1.0, "p_less": 1.0, "p_two_sided": 1.0,
                "min_p_one_sided": 1.0, "decidable": False}
    ranks = _midranks(np.abs(nz))
    ranks2 = np.rint(ranks * 2).astype(int)
    dist = _null_distribution(ranks2)
    w2 = int(ranks2[nz > 0].sum())
    cdf = np.cumsum(dist)
    p_less = float(cdf[w2])                       # P(W+ <= observed)
    p_greater = float(1.0 - (cdf[w2 - 1] if w2 > 0 else 0.0))  # P(W+ >= observed)
    p_two = min(1.0, 2.0 * min(p_less, p_greater))
    min_p = 0.5 ** n
    return {"n": n, "n_zero": int(len(d) - n), "w_plus": w2 / 2.0, "p_greater": p_greater, "p_less": p_less,
            "p_two_sided": p_two, "min_p_one_sided": min_p, "decidable": min_p <= ALPHA_ONE_SIDED}


def _signed_rank_critical(n, alpha_one_sided):
    """Largest k with P(W+ <= k - 1) <= alpha (no ties): the HL interval uses order statistics k."""
    dist = _null_distribution(np.arange(1, n + 1) * 2)  # doubled ranks 2..2n -> W2 = 2 W+
    w = dist[::2]  # W2 is always even without ties
    cdf = np.cumsum(w)
    k = int(np.searchsorted(cdf, alpha_one_sided, side="right"))  # number of values with cdf <= alpha
    return k  # P(W+ <= k-1) <= alpha < P(W+ <= k)


def hodges_lehmann(d, conf=0.95):
    d = np.asarray([x for x in d if x is not None and not math.isnan(x)], dtype=float)
    n = len(d)
    if n == 0:
        return {"n": 0, "estimate": None, "lower": None, "upper": None}
    i, j = np.triu_indices(n)
    walsh = np.sort((d[i] + d[j]) / 2.0)
    est = float(np.median(walsh))
    k = _signed_rank_critical(n, (1 - conf) / 2)
    m = len(walsh)
    if k < 1:
        lower, upper = -math.inf, math.inf
    else:
        lower, upper = float(walsh[k - 1]), float(walsh[m - k])
    return {"n": n, "estimate": est, "lower": lower, "upper": upper, "k": k, "walsh": m}


def sign_test(d, conf=0.95):
    d = np.asarray([x for x in d if x is not None and not math.isnan(x)], dtype=float)
    nz = d[d != 0]
    n, pos = len(nz), int((nz > 0).sum())
    probs = np.array([math.comb(n, k) for k in range(n + 1)], dtype=float) / 2.0 ** n if n else np.array([1.0])
    p_greater = float(probs[pos:].sum()) if n else 1.0
    p_less = float(probs[: pos + 1].sum()) if n else 1.0
    srt = np.sort(d)
    nn = len(d)
    # Interval [d_(k), d_(nn-k+1)] with P(Bin(nn, 1/2) < k) <= alpha/2.
    cdf = np.cumsum([math.comb(nn, k) for k in range(nn + 1)]) / 2.0 ** nn if nn else np.array([1.0])
    alpha2 = (1 - conf) / 2
    k = int(np.searchsorted(cdf, alpha2, side="right"))  # P(B <= k-1) <= alpha2
    if k < 1 or nn == 0:
        lower, upper = -math.inf, math.inf
    else:
        lower, upper = float(srt[k - 1]), float(srt[nn - k])
    return {"n": n, "positive": pos, "p_greater": p_greater, "p_less": p_less,
            "median": float(np.median(d)) if nn else None, "lower": lower, "upper": upper,
            "min_p_one_sided": 0.5 ** n if n else 1.0, "decidable": n > 0 and 0.5 ** n <= ALPHA_ONE_SIDED}


def decision_level(test: dict, estimate, upper, dmin):
    """§19.4.8 levels for S > 0 (test from wilcoxon_exact or sign_test)."""
    if not test.get("decidable"):
        return "tidak dapat diputuskan"
    if test["p_less"] <= ALPHA_ONE_SIDED:
        return "berlawanan"
    if test["p_greater"] <= ALPHA_ONE_SIDED:
        return "didukung (bermakna)" if estimate >= dmin else "didukung (kecil)"
    if upper is not None and upper < dmin:
        return "tidak terbukti"
    return "tidak dapat disimpulkan"


def auth_reading(hl: dict, dmin):
    if hl.get("estimate") is None:
        return "tidak dapat disimpulkan"
    if hl["upper"] < dmin:
        return "kompetitif"
    if hl["lower"] > dmin:
        return "tidak kompetitif"
    return "tidak dapat disimpulkan"


def h2_reading(hl_s: dict, hl_e: dict):
    """§19.4.2: 'sinyal > mekanisme', 'mekanisme > sinyal' or 'tidak tegas' for one service."""
    if hl_s.get("estimate") is None or hl_e.get("estimate") is None:
        return "tidak tegas"
    e_max = max(abs(hl_e["lower"]), abs(hl_e["upper"]))
    s_max = max(abs(hl_s["lower"]), abs(hl_s["upper"]))
    if hl_s["lower"] > e_max:
        return "sinyal > mekanisme"
    e_excludes_zero = hl_e["lower"] > 0 or hl_e["upper"] < 0
    e_min = min(abs(hl_e["lower"]), abs(hl_e["upper"])) if e_excludes_zero else 0.0
    if e_excludes_zero and e_min > s_max:
        return "mekanisme > sinyal"
    return "tidak tegas"


def h1_verdict(shipping_level: str, auth_level: str, testable=True):
    if not testable:
        return "tidak dapat diuji"
    if shipping_level == "berlawanan":
        return "berlawanan"
    if shipping_level in ("tidak dapat disimpulkan", "tidak dapat diputuskan"):
        return "tidak dapat disimpulkan"
    if shipping_level == "tidak terbukti" or auth_level == "tidak kompetitif":
        return "tidak didukung"
    if shipping_level.startswith("didukung"):
        return "didukung" if auth_level == "kompetitif" else "didukung sebagian"
    return "tidak dapat disimpulkan"


def h2_verdict(shipping_reading: str, auth_reading_: str, testable=True):
    if not testable:
        return "tidak dapat diuji"
    if "mekanisme > sinyal" in (shipping_reading, auth_reading_):
        return "berlawanan"
    if shipping_reading == "sinyal > mekanisme":
        return "didukung"
    return "tidak tegas"


def a12(x, y):
    """Vargha-Delaney A12 = P(X > Y) + 0.5 P(X = Y)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) == 0 or len(y) == 0:
        return None
    gt = (x[:, None] > y[None, :]).sum()
    eq = (x[:, None] == y[None, :]).sum()
    return float((gt + 0.5 * eq) / (len(x) * len(y)))
