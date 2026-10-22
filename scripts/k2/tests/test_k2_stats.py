"""k2_stats against scipy (independent implementation) and published table values."""

import itertools
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import k2_stats as S  # noqa: E402


def _brute_force_p_greater(d):
    nz = np.array([x for x in d if x != 0])
    ranks = S._midranks(np.abs(nz))
    obs = ranks[nz > 0].sum()
    count = total = 0
    for signs in itertools.product((0, 1), repeat=len(nz)):
        total += 1
        count += (ranks * np.array(signs)).sum() >= obs - 1e-12
    return count / total


def test_wilcoxon_matches_scipy_exact_without_ties():
    rng = np.random.default_rng(1)
    for n in range(6, 16):
        d = rng.normal(0.01, 0.02, n)
        mine = S.wilcoxon_exact(d)
        ref = stats.wilcoxon(d, alternative="greater", method="exact")
        assert abs(mine["p_greater"] - ref.pvalue) < 1e-12, (n, mine["p_greater"], ref.pvalue)
        ref_less = stats.wilcoxon(d, alternative="less", method="exact")
        assert abs(mine["p_less"] - ref_less.pvalue) < 1e-12


def test_wilcoxon_with_ties_and_zeros_equals_full_enumeration():
    d = [0.01, 0.01, -0.02, 0.0, 0.03, 0.03, 0.03, -0.01, 0.02, 0.0, 0.05]
    mine = S.wilcoxon_exact(d)
    assert mine["n"] == 9 and mine["n_zero"] == 2
    assert abs(mine["p_greater"] - _brute_force_p_greater(d)) < 1e-12


def test_minimum_attainable_p_rule():
    # n = 5 nonzero pairs: smallest one-sided p is 1/32 > 0.025 -> not decidable (§19.4.8).
    assert not S.wilcoxon_exact([0.1, 0.2, 0.3, 0.4, 0.5])["decidable"]
    six = S.wilcoxon_exact([0.1, 0.2, 0.3, 0.4, 0.5, 0.6])
    assert six["decidable"] and abs(six["p_greater"] - 1 / 64) < 1e-12


def test_hl_interval_order_statistics_n10():
    # Hollander & Wolfe: n = 10, 95% interval = Walsh averages (9) and (47) (critical value 47).
    d = np.arange(1, 11, dtype=float)
    hl = S.hodges_lehmann(d)
    i, j = np.triu_indices(10)
    walsh = np.sort((d[i] + d[j]) / 2)
    assert hl["k"] == 9
    assert hl["lower"] == walsh[8] and hl["upper"] == walsh[46]
    assert hl["estimate"] == np.median(walsh)


def test_hl_coverage_near_nominal():
    rng = np.random.default_rng(2)
    cover = 0
    for _ in range(3000):
        hl = S.hodges_lehmann(rng.normal(0.0, 1.0, 10))
        cover += hl["lower"] <= 0 <= hl["upper"]
    assert 0.94 <= cover / 3000 <= 0.97


def test_sign_test_matches_binomial():
    d = [0.1, 0.2, -0.1, 0.3, 0.4, 0.05, 0.2, 0.1, -0.05, 0.3]
    mine = S.sign_test(d)
    ref = stats.binomtest(8, 10, 0.5, alternative="greater")
    assert abs(mine["p_greater"] - ref.pvalue) < 1e-12
    srt = np.sort(d)
    assert mine["lower"] == srt[1] and mine["upper"] == srt[8]


def test_decision_levels():
    dmin = 0.02
    big = S.wilcoxon_exact([0.05] * 3 + [0.04, 0.06, 0.07, 0.03, 0.05, 0.06, 0.08])
    assert S.decision_level(big, 0.05, 0.07, dmin) == "didukung (bermakna)"
    assert S.decision_level(big, 0.01, 0.07, dmin) == "didukung (kecil)"
    null = S.wilcoxon_exact([0.01, -0.01, 0.002, -0.003, 0.004, -0.001, 0.0005, -0.002, 0.003, -0.004])
    assert S.decision_level(null, 0.0, 0.004, dmin) == "tidak terbukti"
    assert S.decision_level(null, 0.0, 0.03, dmin) == "tidak dapat disimpulkan"
    neg = S.wilcoxon_exact([-x for x in [0.05, 0.04, 0.06, 0.07, 0.03, 0.05, 0.06, 0.08, 0.02, 0.01]])
    assert S.decision_level(neg, -0.05, -0.02, dmin) == "berlawanan"
    assert S.decision_level(S.wilcoxon_exact([0.1, 0.2]), 0.15, 0.2, dmin) == "tidak dapat diputuskan"


