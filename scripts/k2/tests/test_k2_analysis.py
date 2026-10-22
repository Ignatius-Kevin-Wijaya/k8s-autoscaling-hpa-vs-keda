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
