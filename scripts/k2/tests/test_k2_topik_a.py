"""Topik A (Part 23 v0.5.1, §23.12 butir 4): runner objects and plan, DQ changes with negative tests, the frozen
inference (RM1 Holm with p_H1 = max, H1b four levels, RM2, RM4 conditional), the descriptive R51 reading, the per-run
mechanism outputs, the report tables and the ladder calibration — on synthetic data with known answers."""

import gzip
import json
import random
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import k2_analysis as A  # noqa: E402
import k2_dq  # noqa: E402
import k2_runner as R  # noqa: E402
import k2_stats as S  # noqa: E402
import k2_topik_a as TA  # noqa: E402
import k2lib as L  # noqa: E402
import test_k2_dq as TD  # noqa: E402

T0 = 1_800_000_000.0
SVC = "shipping-rate-service"
SC = {"c_slo": 50.0, "l_star": 40.0, "t_cpu_m": 200, "base_rate": 10.0, "peak_rate": 105.0, "peak_rate_2": 75.0,
      "max_inflight": 50, "bulkhead_slots": 0}


class FakeSession:
    delay_max = 15.0
    design = "topik-a"

    def __init__(self, design="topik-a"):
        self.design = design
        self.cfg = {"design": design, "cpu_request": "250m", "cpu_limit": "500m", "max_replicas": 100, "metrics_port": 9464,
                    "services": {SVC: dict(SC)}}
        self.images = {"SHIPPING_IMAGE": "k2-local/shipping-rate-service:abc"}

    def svc(self, service):
        return self.cfg["services"][service]

    def image(self, service):
        return self.images["SHIPPING_IMAGE"]


