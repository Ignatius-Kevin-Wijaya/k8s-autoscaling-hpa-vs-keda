"""End-to-end test of scripts/k2/k2_analysis.py on a synthetic campaign with known effects (b = 10).

Shipping spike: H2p is worse than H3 by 0.05 (> delta_min) -> confirmatory level "didukung (bermakna)".
Auth spike: H2p = H3 -> S interval inside +-delta_min -> "kompetitif". E = K1 - H3 = 0 everywhere.
"""

import gzip
import json
import random
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import k2_analysis as A  # noqa: E402

T0 = 1_800_000_000.0
BASE = {"b1": 0.40, "b2": 0.02, "h2p": 0.10, "h3": 0.05, "k1": 0.05}


def _iso(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f") + "Z"


def write_run(root: Path, run, frac_bad, rng):
    d = root / "runs" / run["run_id"]
    d.mkdir(parents=True)
    t0 = T0 + 3600 * run["block"] + 900 * run["position"]
    lines = []
    for i in range(3000):
        start = t0 + 120 + i * 0.14
        bad = rng.random() < frac_bad
        ms = 1500.0 if bad else 200.0
        lines.append(json.dumps({"type": "Point", "metric": "req_e2e_duration",
                                 "data": {"time": _iso(start + ms / 1000), "value": ms,
                                          "tags": {"status": "200", "scenario": "openloop_spike"}}}))
    (d / "k6-results.json.gz").write_bytes(gzip.compress(("\n".join(lines) + "\n").encode()))
    (d / "k6-output.log").write_text(f"SCENARIO_START name=openloop_spike start_ms={int(t0 * 1000)}\n")
    (d / "metadata.json").write_text(json.dumps({"run": run, "pods_at_start": [], "hpa_created": [t0 + 20]}))
    (d / "dq.json").write_text(json.dumps({"pass": True, "failed": []}))
    with open(d / "pod-timeline.jsonl", "w") as fh:
        for k in range(0, 720, 5):
            n = 1 if k < 130 or run["config"] in ("b1",) else 3
            if run["config"] == "b2":
                n = 3
            fh.write(json.dumps({"ts": t0 + k, "pods": [{"name": f"p{j}", "uid": f"u{j}", "app": run["service"],
                                                          "created": t0 + (0 if j == 0 else 130), "deleting": False,
                                                          "conditions": {"Ready": {"status": "True", "t": t0 + 140}}}
                                                         for j in range(n)]}) + "\n")


def build_campaign(root: Path, b=10):
    rng = random.Random(7)
    for block in range(1, b + 1):
        for service in ("shipping-rate-service", "auth-service"):
            for pattern in ("spike", "gradual"):
                shift = rng.gauss(0, 0.01)
                for pos, cfg in enumerate(["b1", "b2", "h2p", "h3", "k1"], start=1):
                    effect = BASE[cfg]
                    if service == "auth-service" and cfg == "h2p":
                        effect = BASE["h3"]
                    p = min(max(effect + shift + rng.gauss(0, 0.005), 0.0), 1.0)
                    rid = f"t-b{block:02d}-{service[:4]}-{pattern}-{cfg}"
                    write_run(root, {"run_id": rid, "block": block, "position": pos, "service": service,
                                     "config": cfg, "pattern": pattern, "session": "T", "attempt": 1,
                                     "delay_s": 1.0}, p, rng)
    (root / "k2-config.json").write_text(json.dumps({"data_label": "UJI SINTETIS", "slo_ms": 1000, "r": 3.0}))


def test_report_on_synthetic_campaign():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        build_campaign(root)

        class Args:
            dir = str(root)
        A.report_cmd(Args)
        res = json.loads((root / "analysis" / "results.json").read_text(encoding="utf-8"))
        prim = res["inference"]["primary_spike"]
        ship = prim["shipping-rate-service"]
        assert ship["n_S"] == 10
        assert ship["levels"]["delta_min"] == "didukung (bermakna)", ship["levels"]
        assert 0.04 < ship["HL_S"]["estimate"] < 0.06
        assert prim["auth-service"]["auth_reading"]["delta_min"] == "kompetitif", prim["auth-service"]["HL_S"]
        assert prim["H1_verdict"]["delta_min"] == "didukung"
        assert prim["shipping-rate-service"]["H2_reading"] == "sinyal > mekanisme"
        assert prim["H2_verdict"] == "didukung"
        sec = res["inference"]["secondary_gradual"]["shipping-rate-service"]
        assert sec["test"]["name"].startswith("uji tanda")
        tables = (root / "analysis" / "tables.md").read_text(encoding="utf-8")
        for title in ("Tabel 4.1", "Tabel 4.3", "Tabel 4.5", "Tabel 4.6", "Tabel 4.7", "Tabel 4.9", "Tabel 4.10"):
            assert title in tables
        assert "UJI SINTETIS" in tables
        figs = sorted(p.name for p in (root / "analysis" / "figures").glob("*.png"))
        assert "gambar-4-1-fraksi-buruk.png" in figs and "gambar-4-2-kontras-s-e.png" in figs
        assert any(f.startswith("gambar-4-3-replika") for f in figs)


def test_percentile_with_failures_is_inf_not_nan():
    import math
    assert A.pctl([1.0] * 90 + [float("inf")] * 10, 95) == float("inf")
    assert A.pctl([1.0] * 99 + [float("inf")], 95) == 1.0
    assert not math.isnan(A.pctl([float("inf")] * 3, 50))


def _step(rate, p95=200.0, err=0.0, goodput=None, cpu=None, blind=False, shed=0.0):
    return {"rate": rate, "p95_ms": p95, "error_pct": err, "goodput_rps": rate if goodput is None else goodput,
            "cpu_cores_total": rate * 0.005 if cpu is None else cpu, "shed_recorded_rps": shed, "blind": blind,
            "throttled_ratio": 0.0, "arrived_recorded_rps": rate, "fraction_bad": 0.01}


def test_c_slo_all_replicates_and_lower_steps_must_pass():
    # M-4: 9 passes twice and fails once -> 9 fails; 10 passes but 9 failed -> C_SLO = 8.
    steps = [_step(8), _step(8), _step(8), _step(9), _step(9, p95=1200.0), _step(9), _step(10)]
    assert A.c_slo_rule(steps, 1000.0) == 8
    assert A.c_slo_rule([_step(4, p95=1500.0), _step(6)], 1000.0) is None
    d = A.derive([_step(r) for r in (2, 4, 6, 8, 8, 8, 8.5, 8.5, 8.5)] + [_step(8.5, p95=1500.0)], 1000.0)
    assert d["C_SLO"] == 8 and d["replicates"][8.5] == 4 and d["replicates_near_C_ok"]
    # The next step must lie within 10% of C_SLO ("langkah rapat").
    assert not A.derive([_step(r) for r in (2, 4, 6, 8, 8, 8, 9, 9, 9)] + [_step(9, p95=1500.0)], 1000.0)["replicates_near_C_ok"]
    assert not A.derive([_step(r) for r in (2, 4, 6, 8, 10)] + [_step(12, p95=1500.0)], 1000.0)["replicates_near_C_ok"]


def test_lambda_runtuh_includes_goodput_collapse():
    # K-1 (b): goodput below C_SLO above C_SLO counts even when nothing goes blind.
    steps = [_step(r) for r in (2, 4, 6, 8)] + [_step(12, p95=3000.0, goodput=9), _step(16, p95=5000.0, goodput=1.0),
                                                _step(24, p95=5000.0, goodput=0.0, blind=True)]
    d = A.derive(steps, 1000.0)
    assert d["C_SLO"] == 8 and d["goodput_collapse_first_step"] == 16 and d["lambda_collapse_first_step"] == 24


def _ladder(service, k, start, session, rates, **kw):
    return {"meta": {"service": service, "replicas": 1, "cpu_limit": "500m", "max_inflight": k, "slots": None,
                     "start": start, "session": session},
            "steps": [_step(r, **kw) for r in rates]}


def test_k_rounds_and_k_final_guard():
    cfg = {"slo_ms": 1000, "f": 0.8, "cpu_limit": "500m"}
    # Round 1 at K = 22 gives C = 8 -> K implied 8 != 22: next round needed, nothing derived (M-4 guard).
    lad = {"a": _ladder("auth-service", 22, 1, "L1", [2, 4, 6, 8, 8, 8, 9, 9, 9, 12])}
    lad["a"]["steps"][-4]["p95_ms"] = 1500.0   # one 9 fails
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "analysis").mkdir()
        (root / "analysis" / "ladders.json").write_text(json.dumps(lad))
        out = A.calibrate(root, cfg)
        e = out["services"]["auth-service"]
        assert e["K_status"]["next_K"] == 8 and e["K_status"]["K_final"] is None and "guard" in e
        assert out["r"] is None
        # Round 2 at K = 8 confirms C = 8 (fixed point); the collapse is reached -> r and lambda_p derived.
        lad["b"] = _ladder("auth-service", 8, 2, "L1", [2, 4, 6, 8, 8, 8, 9, 9, 9])
        lad["b"]["steps"][-1]["p95_ms"] = 1500.0
        lad["b"]["steps"] += [_step(20, p95=5000.0, goodput=2.0)]
        lad["c"] = _ladder("shipping-rate-service", 25, 3, "L1", [5, 10, 20, 25, 25, 25, 27, 27, 27])
        lad["c"]["steps"][-1]["p95_ms"] = 1500.0
        lad["c"]["steps"] += [_step(150, p95=5000.0, goodput=26.0)]       # 6 x C reached, no collapse
        (root / "analysis" / "ladders.json").write_text(json.dumps(lad))
        out = A.calibrate(root, cfg)
        ea, es = out["services"]["auth-service"], out["services"]["shipping-rate-service"]
        assert ea["K_final"] == 8 and ea["lambda_runtuh"] == 20 and ea["lambda_runtuh_parts"]["runtuh_goodput"] == 20
        assert es["lambda_runtuh_censored"] and es["lambda_runtuh_valid"]
        assert out["r"] == A.r_rule([20 / 8, 150 / 25])
        assert ea["lambda_p"] == round(out["r"] * 8, 1) and ea["cpu1_at_peak_cores"] is not None
        assert "informativity_replay" in ea
        # m-6: a censored collapse below 6 x C blocks r.
        lad["c"]["steps"] = [s for s in lad["c"]["steps"] if s["rate"] < 100]
        (root / "analysis" / "ladders.json").write_text(json.dumps(lad))
        out = A.calibrate(root, cfg)
        assert out["r"] is None and "shipping-rate-service" in out["r_blocked_by"]


