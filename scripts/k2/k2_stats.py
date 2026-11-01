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
  s_direction, cost_qualifier   direction of S and the quality-with-replicas sentence rule (S with S_R).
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


def decision_level(test: dict, estimate, upper, dmin, alpha=ALPHA_ONE_SIDED):
    """§19.4.8 levels for S > 0 (test from wilcoxon_exact or sign_test). alpha: the one-sided level the test is read
    at (topik A, Part 23 §23.6: the alpha of the hypothesis' Holm step); the minimum attainable p must reach it."""
    decidable = test.get("decidable") if alpha == ALPHA_ONE_SIDED else test.get("min_p_one_sided", 1.0) <= alpha
    if not decidable:
        return "tidak dapat diputuskan"
    if test["p_less"] <= alpha:
        return "berlawanan"
    if test["p_greater"] <= alpha:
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


def _abs_bounds(hl):
    """(smallest, largest) |x| over the interval [lower, upper]; smallest is 0 when it contains 0."""
    lo, hi = hl["lower"], hl["upper"]
    excludes_zero = lo > 0 or hi < 0
    return (min(abs(lo), abs(hi)) if excludes_zero else 0.0), max(abs(lo), abs(hi)), excludes_zero


def h2_reading(hl_s: dict, hl_e: dict):
    """§19.4.2 (magnitude reading since v0.8.3, 2026-10-22, red-team M-3): 'sinyal > mekanisme' when the S
    interval excludes 0 and its smallest |S| exceeds the largest |E| of the E interval; 'mekanisme > sinyal'
    symmetrically; otherwise 'tidak tegas'. The direction of S is reported separately (s_direction)."""
    if hl_s.get("estimate") is None or hl_e.get("estimate") is None:
        return "tidak tegas"
    s_min, s_max, s_excl = _abs_bounds(hl_s)
    e_min, e_max, e_excl = _abs_bounds(hl_e)
    if s_excl and s_min > e_max:
        return "sinyal > mekanisme"
    if e_excl and e_min > s_max:
        return "mekanisme > sinyal"
    return "tidak tegas"


def s_direction(hl_s: dict):
    """Direction of S = H2p - H3 from its 95% interval (positive = CPU worse)."""
    if hl_s.get("estimate") is None:
        return "tidak tegas"
    if hl_s["lower"] > 0:
        return "S > 0 (laju lebih baik)"
    if hl_s["upper"] < 0:
        return "S < 0 (CPU lebih baik)"
    return "tidak tegas"


def cost_qualifier(better, hl_sr: dict):
    """K-2 (a), 2026-10-22: the quality claim is always read with S_R = replica-seconds H2p - H3 in the load
    window (HL, 95%). better = 'laju' (S > 0 established), 'CPU' (S < 0 established) or None.
    'mengungguli' is not allowed when the configuration that is better on quality used more replicas."""
    if better is None:
        return None
    if hl_sr.get("estimate") is None:
        return f"{better} lebih baik pada mutu; S_R tidak tersedia"
    other = "CPU" if better == "laju" else "laju"
    # S_R > 0: H2p (CPU) used more replicas; S_R < 0: H3 (laju) used more.
    more_by_better = hl_sr["lower"] > 0 if better == "CPU" else hl_sr["upper"] < 0
    fewer_by_better = hl_sr["upper"] < 0 if better == "CPU" else hl_sr["lower"] > 0
    if more_by_better:
        return f"{better} lebih baik pada mutu dengan replika lebih banyak (bukan 'mengungguli')"
    if fewer_by_better:
        return f"{better} mengungguli {other}: mutu lebih baik dengan replika lebih sedikit"
    return f"{better} lebih baik pada mutu; selisih replika tidak tegas"


def better_from_level(level: str):
    """Which signal a decision level (19.4.8) or an interval establishes as better on quality."""
    if level.startswith("didukung"):
        return "laju"
    if level == "berlawanan":
        return "CPU"
    return None


def h1_verdict(shipping_level: str, auth_level: str, testable=True):
    """§19.4.1, order written down in v0.8.3 (2026-10-22, red-team m-9): (1) not testable; (2) shipping
    berlawanan; (3) a refuted component refutes the conjunction: shipping 'tidak terbukti' or auth
    'tidak kompetitif' -> 'tidak didukung', also when the other component is inconclusive; (4) shipping
    inconclusive -> 'tidak dapat disimpulkan'; (5) shipping supported -> 'didukung' / 'didukung sebagian'."""
    if not testable:
        return "tidak dapat diuji"
    if shipping_level == "berlawanan":
        return "berlawanan"
    if shipping_level == "tidak terbukti" or auth_level == "tidak kompetitif":
        return "tidak didukung"
    if shipping_level in ("tidak dapat disimpulkan", "tidak dapat diputuskan"):
        return "tidak dapat disimpulkan"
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