def _iso(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f") + "Z"


# ── Runner: objects, plan ─────────────────────────────────────────────────────

def test_deployment_per_configuration():
    s = FakeSession()
    t = R.deployment_yaml(s, SVC, "laju-mati-t", "r1")
    assert "k2-metrics: thread" in t and 'k2-metrics-port: "9464"' in t
    assert '- name: METRICS_PORT\n              value: "9464"' in t and '- name: MAX_INFLIGHT_REQUESTS\n              value: "0"' in t
    for config, k in (("laju-mati", "0"), ("b1-mati", "0"), ("cpu-mati", "0"), ("dilayani-mati", "0"), ("laju-hidup", "50"),
                      ("b1-hidup", "50"), ("cpu-hidup", "50"), ("dilayani-hidup", "50")):
        t = R.deployment_yaml(s, SVC, config, "r1")
        assert "k2-metrics: service" in t and 'k2-metrics-port: "0"' in t, config
        assert f'- name: MAX_INFLIGHT_REQUESTS\n              value: "{k}"' in t, config
        assert '- name: BULKHEAD_SLOTS\n              value: "0"' in t
    # Ladder round 1b: the thread server on an explicit ladder Deployment.
    t = R.deployment_yaml(s, SVC, "ladder", "l1", max_inflight=0, metrics_thread=True)
    assert "k2-metrics: thread" in t and '- name: MAX_INFLIGHT_REQUESTS\n              value: "0"' in t
    # K2 Deployments keep the K2 behaviour: metrics on the service port, METRICS_PORT 0 (= off).
    s2 = FakeSession("k2")
    t = R.deployment_yaml(s2, SVC, "h3", "r1")
    assert "k2-metrics: service" in t and '- name: MAX_INFLIGHT_REQUESTS\n              value: "50"' in t


def test_autoscaler_templates_per_configuration():
    s = FakeSession()
    cpu = R.autoscaler_yaml(s, SVC, "cpu-mati")
    assert "type: Resource" in cpu and "name: cpu" in cpu and 'averageValue: "200m"' in cpu and "behavior:" not in cpu
    for config in ("laju-mati", "laju-mati-t", "laju-hidup"):
        y = R.autoscaler_yaml(s, SVC, config)
        assert "k2_http_requests_received_per_second" in y and 'averageValue: "40.0"' in y and f"k2-config: {config}" in y
    for config in ("dilayani-hidup", "dilayani-mati"):
        assert "k2_http_requests_served_per_second" in R.autoscaler_yaml(s, SVC, config)
    h2p = R.autoscaler_yaml(s, SVC, "cpu-hidup")
    assert "k2_cpu_usage_cores_ready" in h2p and 'averageValue: "200m"' in h2p
    trig = R.autoscaler_yaml(s, SVC, "trigger-check")
    assert "minReplicas: 1\n  maxReplicas: 1" in trig
    for metric in ("k2_http_requests_received_per_second", "k2_http_requests_served_per_second",
                   "k2_cpu_usage_cores_ready", "name: cpu"):
        assert metric in trig
    assert not L.is_autoscaled("b1-mati") and not L.is_autoscaled("b1-hidup") and L.is_autoscaled("cpu-mati")
    # Topik A has no KEDA: no ScaledObject to delete or wait for; K2 keeps its list.
    assert all(kind == "hpa" for kind, _ in R.autoscaler_objects(SVC, "topik-a"))
    assert ("scaledobject", f"{SVC}-k1") in R.autoscaler_objects(SVC)


def test_k2_autoscalers_render_as_before():
    s = FakeSession("k2")
    s.cfg["services"][SVC].update(l_star=20, t_cpu_m=89)
    assert R.autoscaler_yaml(s, SVC, "h3") == L.render(L.TEMPLATES / "h3.yaml", SERVICE=SVC, MAX_REPLICAS=100, L_STAR=20)
    assert R.autoscaler_yaml(s, SVC, "h2p") == L.render(L.TEMPLATES / "h2p.yaml", SERVICE=SVC, MAX_REPLICAS=100, T_CPU_M=89)


def test_make_plan_topik_a_blocks_and_served_off_placement():
    s = FakeSession()
    plan = R.make_plan_topik_a(s, "S1", 11, full=4, full_start=1, h3=2, lp2=1, campaign_seed=99, served_off_count=3,
                               full_total=10)
    off = R.served_off_blocks(99, 10, 3)
    assert plan["served_off_full_blocks"] == off and len(set(off)) == 3 and all(1 <= x <= 10 for x in off)
    assert R.served_off_blocks(99, 10, 3) == off                       # drawn once, reproducible
    kinds = [b["block_type"] for b in plan["blocks"]]
    assert sorted(kinds) == ["full"] * 4 + ["h3"] * 2 + ["lp2"]
    for b in plan["blocks"]:
        configs = sorted(r["config"] for r in b["runs"])
        if b["block_type"] == "full":
            base = sorted(L.TOPIK_A_BLOCKS["full"])
            assert configs == sorted(base + ([L.TOPIK_A_SERVED_OFF] if b["full_number"] in off else [])), b
        elif b["block_type"] == "h3":
            assert configs == ["cpu-hidup", "laju-hidup"]
        else:
            assert configs == sorted(L.TOPIK_A_BLOCKS["lp2"]) and all(r["peak_rate"] == 75.0 for r in b["runs"])
        assert [r["position"] for r in b["runs"]] == list(range(1, len(b["runs"]) + 1))
        assert all(0 <= r["delay_s"] <= 15 for r in b["runs"])
    again = R.make_plan_topik_a(s, "S1", 11, full=4, h3=2, lp2=1, campaign_seed=99)
    assert [[r["run_id"] for r in b["runs"]] for b in again["blocks"]] == [[r["run_id"] for r in b["runs"]] for b in plan["blocks"]]
    # Gate-3 kind plan: one full block that carries dilayani-mati, one H3 block, one lambda_p2 run.
    kind = R.make_plan_topik_a(s, "KA", 5, full=1, h3=1, lp2=1, served_off_count=1, full_total=1, lp2_configs=["laju-mati"])
    sizes = sorted(len(b["runs"]) for b in kind["blocks"])
    assert sizes == [1, 2, 9]
    # An interrupted block is repeated whole with its type and full-block number.
    carry = [{"session": "S1", "block": 2, "block_type": "full", "full_number": off[0]}]
    rep = R.make_plan_topik_a(s, "S2", 3, carry=carry, campaign_seed=99)
    assert len(rep["blocks"]) == 1 and len(rep["blocks"][0]["runs"]) == 9 and rep["blocks"][0]["repeats_interrupted"] == "S1:2"


def test_k6_env_takes_the_run_peak():
    s = FakeSession()
    assert R.k6_env(s, SVC, "spike")["PEAK_RATE"] == 105.0
    assert R.k6_env(s, SVC, "spike", peak_rate=75.0)["PEAK_RATE"] == 75.0


# ── DQ (Part 23 §23.10) with negative tests ───────────────────────────────────

CFG_A = dict(TD.CFG, design="topik-a")


def _ta_run(tmp, config, mutate=None, received=None, infra_drop=(), metric_path=None):
    """metric_path: (before, after) restart counts of a kube-system metrics-server pod added to the infra snapshots."""
    d = TD.make_run(tmp, mutate)
    meta = json.loads((d / "metadata.json").read_text())
    meta["run"] = dict(TD.RUN, config=config, run_id=f"t-{config}")
    (d / "metadata.json").write_text(json.dumps(meta))
    received = received or (lambda pod, t: 10.0)
    res = [{"metric": {"pod": p}, "values": [[T0 + k, str(received(p, T0 + k))] for k in range(0, 720, 5)]}
           for p in ("p1", "p2", "p3")]
    (d / "prom_k2_received.json").write_text(json.dumps({"data": {"result": res}}))
    if infra_drop:
        for name in ("infra-before.json", "infra-after.json"):
            pods = [p for p in json.loads((d / name).read_text()) if p.get("app") not in infra_drop and p.get("ns") not in infra_drop]
            (d / name).write_text(json.dumps(pods))
    if metric_path:
        for name, restarts in zip(("infra-before.json", "infra-after.json"), metric_path):
            pods = json.loads((d / name).read_text())
            pods.append(TD._pod("metrics-server-849cf99989-5bflz", node="infra", app=None, ns="kube-system",
                                owner="ReplicaSet", restarts=restarts, uid="uid-ms"))
            (d / name).write_text(json.dumps(pods))
    return d


def _eval(config, cfg=CFG_A, **kw):
    with tempfile.TemporaryDirectory() as tmp:
        return k2_dq.evaluate_run(_ta_run(Path(tmp) / "run", config, **kw), cfg)


def test_dq6_only_with_shedding_on_and_on_the_received_series():
    low = lambda pod, t: 1.0 if pod == "p3" else 10.0   # noqa: E731
    on = _eval("laju-hidup", received=low)
    assert on["failed"] == ["DQ6"] and on["DQ6"]["series"] == "k2_received" and "p3" in on["DQ6"]["low_share"]
    for config in ("laju-mati", "laju-mati-t", "cpu-mati", "b1-mati", "dilayani-mati"):
        off = _eval(config, received=low)
        assert "DQ6" not in off["failed"], config
        assert off["DQ6"]["skipped"].startswith("shedding mati") and off["DQ6"]["shares_outcome"]["p3"] < 0.2
    # The K2 arrival series is not what topik A reads: a low arrival share alone does not fail DQ6.
    arr = _eval("laju-hidup", mutate=lambda s: s.update(arrival=lambda pod, t: 1.0 if pod == "p3" else 10.0))
    assert "DQ6" not in arr["failed"]


def test_dq5_without_keda_and_auth_db():
    # Topik A installs neither: their absence is fine, the watched set is monitoring + carrier-mock.
    out = _eval("laju-hidup", infra_drop=("keda", "auth-db"))
    assert out["failed"] == [] and out["DQ5"]["watched"] == {
        "namespaces": ["monitoring"], "apps": ["carrier-mock-service"],
        "metric_path": ["kube-system/metrics-server*", "kube-system/gke-metrics-agent*"]}
    out = _eval("laju-hidup", mutate=lambda s: s.update(infra_after_restart=True))      # prometheus restarted
    assert out["failed"] == ["DQ5"]
    # A KEDA pod recreated is not watched by topik A (it is by K2).
    assert _eval("laju-hidup", mutate=lambda s: s.update(infra_after_new=True))["failed"] == []
    assert TD._failed(lambda s: s.update(infra_after_new=True))[0] == ["DQ5"]


def test_dq5_watches_the_cpu_mati_metric_path():
    """Owner decision 2026-10-28 (Part 24 G-3): a metrics-server restart during a topik A run fails DQ5 (all
    configurations, as K2 does for its metric path); K2 does not watch metrics-server."""
    for config in ("cpu-mati", "laju-hidup"):
        assert _eval(config, metric_path=(0, 1))["failed"] == ["DQ5"], config
        assert _eval(config, metric_path=(0, 0))["failed"] == [], config
    with tempfile.TemporaryDirectory() as tmp:
        d = _ta_run(Path(tmp) / "run", "laju-hidup", metric_path=(0, 1))
        assert k2_dq.dq5(d)["pass"] and "metrics-server-849cf99989-5bflz" in k2_dq.dq5(d, "topik-a")["restarted"]


def test_dq7_explicit_limit_makes_too_many_replicas_an_outcome():
    limited = lambda s: s.update(hpa=lambda t: TD._hpa(desired=1 if t < T0 + 125 else 3,  # noqa: E731
                                                        limited="TooManyReplicas" if t > T0 + 300 else None))
    assert _eval("cpu-mati", mutate=limited)["failed"] == ["DQ7"]
    out = _eval("cpu-mati", cfg=dict(CFG_A, max_replicas_explicit_limit=True), mutate=limited)
    assert out["failed"] == [] and out["DQ7"]["too_many_replicas_is_outcome"] and out["DQ7"]["too_many_replicas_snapshots"] > 0

    def pending(s):
        s["pods"] = lambda t: [TD._pod("p1")] if t < T0 + 125 else [TD._pod("p1"), TD._pod("p2", ready_t=T0 + 140),
                                                                    TD._pod("p3", ready_t=T0 + 141, scheduled=False)]
    assert "DQ7" in _eval("cpu-mati", cfg=dict(CFG_A, max_replicas_explicit_limit=True), mutate=pending)["failed"]


def test_dq3_autoscaled_topik_a_configs_and_failures_after_onset_are_outcomes():
    no_hpa = lambda s: s.update(hpa=lambda t: dict(TD._hpa(), target="other"))   # noqa: E731
    assert _eval("cpu-mati", mutate=no_hpa)["failed"] == ["DQ3"]
    assert _eval("b1-mati", mutate=lambda s: s.update(pods=lambda t: [TD._pod("p1")], hpa=lambda t: dict(TD._hpa(), target="x")))["failed"] == []

    def blind_after_onset(s):
        s["hpa"] = lambda t: TD._hpa(desired=1, active="False" if t > T0 + 170 else "True")
        s["pods"] = lambda t: [dict(TD._pod("p1"), conditions={"Ready": {"status": "False" if t > T0 + 200 else "True",
                                                                          "t": T0 - 200},
                                                                "PodScheduled": {"status": "True"}})]
    assert _eval("laju-mati", mutate=blind_after_onset)["failed"] == []


# ── Statistics and inference (§23.6) ──────────────────────────────────────────

def test_holm_step_down_and_tost():
    h = TA.holm({"H1": 0.004, "H5": 0.3, "H2": 0.01})
    assert h["H1"]["alpha_step"] == 0.025 / 3 and h["H1"]["rejected"]
    assert h["H2"]["alpha_step"] == 0.0125 and h["H2"]["rejected"]
    assert h["H5"]["alpha_step"] == 0.025 and not h["H5"]["rejected"]
    # Step-down stops at the first non-rejection.
    h = TA.holm({"H1": 0.009, "H5": 0.001, "H2": 0.002})
    assert h["H5"]["rejected"] and h["H2"]["rejected"] and h["H1"]["rejected"]
    h = TA.holm({"H1": 0.02, "H5": 0.0125, "H2": 0.0001})
    assert h["H2"]["rejected"] and h["H5"]["rejected"] and h["H1"]["rejected"]
    h = TA.holm({"H1": 0.001, "H5": 0.02, "H2": 0.0124})
    assert h["H1"]["rejected"] and h["H2"]["rejected"] and h["H5"]["rejected"]
    h = TA.holm({"H1": 0.013, "H5": 0.014, "H2": 0.0001})
    assert h["H2"]["rejected"] and not h["H1"]["rejected"] and not h["H5"]["rejected"]   # stops at H1 (0.013 > 0.0125)
    assert h["H5"]["p"] <= h["H5"]["alpha_step"]
    # TOST: differences tightly around 0 -> both one-sided p = 1/2^n; around 2 x delta -> p_tost large.
    d = [0.001 * x for x in (-2, 1, -1, 2, 0.5, -0.5, 1.5, -1.5, 0.2, -0.2)]
    t = TA.tost(d, 0.0187)
    assert t["p_tost"] == 0.5 ** 10
    assert TA.tost([0.037 + x for x in d], 0.0187)["p_tost"] > 0.5


def test_h1b_reading_and_h1_verdict_levels():
    rng = random.Random(1)
    same = [rng.gauss(0, 0.002) for _ in range(10)]
    assert TA.h1b_reading(same, 0.025 / 3, 0.0187)["reading"] == "setara secara praktis"
    helps = [rng.gauss(0.10, 0.005) for _ in range(10)]
    assert TA.h1b_reading(helps, 0.025 / 3, 0.0187)["reading"] == "terbantah"
    small = [0.012 + 0.004 * x for x in (-1, 1, -0.5, 0.5, 0, 2, -2, 1.5, -1.5, 3)]
    assert TA.h1b_reading(small, 0.025 / 3, 0.0187)["reading"] == "membantu kecil"
    wide = [rng.gauss(0, 0.05) for _ in range(10)]
    assert TA.h1b_reading(wide, 0.025 / 3, 0.0187)["reading"] == "tidak dapat disimpulkan"
    # The interval of the Holm step is 1 - 2 alpha (97.5% at alpha 0.0125).
    assert abs(TA.h1b_reading(same, 0.0125, 0.0187)["conf"] - 0.975) < 1e-12
    assert TA.h1_verdict("didukung (bermakna)", "setara secara praktis", True) == "didukung"
    assert TA.h1_verdict("didukung (bermakna)", "setara secara praktis", False) == "tidak dapat disimpulkan"
    assert TA.h1_verdict("didukung (kecil)", "membantu kecil", True) == "didukung sebagian"
    assert TA.h1_verdict("didukung (bermakna)", "terbantah", True) == "tidak didukung"
    assert TA.h1_verdict("tidak terbukti", "setara secara praktis", True) == "tidak didukung"
    assert TA.h1_verdict("berlawanan", "setara secara praktis", True) == "tidak didukung"
    assert TA.h1_verdict("didukung (bermakna)", "tidak dapat disimpulkan", True) == "tidak dapat disimpulkan"


def test_decision_level_at_the_holm_alpha():
    # n = 6: min p = 1/64 = 0.0156 -> decidable at 0.025 but not at the first Holm step 0.0083 (§23.6).
    d = [0.05, 0.06, 0.04, 0.05, 0.07, 0.055]
    t = S.wilcoxon_exact(d)
    assert S.decision_level(t, 0.05, 0.07, 0.0187) == "didukung (bermakna)"
    assert S.decision_level(t, 0.05, 0.07, 0.0187, alpha=0.025 / 3) == "tidak dapat diputuskan"
    assert S.decision_level(S.wilcoxon_exact(d + [0.05]), 0.05, 0.07, 0.0187, alpha=0.025 / 3) == "didukung (bermakna)"


# K1-like levels (Part 23 §23.2); the collapsed ones at 0.99 so the noise never clips at 1.0.
MAIN = {"b1-mati": 0.99, "cpu-mati": 0.30, "laju-mati": 0.99, "laju-mati-t": 0.99, "b1-hidup": 0.888,
        "cpu-hidup": 0.16, "laju-hidup": 0.10, "dilayani-hidup": 0.888, "dilayani-mati": 0.99}


def _blocks(effects, n_full=10, n_h3=7, n_lp2=3, sd=0.002, seed=3, served_off=(2, 5, 9)):
    rng = random.Random(seed)
    blks = {}
    for i in range(1, n_full + n_h3 + n_lp2 + 1):
        btype = "full" if i <= n_full else ("h3" if i <= n_full + n_h3 else "lp2")
        configs = list(L.TOPIK_A_BLOCKS[btype]) + ([L.TOPIK_A_SERVED_OFF] if btype == "full" and i in served_off else [])
        shift = rng.gauss(0, 0.002)
        blks[f"S:{i}"] = {"type": btype, "full_number": i if btype == "full" else None,
                          "configs": {c: {"run_id": f"r{i}-{c}", "fraction_bad": min(1.0, max(0.0, effects[c] + shift + rng.gauss(0, sd)))}
                                      for c in configs}}
    return blks


def test_inference_both_collapse_scenario():
    """Laju without shedding collapses like B1, also with the thread endpoint: H1 didukung, H5 tidak terbukti,
    H2 bermakna, H3' laju unggul secara praktis (S3 0.06 > m), H4a bermakna with ratio < 1, floor note 'ketiganya
    runtuh' (MF-2: the thread endpoint is at the floor too)."""
    inf = TA.inference(_blocks(MAIN), 2.1, 0.96)
    lv = inf["levels"]["delta"]
    f = lv["RM1"]
    assert abs(inf["delta"] - S.delta_min(2.1)) < 1e-12
    assert f["n"] == {"S1a": 10, "S1b": 10, "S5": 10, "S2": 10}
    assert f["H1a"]["level"] == "didukung (bermakna)" and f["H1b"]["reading"] == "setara secara praktis"
    assert f["H1_verdict"] == "didukung" and f["floor_note"].startswith("ketiganya runtuh")
    assert f["p"]["H1"] == max(f["p"]["H1a"], f["p"]["H1b_tost"]["p_tost"])
    assert f["H5"]["level"] == "tidak terbukti" and f["H2"]["level"] == "didukung (bermakna)"
    assert f["sentence_H1_H5"] == TA.SENT_RM1_H1[("didukung", "tidak terbukti")]
    assert lv["RM2"]["n"] == 17 and lv["RM2"]["label"] == "laju unggul secara praktis"
    assert abs(inf["h3_margin"] - 0.888 * 15 / 420) < 0.002 and inf["h3_margin_source"].startswith("sementara")
    assert lv["klaim_gabungan"]["branch"] == "berbalik"
    assert lv["RM2"]["HL_per_block_type"]["full"]["n"] == 10 and lv["RM2"]["HL_per_block_type"]["h3"]["n"] == 7
    assert lv["RM4"]["level"] == "didukung (bermakna)" and lv["RM4"]["sentence"] == TA.SENT_RM4["<1 bermakna"]
    assert lv["urutan_sinyal_berbalik"] is True
    assert set(inf["levels"]) == {"delta", "half", "double"}
    assert abs(inf["levels"]["double"]["delta"] - 2 * inf["delta"]) < 1e-12
    assert inf["proteksi_langsung"]["n"] == 10 and 0.09 < inf["proteksi_langsung"]["estimate"] < 0.12


def test_inference_thread_endpoint_rescues_and_rate_helps_scenarios():
    eff = dict(MAIN, **{"laju-mati-t": 0.40})
    f = TA.inference(_blocks(eff), 2.1, 0.96)["levels"]["delta"]["RM1"]
    assert f["H5"]["level"] == "didukung (bermakna)" and f["H1_verdict"] == "didukung"
    assert f["sentence_H1_H5"] == TA.SENT_RM1_H1[("didukung", "didukung")]
    assert f["floor_note"] == "keduanya runtuh"           # laju-mati-T is not at the floor here
    eff = dict(MAIN, **{"laju-mati": 0.70})
    f = TA.inference(_blocks(eff), 2.1, 0.96)["levels"]["delta"]["RM1"]
    assert f["H1b"]["reading"] == "terbantah" and f["H1_verdict"] == "tidak didukung"
    # Saturation ratio >= 1: the RM4 sentence of S13 not met, whatever the level.
    lv = TA.inference(_blocks(MAIN), 2.1, 1.05)["levels"]["delta"]
    assert lv["RM4"]["sentence"] == TA.SENT_RM4[">=1"] and lv["RM4"]["condition_S13"] is False
    # Too few pairs: n = 6 cannot reach the first Holm step; H3 with 5 pairs cannot be decided.
    few = TA.inference(_blocks(MAIN, n_full=5, n_h3=0, n_lp2=0, served_off=()), 2.1, 0.96)["levels"]["delta"]
    assert few["RM2"]["level"] == "tidak dapat diputuskan" and few["RM2"]["label"] == "tidak dapat diputuskan"


def test_sentences_added_on_2026_10_28():
    """G-1: RM4 with ratio < 1 has sentences for 'berlawanan' and 'tidak dapat diputuskan'; G-2: 'tidak dapat
    diputuskan' has its own sentence in RM1 (H1 and H2), RM2 and RM4."""
    assert TA.rm4_sentence(0.96, "berlawanan") == TA.SENT_RM4["<1 berlawanan"]
    assert TA.rm4_sentence(0.96, "tidak dapat diputuskan") == TA.SENT_UNDECIDABLE
    assert TA.rm4_sentence(1.05, "tidak dapat diputuskan") == TA.SENT_RM4[">=1"]          # row "≥ 1 | apa pun"
    assert TA.rm4_sentence(0.96, "didukung (kecil)") == TA.SENT_RM4["<1 lain"]
    lv = TA.inference(_blocks(MAIN, n_full=5, n_h3=0, n_lp2=0, served_off=()), 2.1, 0.96)["levels"]["delta"]
    assert lv["RM1"]["H1_verdict"] == "tidak dapat disimpulkan" and lv["RM1"]["sentence_H1_H5"] == TA.SENT_UNDECIDABLE
    assert lv["RM1"]["H2"]["level"] == "tidak dapat diputuskan" and lv["RM1"]["sentence_H2"] == TA.SENT_UNDECIDABLE
    assert lv["RM2"]["sentence"] == TA.SENT_UNDECIDABLE and lv["RM4"]["sentence"] == TA.SENT_UNDECIDABLE
    # With enough pairs the old sentences stay.
    full = TA.inference(_blocks(MAIN), 2.1, 0.96)["levels"]["delta"]
    assert full["RM1"]["sentence_H1_H5"] != TA.SENT_UNDECIDABLE and full["RM2"]["sentence"] != TA.SENT_UNDECIDABLE


def test_h3_equivalence_levels_and_combined_claim():
    """Part 23 v0.6: H3' reads the exact HL 95 % interval against +-m; the combined claim has a branch for every
    outcome; b_H3' comes from the equivalence simulation; m is frozen from the config or provisional from B1-hidup."""
    rnd = random.Random(5)
    m = 0.0338
    near = [rnd.gauss(0.0, 0.004) for _ in range(12)]
    assert TA.h3_equivalence(near, m)["level"] == "setara secara praktis"
    assert TA.h3_equivalence([x + 0.07 for x in near], m)["level"] == "laju unggul secara praktis"
    assert TA.h3_equivalence([x - 0.07 for x in near], m)["level"] == "CPU unggul secara praktis"
    wide = [rnd.gauss(0.03, 0.05) for _ in range(12)]
    assert TA.h3_equivalence(wide, m)["level"] == "tidak dapat disimpulkan"
    assert TA.h3_equivalence(near[:5], m)["level"] == "tidak dapat diputuskan"
    assert TA.h3_equivalence(near, None)["level"] == "tidak dapat disimpulkan"
    assert TA.h3_equivalence(near, m)["tost"]["p_tost"] < 0.025
    assert TA.combined_claim("didukung (bermakna)", "setara secara praktis")["branch"] == "penyamaan"
    assert TA.combined_claim("didukung (bermakna)", "laju unggul secara praktis")["branch"] == "berbalik"
    assert TA.combined_claim("didukung (bermakna)", "CPU unggul secara praktis")["branch"] == "cpu_tetap"
    assert TA.combined_claim("didukung (bermakna)", "tidak dapat diputuskan")["branch"] == "h3_terbuka"
    assert TA.combined_claim("didukung (kecil)", "setara secara praktis")["branch"] == "tanpa"
    # Equal signals with shedding: H3' setara, the combined claim is 'penyamaan'; a frozen m is used as given.
    inf = TA.inference(_blocks(dict(MAIN, **{"cpu-hidup": 0.10})), 1.5, 0.96, 0.0338)
    lv = inf["levels"]["delta"]
    assert inf["h3_margin"] == 0.0338 and inf["h3_margin_source"].startswith("dibekukan")
    assert lv["RM2"]["level"] == "setara secara praktis" and lv["RM2"]["sentence"] == TA.SENT_RM2["setara secara praktis"]
    assert lv["klaim_gabungan"]["branch"] == "penyamaan" and lv["urutan_sinyal_berbalik"] is False
    assert abs(inf["levels"]["half"]["margin"] - 0.0169) < 1e-12
    # b'_perlu at S3 = delta_min(1.5), m 0.0338, SD 0.024: 13 with 20 000 replicates (review §10.2); coarser here.
    eq = TA.b_rule_equiv(S.delta_min(1.5), 0.0338, reps=4000)
    assert 10 <= eq["b_perlu"] <= 17 and 0.6 < eq["power_at_b10"] < 0.8


def test_block_rule_line_warns_on_a_calibration_from_before_v0_6():
    """Gate 3 offline check 2026-11-01: a calibration.json without `b_perlu_H3_berarah` holds the directional b_perlu."""
    new = {"blocks": {"r": 1.5, "delta": 0.0119, "h3_margin_provisional": 0.0338, "b_perlu": 13,
                      "b_H3_without_b_max": 13, "b_perlu_H3_berarah": 36}}
    old = {"blocks": {"r": 1.8, "delta": 0.0159, "b_perlu": 22, "b_H3_without_b_max": 22}}
    assert len(TA.block_rule_lines(new)) == 1 and "b′_perlu = 13" in TA.block_rule_lines(new)[0]
    assert len(TA.block_rule_lines(old)) == 2 and "PERINGATAN" in TA.block_rule_lines(old)[1]
    assert len(TA.block_rule_lines(None)) == 1


def test_mf2_h5_small_effect_has_its_own_sentence():
    """MF-2 (Part 23 v0.5.5): H5 'didukung (kecil)' at the floor must not produce the endpoint sentence."""
    small = TA.rm1_sentence("didukung", "didukung (kecil)")
    assert small == TA.SENT_RM1_H1[("didukung", "didukung (kecil)")]
    assert small != TA.SENT_RM1_H1[("didukung", "didukung")]
    assert TA.rm1_sentence("didukung", "didukung (bermakna)") == TA.SENT_RM1_H1[("didukung", "didukung")]
    assert TA.rm1_sentence("didukung", "tidak dapat disimpulkan") == TA.SENT_RM1_H1[("didukung", "lain")]
    # A small consistent shift of laju-mati-T at the floor (both stay at 1 pod): the level can reach 'kecil', and the
    # sentence follows it.
    eff = dict(MAIN, **{"laju-mati-t": 0.984})
    f = TA.inference(_blocks(eff, sd=0.0005), 2.1, 0.96)["levels"]["delta"]["RM1"]
    if f["H5"]["level"] == "didukung (kecil)":
        assert f["sentence_H1_H5"] == small
    assert f["H5"]["level"] != "didukung (bermakna)"


def test_mf3_rm4_row_from_the_campaign_blocks():
    """MF-3 (v0.5.5): the RM4 row comes from the per-block B1-hidup ratios (all < 1, all >= 1, both sides); the ladder
    ratio is only a provisional fallback."""
    assert TA.rm4_regime([0.95, 0.98], 1.2)[:2] == ("<1", 0.965)
    assert TA.rm4_regime([1.02, 1.10], 0.9)[0] == ">=1"
    regime, value, source = TA.rm4_regime([1.02, 0.97, 1.01], None)
    assert regime == "campuran" and value == 1.01 and source.startswith("kampanye")
    regime, value, source = TA.rm4_regime([None, None], 0.997)
    assert regime == "<1" and value == 0.997 and source.startswith("ladder")
    assert TA.rm4_regime([], None) == (None, None, None)
    assert TA.rm4_sentence(None, "didukung (bermakna)", "campuran") == TA.SENT_RM4["campuran"]
    assert TA.rm4_sentence(None, "didukung (bermakna)", "<1") == TA.SENT_RM4["<1 bermakna"]
    # Per-block plateaus of B1-hidup decide over the ladder ratio passed in.
    blks = _blocks(MAIN)
    for i, (name, blk) in enumerate(sorted(blks.items())):
        for row in blk["configs"].values():
            row.update(l_star_run=36.0, t_cpu_m_run=288, peak_rate=67.5)
        if "b1-hidup" in blk["configs"]:
            blk["configs"]["b1-hidup"].update(served_per_pod_r59=38.5 if i % 2 else 41.0, cpu_ready_per_pod_r59=0.465)
    lv = TA.inference(blks, 1.5, 0.96)["levels"]["delta"]
    assert lv["RM4"]["regime"] == "campuran" and lv["RM4"]["sentence"] == TA.SENT_RM4["campuran"]
    assert lv["RM4"]["condition_S13"] is False and lv["RM4"]["saturation_ratio_source"].startswith("kampanye")
    assert len(lv["RM4"]["saturation_ratio_per_block"]) == 10


def test_mf1_session_t_cpu_and_headrooms():
    """MF-1 (v0.5.5): T_CPU of a session from the trigger check (H2p), and per session the T_CPU in force, the CPU
    headroom of B1-hidup and the rate headroom lambda_p / L*; HL of H3 per session."""
    # Ladder 2026-10-31 (Part 24 §24.16.5): target 0.304, H2p ratios 1.066 / 0.998 / 1.058 -> 288m.
    paths = {"h2p": {"replicate_ratios": [1.0660244360902256, 0.9976503759398497, 1.0576923076923075], "target": 0.304}}
    t = TA.session_t_cpu(paths)
    assert t["t_cpu_m"] == 288 and t["target_in_force_m"] == 304 and t["replicates"] == 3
    assert 0.015 < t["se_relative"] < 0.025
    assert TA.session_t_cpu({}) is None and TA.session_t_cpu({"h2p": {"replicate_ratios": [], "target": 0.3}}) is None
    blks = _blocks(MAIN)
    for name, blk in blks.items():
        for row in blk["configs"].values():
            row.update(l_star_run=36.0, t_cpu_m_run=288, peak_rate=67.5)
        if "b1-hidup" in blk["configs"]:
            blk["configs"]["b1-hidup"].update(served_per_pod_r59=40.19, cpu_ready_per_pod_r59=0.465)
    per_block, sessions = TA.b1_hidup_plateaus(blks)
    assert abs(per_block["S:1"]["saturation_ratio"] - 40.19 / 39.6) < 1e-9
    assert abs(per_block["S:1"]["cpu_headroom"] - 0.465 / 0.288) < 1e-9
    assert sessions["S"]["t_cpu_m"] == [288] and sessions["S"]["rate_headroom"] == [1.875] and sessions["S"]["one_t_cpu"]
    lv = TA.inference(blks, 1.5, None)["levels"]["delta"]
    assert lv["RM2"]["HL_per_session"]["S"]["n"] == 17
    assert "T_CPU 288m" in lv["RM2"]["calibration_note"] and "PERINGATAN" not in lv["RM2"]["calibration_note"]
    # Two T_CPU values in one session are flagged.
    next(iter(blks.values()))["configs"]["b1-mati"]["t_cpu_m_run"] = 304
    assert "PERINGATAN" in TA.calibration_note(TA.b1_hidup_plateaus(blks)[1])


def test_descriptive_r51_reading():
    blks = _blocks(MAIN)
    inf = TA.inference(blks, 2.1, 0.96)
    desc = TA.descriptive(blks, inf)
    a = desc["A_lambda_p2"]
    assert a["contrasts"]["S1a"]["reading"] == "searah" and a["contrasts"]["S1a"]["chance"] == 0.125
    assert a["contrasts"]["S1a"]["n"] == 3 and abs(a["delta_r2"] - S.delta_min(1.5)) < 1e-12
    assert a["configs"]["laju-hidup"]["n"] == 3
    b = desc["B_dilayani_mati"]
    assert b["S4b"]["n"] == 3 and len(b["runs"]) == 3 and b["S4b"]["reference_sign"] == 1.0
    assert TA.r51([0.1, -0.1, 0.2], 1.0)["reading"] == "campuran"
    assert TA.r51([0.1], 1.0)["note"] and TA.r51([0.1], 1.0)["chance"] == 0.5


# ── Per-run outputs, report end to end ────────────────────────────────────────

def _series(pods, fn, t0):
    return {"data": {"result": [{"metric": {"pod": p}, "values": [[t0 + k, str(fn(p, t0 + k))] for k in range(0, 725, 5)]}
                                for p in pods]}}


def write_ta_run(root, run, frac_bad, rng, blind=False, scaled=True):
    d = root / "runs" / run["run_id"]
    d.mkdir(parents=True)
    t0 = T0 + 30000 * run["block"] + 1200 * run["position"]
    lines = []
    for i in range(3000):
        start = t0 + 120 + i * 0.14
        bad = rng.random() < frac_bad
        ms, status = (1500.0, 200) if bad and rng.random() < 0.5 else ((5000.0, 0) if bad else (200.0, 200))
        lines.append(json.dumps({"type": "Point", "metric": "req_e2e_duration",
                                 "data": {"time": _iso(start + ms / 1000), "value": ms,
                                          "tags": {"status": str(status), "scenario": "openloop_spike"}}}))
    (d / "k6-results.json.gz").write_bytes(gzip.compress(("\n".join(lines) + "\n").encode()))
    (d / "k6-output.log").write_text(f"SCENARIO_START name=openloop_spike start_ms={int(t0 * 1000)}\n")
    auto = L.is_autoscaled(run["config"])
    (d / "metadata.json").write_text(json.dumps({"run": run, "pods_at_start": [{"uid": "u0", "created": t0 - 270}],
                                                 "hpa_created": [t0 - 130] if auto else [], "peak_rate": 105.0,
                                                 "max_inflight": 50 if L.TOPIK_A[run["config"]]["shedding"] else 0}))
    (d / "dq.json").write_text(json.dumps({"pass": True, "failed": []}))
    pods_after = 3 if auto and scaled and not blind else 1
    with open(d / "pod-timeline.jsonl", "w") as fp, open(d / "hpa-timeline.jsonl", "w") as fh:
        for k in range(0, 720, 5):
            t = t0 + k
            n = 1 if k < 150 else pods_after
            pods = [{"name": f"p{j}", "uid": f"u{j}", "app": SVC, "created": t0 - 270 if j == 0 else t0 + 140,
                     "phase": "Running", "deleting": False,
                     "conditions": {"Ready": {"status": "False" if blind and j == 0 and k > 200 else "True",
                                              "t": t0 - 260 if j == 0 else t0 + 150}}} for j in range(n)]
            fp.write(json.dumps({"ts": t, "pods": pods}) + "\n")
            if auto:
                unav = blind and k > 170
                cm = [] if unav else [{"type": "Pods", "pods": {"metric": {"name": "x"}, "current": {"averageValue": "60" if k > 125 else "10"}}}]
                fh.write(json.dumps({"ts": t, "hpas": [{"name": "h", "target": SVC, "current_metrics": cm,
                                                        "conditions": {"ScalingActive": {"status": "False" if unav else "True",
                                                                                         "reason": "FailedGetPodsMetric" if unav else "ValidMetricFound"}}}]}) + "\n")
            else:
                fh.write(json.dumps({"ts": t, "hpas": []}) + "\n")
    pods = [f"p{j}" for j in range(pods_after)]
    (d / "prom_k2_received.json").write_text(json.dumps(_series(pods, lambda p, t: 35.0, t0)))
    (d / "prom_k2_served.json").write_text(json.dumps(_series(pods, lambda p, t: 2.0 if blind else 35.0, t0)))
    (d / "prom_up_services.json").write_text(json.dumps(_series(pods, lambda p, t: 0.0 if blind and t > t0 + 180 else 1.0, t0)))
    return d


def build_campaign(root: Path, effects=MAIN, n_full=10, n_h3=7, n_lp2=3):
    rng = random.Random(11)
    blk = 0
    for btype, count in (("full", n_full), ("h3", n_h3), ("lp2", n_lp2)):
        for _ in range(count):
            blk += 1
            shift = rng.gauss(0, 0.002)
            configs = list(L.TOPIK_A_BLOCKS[btype]) + ([L.TOPIK_A_SERVED_OFF] if btype == "full" and blk in (2, 5, 9) else [])
            for pos, c in enumerate(configs, start=1):
                p = min(max(effects[c] + shift + rng.gauss(0, 0.002), 0.0), 1.0)
                write_ta_run(root, {"run_id": f"t-b{blk:02d}-p{pos}-{c}", "block": blk, "position": pos, "service": SVC,
                                    "config": c, "pattern": "spike", "block_type": btype,
                                    "full_number": blk if btype == "full" else None, "session": "T", "attempt": 1,
                                    "delay_s": 1.0}, p, rng, blind=c in ("laju-mati", "dilayani-mati"))
    (root / "k2-config.json").write_text(json.dumps({"design": "topik-a", "data_label": "UJI SINTETIS TOPIK A", "slo_ms": 1000,
                                                     "r": 2.1, "saturation_ratio": 0.96, "services": {SVC: dict(SC)}}))


def test_run_outcomes_mechanism_outputs():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        rng = random.Random(2)
        cfg = {"slo_ms": 1000, "services": {SVC: dict(SC)}}
        base = {"block": 1, "service": SVC, "pattern": "spike", "block_type": "full", "session": "T", "attempt": 1}
        ok = TA.run_outcomes(write_ta_run(root, dict(base, run_id="a", position=1, config="laju-hidup"), 0.1, rng), 1000, cfg)
        assert ok["N_perlu"] == 3 and not ok["t_cukup_ready_censored"] and 25 <= ok["t_cukup_ready_s"] <= 40
        assert not ok["t_cukup_sehat_censored"] and ok["unavailable_fraction"] == 0 and ok["up0_fraction"] == 0
        assert ok["t_first_ratio_over_1_1_s"] is not None and ok["first_pod_age_at_onset_s"] == 390
        # MF-1 / MF-3: parameters in force (from the config when the metadata has no params) and the R59 plateau.
        assert ok["l_star_run"] == 40.0 and ok["t_cpu_m_run"] == 200 and ok["served_per_pod_r59"] == 35.0
        assert ok["cpu_ready_per_pod_r59"] is None                 # no H2p export in this synthetic run
        blind = TA.run_outcomes(write_ta_run(root, dict(base, run_id="b", position=2, config="laju-mati"), 0.99, rng, blind=True), 1000, cfg)
        assert blind["t_cukup_ready_censored"] and blind["t_cukup_sehat_s"] == 420
        assert blind["unavailable_fraction"] > 0.7 and blind["blind_fraction"] > 0.7 and blind["t_first_unavailable_s"] <= 60
        assert blind["up0_fraction"] > 0.8 and blind["notready_pod_s"] > 300 and blind["ready_transitions"] >= 1
        b1 = TA.run_outcomes(write_ta_run(root, dict(base, run_id="c", position=3, config="b1-mati"), 0.99, rng), 1000, cfg)
        assert b1["unavailable_fraction"] is None and b1["hpa_snapshots_load"] == 0
        assert abs(ok["fraction_bad"] - (ok["fraction_failed"] + ok["fraction_slow"])) < 1e-12
        assert abs(ok["error_rate"] - (ok["fraction_shed"] + ok["fraction_failed_other"])) < 1e-12


def test_report_end_to_end_on_a_synthetic_campaign():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        build_campaign(root)

        class Args:
            dir = str(root)
        A.report_cmd(Args)
        res = json.loads((root / "analysis" / "results.json").read_text(encoding="utf-8"))
        assert res["design"] == "topik-a"
        lv = res["inference"]["levels"]["delta"]
        assert lv["RM1"]["H1_verdict"] == "didukung" and lv["RM2"]["label"] == "laju unggul secara praktis"
        assert lv["RM4"]["level"] == "didukung (bermakna)"
        # MF-3: the campaign's B1-hidup blocks (35 / (1.1 x 40) = 0.80 < 1) decide the row, not the config ratio.
        assert lv["RM4"]["saturation_ratio_source"].startswith("kampanye") and lv["RM4"]["regime"] == "<1"
        assert abs(lv["RM4"]["saturation_ratio"] - 35.0 / 44.0) < 1e-9
        tables = (root / "analysis" / "tables.md").read_text(encoding="utf-8")
        assert "Kalibrasi CPU per sesi (MF-1)" in tables and "HL H3 per sesi" in tables and "Syarat tafsir (MF-1)" in tables
        for title in ("Tabel 23.6", "Tabel 23.7", "Tabel 23.5.5", "Tabel 23.5.6 A", "Tabel 23.5.6 B", "UJI SINTETIS TOPIK A",
                      "Kalimat simpulan"):
            assert title in tables, title
        assert TA.SENT_RM1_H1[("didukung", "tidak terbukti")] in tables


# ── Ladder calibration (§23.8) ────────────────────────────────────────────────

def write_ladder(root, name, k, rates, start, metrics="service", fail=None):
    """Synthetic ladder: per rate 1 min of requests; collapse/latency follow `fail(rate)` -> (p_bad_status, slow_ms)."""
    d = root / "ladders" / name
    d.mkdir(parents=True)
    rng = random.Random(len(name))
    lines, log, t = [], [], start
    for i, rate in enumerate(rates):
        sname = f"step{i + 1:02d}_{str(rate).replace('.', 'p')}rps"
        log.append(f"SCENARIO_START name={sname} start_ms={int(t * 1000)}")
        p_fail, ms_ok = fail(rate) if fail else (0.0, 300.0)
        n = int(rate * 60)
        for j in range(n):
            s = t + j / rate
            failed = rng.random() < p_fail
            ms = 5000.0 if failed else ms_ok * (0.8 + 0.4 * rng.random())
            status = (503 if k else 0) if failed else 200
            lines.append(json.dumps({"type": "Point", "metric": "req_e2e_duration",
                                     "data": {"time": _iso(s + ms / 1000), "value": ms, "tags": {"status": str(status), "scenario": sname}}}))
        t += 90
    (d / "k6-results.json.gz").write_bytes(gzip.compress(("\n".join(lines) + "\n").encode()))
    (d / "k6-console.log").write_text("\n".join(log) + "\n")
    (d / "metadata.json").write_text(json.dumps({"service": SVC, "replicas": 1, "cpu_limit": "500m", "max_inflight": k,
                                                 "step": "1m", "start": start, "metrics_mode": metrics}))
    steps = []
    for rate in rates:
        p_fail, ms_ok = fail(rate) if fail else (0.0, 300.0)
        steps.append({"rate": float(rate), "goodput_rps": rate * (1 - p_fail), "cpu_cores_total": min(0.5, 0.005 * rate),
                      "blind": False, "received_recorded_rps": float(rate), "k6_rps_same_window": float(rate),
                      "up_min": 1.0, "ready_min": 1.0, "accept_queue_max": None})
    return {"meta": {"service": SVC, "replicas": 1, "cpu_limit": "500m", "max_inflight": k, "start": start,
                     "metrics_mode": metrics}, "steps": steps}


def test_calibrate_rules_on_synthetic_ladders():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        cfg = {"design": "topik-a", "slo_ms": 1000, "f": 0.8, "cpu_limit": "500m", "power_reps": 20000}
        # Round 1 (K = 0): fine up to 50, slow at 55, collapsed (all fail) from 60.
        r1 = lambda rate: (0.0, 300.0) if rate <= 50 else ((0.0, 1500.0) if rate < 60 else (1.0, 0.0))  # noqa: E731
        lad = {"a_r1": write_ladder(root, "a_r1", 0, [10, 20, 40, 50, 55, 60, 105], T0, fail=r1)}
        (root / "analysis").mkdir()
        (root / "analysis" / "ladders.json").write_text(json.dumps(lad))
        out = TA.calibrate(root, cfg)
        assert out["round1"]["C1"] == 50 and out["next_K"] == 50
        # Round 2 at K = 50: C stays 50 (pooled over 3 replicates near C), plateau 43 req/s with shedding, no collapse
        # up to 6 x C (censored), one replicate of 55 fails -> pooled decides.
        def r2(rate):
            if rate <= 50:
                return (0.0, 300.0)
            return (1 - 43.0 / rate, 1100.0)
        rates2 = [10, 20, 30, 40, 40, 40, 45, 45, 45, 50, 50, 50, 55, 55, 55, 60, 60, 60, 75, 100, 105, 125, 150, 200, 300]
        lad["b_r2"] = write_ladder(root, "b_r2", 50, rates2, T0 + 5000, fail=r2)
        lad["c_r1b"] = write_ladder(root, "c_r1b", 0, [75, 105], T0 + 9000, metrics="thread", fail=r1)
        (root / "analysis" / "ladders.json").write_text(json.dumps(lad))
        out = TA.calibrate(root, cfg)
        assert out["K_status"]["converged"] and out["K_final"] == 50 and out["C_SLO"] == 50
        assert abs(out["plateau_P"] - 43.0) < 0.5 and abs(out["collapse_threshold"] - 21.5) < 0.3
        assert out["lambda_buta_mati"] == 60 and out["lambda_runtuh_hidup"] is None
        assert out["lambda_runtuh_hidup_censored_at"] == 300 and out["L_star"] == 40.0
        assert out["T_CPU_m"] == 200 and out["lambda0"] == 10.0
        assert abs(out["saturation_ratio"]["0.8"]["ratio"] - 43.0 / 44.0) < 0.02
        assert out["K_accepted_R11"] and out["K_acceptance"]["shed_pct_at_C_SLO"] == 0.0
        # Transients are still missing: lambda_p = 2.1 x C cannot be confirmed yet (R03).
        c0 = out["lambda_p_candidates"][0]
        assert c0["lambda_p"] == 105.0 and c0["margin_1.25_ok"] and c0["transient_b1_mati_collapses"] is None
        assert out["r"] is None and "guard" in out
        assert len(out["round1b_laju_mati_t"]) == 1


def test_c_slo_pooled_sample_rule():
    pooled = {40.0: {"p95_ms": 900.0, "error_pct": 0.0}, 45.0: {"p95_ms": 990.0, "error_pct": 0.9},
              50.0: {"p95_ms": 1010.0, "error_pct": 0.0}, 55.0: {"p95_ms": 950.0, "error_pct": 0.0}}
    assert TA.c_slo_pooled(pooled, 1000) == 45.0
    pooled[45.0]["error_pct"] = 1.2
    assert TA.c_slo_pooled(pooled, 1000) == 40.0
    p, g = TA.plateau([{"rate": r_, "goodput_rps": gp} for r_, gp in ((60, 44), (80, 43), (105, 42), (140, 1))], 60, 140)
    assert p == 43.0 and len(g) == 4


def test_counter_reader_of_the_received_check():
    """k2_checks.counter_at: last scraped value <= t summed over pods; a pod series that does not exist yet counts 0
    (labelled client counters appear after their first increment); an empty export is None."""
    import k2_checks as C
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "prom_served_counter.json"
        p.write_text(json.dumps({"data": {"result": [
            {"metric": {"pod": "a"}, "values": [[100, "0"], [115, "40"], [130, "70"]]},
            {"metric": {"pod": "b"}, "values": [[125, "5"], [140, "9"]]}]}}))
        assert C.counter_at(p, 99) == 0.0          # nothing scraped yet: 0, not None
        assert C.counter_at(p, 120) == 40.0        # pod b does not exist yet
        assert C.counter_at(p, 135) == 75.0 and C.counter_at(p, 1e12) == 79.0
        p.write_text(json.dumps({"data": {"result": []}}))
        assert C.counter_at(p, 120) is None
        assert C.counter_at(Path(tmp) / "missing.json", 120) is None


def test_fresh_check_hpa_never_scales_and_is_cleaned_up():
    """Cek 17 (2026-10-30): one HPA, min 1 / max 2, CPU target 1000 % of the request (the limit allows 200 %) and a
    received-rate target far above one pod; its name is one the runner deletes before every ladder, check and run."""
    text = L.render(L.TEMPLATES / "fresh-check.yaml", SERVICE=SVC)
    assert f"name: {SVC}-fresh" in text and "minReplicas: 1" in text and "maxReplicas: 2" in text
    assert "averageUtilization: 1000" in text and 1000 > 100 * 500 / 250
    assert 'averageValue: "1000"' in text and 1000 > 10 * SC["c_slo"]
    assert text.count("- type:") == 2
    assert ("hpa", f"{SVC}-fresh") in R.autoscaler_objects(SVC, "topik-a")
    assert all(not n.endswith("-fresh") for _, n in R.autoscaler_objects(SVC, "k2"))


def test_cpu_quantities_of_the_metrics_api():
    import k2_checks as C
    assert abs(C.cpu_cores("12345678n") - 0.012345678) < 1e-12
    assert C.cpu_cores("1500u") == 0.0015 and C.cpu_cores("250m") == 0.25 and C.cpu_cores("2") == 2.0


def test_step_edges_found_in_the_k6_data():
    import k2_checks as C
    starts, t = [], T0
    for rate in (5.0, 30.0, 5.0, 30.0):
        starts += [t + k / rate for k in range(int(150 * rate))]
        t += 150.0
    edges = C.step_edges({"start": starts}, 5.0, 30.0)
    assert [d for _, d in edges] == ["up", "down", "up"]
    assert all(abs((e - T0) - x) <= 5.0 for (e, _), x in zip(edges, (150.0, 300.0, 450.0)))


def test_fresh_summary_cadence_and_lags():
    """Synthetic polls every 5 s: the HPA CPU value is refreshed every 15 s from the level 30 s earlier (plus a small
    alternating offset so every refresh is a change); the Metrics API timestamp moves every 15 s. Expected: change
    interval 15 s, lag to half-way 30 s on every edge, Metrics API interval 15 s and its window."""
    import k2_checks as C

    def level(x):
        return 0.12 if (150 <= x < 300 or x >= 450) else 0.02

    def iso(x):
        return datetime.fromtimestamp(T0 + x, tz=timezone.utc).isoformat().replace("+00:00", "Z")
    rows = []
    for t in range(0, 600, 5):
        b = (t - 30) // 15 * 15
        v = level(b) + 0.001 * ((b // 15) % 2)
        rows.append({"ts": T0 + t, "current": {"resource": v, "received": 10.0 * v},
                     "metrics_api": [{"pod": "p", "timestamp": iso(t // 15 * 15), "window": "15s", "cpu": v}]})
    edges = [(T0 + 150.0, "up"), (T0 + 300.0, "down"), (T0 + 450.0, "up")]
    out = C.fresh_summary(rows, edges)
    assert out["resource"]["change_interval_s"]["median"] == 15.0
    assert [e["lag_half_s"] for e in out["resource"]["edges"]] == [30.0, 30.0, 30.0]
    assert [e["edge"] for e in out["received"]["edges"]] == ["up", "down", "up"]
    assert out["metrics_api_timestamp"]["interval_s"]["median"] == 15.0
    assert out["metrics_api_window_s"]["median"] == 15.0 and out["metrics_api_window_s"]["n"] == len(rows)


def test_behavior_findings_of_cek_6():
    import k2_checks as C
    objs = [{"metadata": {"name": "a"}, "spec": {"minReplicas": 1}},
            {"metadata": {"name": "b"}, "spec": {"behavior": {"scaleUp": {"stabilizationWindowSeconds": 0}}}},
            {"metadata": {"name": "c"}, "spec": {"behavior": {"scaleDown": {"tolerance": "0.05"}}}}]
    assert C.behavior_findings(objs) == {"a": {"behavior": False, "tolerance": False},
                                         "b": {"behavior": True, "tolerance": False},
                                         "c": {"behavior": True, "tolerance": True}}
    assert [L.autoscaler_template(c) for c in C.BEHAVIOR_CONFIGS] == ["cpu", "h2p", "h3-received", "h3-served"]


def test_cadvisor_scrape_ignores_the_kubelet_timestamps():
    """F-P1 (Part 24 §24.22.5, owner 2026-11-01): the cAdvisor job scrapes with honor_timestamps false, so the H2p and
    all-pods CPU series do not depend on the evaluation phase of their rule group."""
    text = (L.K2_DIR / "helm" / "prometheus-values.yaml").read_text(encoding="utf-8")
    job = text[text.index("  kubernetes-cadvisor:"):text.index("  kube-state-metrics:\n    static_configs")]
    assert "\n    honor_timestamps: false\n" in job
    assert "metrics_path: /metrics/cadvisor" in job


def test_sr9_h3_mechanism_and_sr18_covariate_keys():
    """Gate 5 (2026-11-01): SR-9 Delta_trigger / Delta_eval per block and the SR-18 lambda0 covariate per run."""
    blks = {1: {"type": "full", "configs": {"cpu-hidup": {"t_first_ratio_over_1_1_s": 48.0},
                                            "laju-hidup": {"t_first_ratio_over_1_1_s": 57.0},
                                            "b1-hidup": {"delta_eval_n": 1}}},
            2: {"type": "full", "configs": {"cpu-hidup": {"t_first_ratio_over_1_1_s": 49.0},
                                            "laju-hidup": {"t_first_ratio_over_1_1_s": 50.0},
                                            "b1-hidup": {"delta_eval_n": 0}}}}
    m = TA.h3_mechanism(blks)
    assert m["delta_trigger_s"] == [-9.0, -1.0] and m["delta_trigger_median_s"] == -5.0
    assert m["delta_eval_median"] == 0.5 and m["share_delta_eval_ge_1"] == 0.5
    assert "Mekanisme H3′ (SR-9" in TA.h3_mechanism_line(blks)
    assert TA.h3_mechanism({})["delta_eval_median"] is None