def test_readings_and_verdicts():
    assert S.auth_reading({"estimate": 0.0, "lower": -0.01, "upper": 0.01}, 0.02) == "kompetitif"
    assert S.auth_reading({"estimate": 0.05, "lower": 0.03, "upper": 0.07}, 0.02) == "tidak kompetitif"
    assert S.auth_reading({"estimate": 0.01, "lower": -0.01, "upper": 0.03}, 0.02) == "tidak dapat disimpulkan"
    s = {"estimate": 0.05, "lower": 0.03, "upper": 0.07}
    e = {"estimate": 0.0, "lower": -0.01, "upper": 0.02}
    assert S.h2_reading(s, e) == "sinyal > mekanisme"
    assert S.h2_reading({"estimate": 0.0, "lower": -0.005, "upper": 0.005},
                        {"estimate": 0.04, "lower": 0.02, "upper": 0.06}) == "mekanisme > sinyal"
    assert S.h2_reading(s, {"estimate": 0.03, "lower": 0.0, "upper": 0.06}) == "tidak tegas"
    assert S.h1_verdict("didukung (bermakna)", "kompetitif") == "didukung"
    assert S.h1_verdict("didukung (kecil)", "tidak dapat disimpulkan") == "didukung sebagian"
    assert S.h1_verdict("didukung (bermakna)", "tidak kompetitif") == "tidak didukung"
    assert S.h1_verdict("tidak terbukti", "kompetitif") == "tidak didukung"
    assert S.h1_verdict("berlawanan", "kompetitif") == "berlawanan"
    assert S.h1_verdict("tidak dapat disimpulkan", "kompetitif") == "tidak dapat disimpulkan"
    assert S.h1_verdict("didukung (bermakna)", "kompetitif", testable=False) == "tidak dapat diuji"
    assert S.h2_verdict("sinyal > mekanisme", "tidak tegas") == "didukung"
    assert S.h2_verdict("sinyal > mekanisme", "mekanisme > sinyal") == "berlawanan"
    assert S.h2_verdict("tidak tegas", "tidak tegas") == "tidak tegas"


def test_h2_reading_is_by_magnitude_and_direction_is_separate():
    # M-3 (2026-10-22): a strongly negative S with E ~ 0 reads 'sinyal > mekanisme'; direction reported apart.
    neg = {"estimate": -0.05, "lower": -0.07, "upper": -0.03}
    e0 = {"estimate": 0.0, "lower": -0.01, "upper": 0.02}
    assert S.h2_reading(neg, e0) == "sinyal > mekanisme"
    assert S.s_direction(neg) == "S < 0 (CPU lebih baik)"
    assert S.s_direction({"estimate": 0.05, "lower": 0.03, "upper": 0.07}) == "S > 0 (laju lebih baik)"
    # An S interval that contains 0 never reads 'sinyal > mekanisme', however wide.
    assert S.h2_reading({"estimate": 0.0, "lower": -0.2, "upper": 0.2}, e0) == "tidak tegas"
    # Overlap of |S| and |E| ranges stays 'tidak tegas'.
    assert S.h2_reading(neg, {"estimate": -0.03, "lower": -0.04, "upper": -0.02}) == "tidak tegas"
    assert S.s_direction({"estimate": 0.0, "lower": -0.01, "upper": 0.01}) == "tidak tegas"


def test_h1_refuted_component_wins_over_inconclusive():
    # m-9 (2026-10-22): auth 'tidak kompetitif' refutes the conjunction even if shipping is inconclusive.
    assert S.h1_verdict("tidak dapat disimpulkan", "tidak kompetitif") == "tidak didukung"
    assert S.h1_verdict("tidak dapat diputuskan", "tidak kompetitif") == "tidak didukung"
    assert S.h1_verdict("tidak dapat disimpulkan", "tidak dapat disimpulkan") == "tidak dapat disimpulkan"
    assert S.h1_verdict("berlawanan", "tidak kompetitif") == "berlawanan"


def test_cost_qualifier_sentence_rule():
    # K-2 (a): S_R = replica-seconds H2p - H3.
    h2p_more = {"estimate": 500.0, "lower": 200.0, "upper": 900.0}
    h3_more = {"estimate": -500.0, "lower": -900.0, "upper": -200.0}
    unclear = {"estimate": 10.0, "lower": -100.0, "upper": 150.0}
    assert "bukan 'mengungguli'" in S.cost_qualifier("CPU", h2p_more)
    assert S.cost_qualifier("CPU", h3_more).startswith("CPU mengungguli laju")
    assert "bukan 'mengungguli'" in S.cost_qualifier("laju", h3_more)
    assert S.cost_qualifier("laju", h2p_more).startswith("laju mengungguli CPU")
    assert "tidak tegas" in S.cost_qualifier("laju", unclear)
    assert S.cost_qualifier(None, unclear) is None
    assert S.better_from_level("didukung (kecil)") == "laju"
    assert S.better_from_level("berlawanan") == "CPU"
    assert S.better_from_level("tidak terbukti") is None


def test_delta_min_values_of_part19():
    assert round(S.delta_min(1.6), 3) == 0.013
    assert round(S.delta_min(1.8), 3) == 0.016
    assert round(S.delta_min(3.0), 3) == 0.024
    assert round(S.delta_min(4.0), 3) == 0.027