def test_pilot_rules_auth_pattern_and_interrupted_blocks():
    cells = {("auth-service", "spike", "P:1"): {"b2": {"fraction_bad": 0.95}, "h3": {"fraction_bad": 0.2}},
             ("shipping-rate-service", "spike", "P:2"): {"b2": {"fraction_bad": 0.02}}}
    assert A.pilot_rules(cells, {})["auth_reading_pattern"] == "gradual"
    cells[("auth-service", "spike", "P:1")]["b2"]["fraction_bad"] = 0.05
    assert A.pilot_rules(cells, {})["auth_reading_pattern"] == "spike"
    rows = [{"service": "auth-service", "pattern": "spike", "config": "h3", "block": 1, "session": "S1", "attempt": 1,
             "dq_pass": True}, {"service": "auth-service", "pattern": "spike", "config": "h3", "block": 2,
                                "session": "S1", "attempt": 1, "dq_pass": True}]
    cells = A.final_cells(rows, exclude={"S1:1"})
    assert list(cells) == [("auth-service", "spike", "S1:2")]


def test_plan_carries_interrupted_block_whole():
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    import k2_runner as Rn

    class S:
        delay_max = 15.0
    carry = [{"session": "S1", "block": 3, "service": "auth-service", "pattern": "spike"}]
    plan = Rn.make_plan(S(), ["shipping-rate-service:spike"], 1, "S2", 5, carry)
    reps = [b for b in plan["blocks"] if b["repeats_interrupted"] == "S1:3"]
    assert len(plan["blocks"]) == 2 and len(reps) == 1 and len(reps[0]["runs"]) == 5
    assert all(r["session"] == "S2" for r in reps[0]["runs"])
