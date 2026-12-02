#!/usr/bin/env python3
"""
Thesis BAB 4-5 numbers for topik A (campaign session S1): tables, per-block data and derived numbers.

Inputs (read only): experiment-results-topik-a/kampanye-S1/analysis/results.json, the frozen analysis output, and, for one
exploratory check, the raw k6 and Prometheus files of each run. Nothing here changes a verdict or a frozen rule. Everything
under "eksploratori" is labelled exploratory with the date of the check and is outside the pre-registered analysis.

Number format follows the thesis (Indonesian): decimal comma, thousands dot, true minus sign.

Run with the bundled interpreter:
  PYTHONUTF8=1 tools/python312/python.exe scripts/thesis_topik_a_outputs.py --out <dir>
"""

import argparse
import datetime as dt
import json
import math
import statistics as st
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts" / "k2"))
import k2_raw  # noqa: E402
import k2_stats  # noqa: E402
from scipy import stats as sps  # noqa: E402

CAMPAIGN = REPO / "experiment-results-topik-a" / "kampanye-S1"
CONFIGS = ["b1-mati", "cpu-mati", "laju-mati", "laju-mati-t", "b1-hidup", "cpu-hidup", "laju-hidup", "dilayani-hidup",
           "dilayani-mati"]
LABEL = {"b1-mati": "B1-mati", "cpu-mati": "CPU-mati", "laju-mati": "laju-mati", "laju-mati-t": "laju-mati-T",
         "b1-hidup": "B1-hidup", "cpu-hidup": "CPU-hidup", "laju-hidup": "laju-hidup",
         "dilayani-hidup": "dilayani-hidup", "dilayani-mati": "dilayani-mati"}
CONTRASTS = {"S1a": ("b1-hidup", "laju-hidup"), "S1b": ("b1-mati", "laju-mati"), "S5": ("laju-mati", "laju-mati-t"),
             "S2": ("laju-mati", "cpu-mati"), "S3": ("cpu-hidup", "laju-hidup"), "S4a": ("dilayani-hidup", "laju-hidup")}
EXPLORATORY_DATE = "2026-11-04"


def idn(x, nd=4):
    """Indonesian number: 1234.5 -> 1.234,5; -0.1 -> −0,1."""
    if x is None:
        return "—"
    if isinstance(x, bool):
        return "ya" if x else "tidak"
    if isinstance(x, float) and math.isinf(x):
        return "tak hingga"
    s = f"{abs(x):,.{nd}f}".replace(",", "#").replace(".", ",").replace("#", ".")
    return ("−" if x < 0 and float(f"{abs(x):.{nd}f}") != 0 else "") + s


def summary(values, nd=4):
    v = [x for x in values if x is not None and not (isinstance(x, float) and math.isinf(x))]
    if not v:
        return {"n": 0, "median": None, "min": None, "max": None, "text": "—"}
    m, lo, hi = float(st.median(v)), float(min(v)), float(max(v))
    return {"n": len(v), "median": m, "min": lo, "max": hi, "text": f"{idn(m, nd)} [{idn(lo, nd)}–{idn(hi, nd)}]"}


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return out


def by_block(runs):
    blocks = {}
    for r in runs:
        blocks.setdefault(r["block"], {})[r["config"]] = r
    return blocks


def contrast_diffs(blocks, name, key="fraction_bad"):
    a, b = CONTRASTS[name]
    out = []
    for no in sorted(blocks):
        c = blocks[no]
        if a in c and b in c and c[a].get(key) is not None and c[b].get(key) is not None:
            out.append((no, c[a].get("full_number"), c[a][key] - c[b][key]))
    return out


def outcomes(runs):
    """Primary and secondary outcomes per configuration. Blocks of type full and H3 together, as Tabel 23.5.5 does."""
    res = {}
    keys = {"fraction_bad": 4, "fraction_shed": 4, "fraction_failed_other": 4, "fraction_slow": 4, "error_rate": 4,
            "goodput_rps": 2, "o1_s": 0, "replica_s": 0, "cpu_s": 1, "ready_pods_max": 0, "t_cukup_ready_s": 1,
            "t_cukup_sehat_s": 1, "notready_pod_s": 0, "unavailable_fraction": 3, "blind_fraction": 3, "up0_fraction": 3,
            "metric_to_k6_per_pod_median": 3, "t_first_ratio_over_1_1_s": 1, "p50_ms": 0, "ready_transitions": 0,
            "t_first_new_pod_s": 1, "t_first_ready_s": 1}
    for c in CONFIGS:
        rs = [r for r in runs if r["config"] == c]
        d = {"n": len(rs), "ready_censored": sum(1 for r in rs if r.get("t_cukup_ready_censored")),
             "sehat_censored": sum(1 for r in rs if r.get("t_cukup_sehat_censored"))}
        for k, nd in keys.items():
            d[k] = summary([r.get(k) for r in rs], nd)
        res[c] = d
    return res


def per_type(runs):
    res = {}
    for t in ("full", "h3"):
        res[t] = {c: summary([r["fraction_bad"] for r in runs if r["config"] == c and r["block_type"] == t])
                  for c in CONFIGS if any(r["config"] == c and r["block_type"] == t for r in runs)}
    return res


def confirmatory(inf):
    lv = inf["levels"]
    d, half, dbl = lv["delta"], lv["half"], lv["double"]
    r1 = d["RM1"]
    return {"delta": d["delta"], "margin": d["margin"], "RM1": r1, "RM2": d["RM2"], "RM4": d["RM4"],
            "klaim_gabungan": d["klaim_gabungan"], "half": {k: half[k] for k in ("RM1", "RM2", "RM4") if k in half},
            "double": {k: dbl[k] for k in ("RM1", "RM2", "RM4") if k in dbl}}


def fidelity(runs):
    keys = {"sent": 0, "k6_rate_rps": 2, "k6_cpu_max": 3, "k6_throttle_max": 3, "steal_max": 4,
            "hpa_metric_update_period_s": 2, "cpu_per_request_lambda0_ms": 2, "deps_cpu_max": 3, "first_pod_age_at_onset_s": 0}
    res = {k: summary([r.get(k) for r in runs], nd) for k, nd in keys.items()}
    res["scale_up_limit_snapshots_total"] = sum(r.get("scale_up_limit_snapshots") or 0 for r in runs)
    res["dq_pass"] = sum(1 for r in runs if r["dq_pass"])
    res["attempt_gt_1"] = sum(1 for r in runs if (r.get("attempt") or 1) > 1)
    res["t_cpu_m"] = sorted({r.get("t_cpu_m_run") for r in runs if r.get("t_cpu_m_run")})
    res["l_star"] = sorted({r.get("l_star_run") for r in runs if r.get("l_star_run")})
    t0 = sorted(r["t0"] for r in runs)
    res["t0_first_utc"] = dt.datetime.fromtimestamp(t0[0], dt.timezone.utc).strftime("%Y-%m-%d %H:%M")
    res["t0_last_utc"] = dt.datetime.fromtimestamp(t0[-1], dt.timezone.utc).strftime("%Y-%m-%d %H:%M")
    return res


def exploratory_slo(blocks, runs, margin_ratio_source):
    """SLO 1500 ms: the same outcome with the other threshold, read by the same HL. No verdict depends on it."""
    res = {"tanggal": EXPLORATORY_DATE, "per_konfigurasi": {}, "kontras": {}}
    for c in CONFIGS:
        res["per_konfigurasi"][c] = summary([r.get("fraction_bad_slo1500") for r in runs if r["config"] == c])
    b1 = res["per_konfigurasi"]["b1-hidup"]["median"]
    res["satu_siklus_slo1500"] = b1 * 15 / 420
    for name in CONTRASTS:
        d = [x[2] for x in contrast_diffs(blocks, name, "fraction_bad_slo1500")]
        hl = k2_stats.hodges_lehmann(d)
        res["kontras"][name] = {"n": len(d), "HL": hl["estimate"], "lower": hl["lower"], "upper": hl["upper"],
                                "positif": sum(1 for x in d if x > 0), "negatif": sum(1 for x in d if x < 0)}
    return res


def exploratory_order(blocks, margin):
    """Order inside H3' pairs: which of CPU-hidup and laju-hidup ran first in the block."""
    first_cpu, first_rate = [], []
    for no in sorted(blocks):
        c = blocks[no]
        if "cpu-hidup" in c and "laju-hidup" in c:
            d = c["cpu-hidup"]["fraction_bad"] - c["laju-hidup"]["fraction_bad"]
            (first_cpu if c["cpu-hidup"]["position"] < c["laju-hidup"]["position"] else first_rate).append(d)
    hl_c, hl_r = k2_stats.hodges_lehmann(first_cpu), k2_stats.hodges_lehmann(first_rate)
    mw = sps.mannwhitneyu(first_cpu, first_rate, alternative="two-sided", method="exact")
    balanced = (hl_c["estimate"] + hl_r["estimate"]) / 2
    return {"tanggal": EXPLORATORY_DATE, "cpu_dulu": {"n": len(first_cpu), "median": st.median(first_cpu), "HL": hl_c["estimate"]},
            "laju_dulu": {"n": len(first_rate), "median": st.median(first_rate), "HL": hl_r["estimate"]},
            "mann_whitney_p_dua_sisi": float(mw.pvalue), "HL_seimbang": balanced, "HL_seimbang_siklus": balanced / margin}


def exploratory_drift(runs):
    res = {"tanggal": EXPLORATORY_DATE, "fraksi_buruk": {}}
    for c in CONFIGS:
        rs = [r for r in runs if r["config"] == c]
        if len(rs) < 5:
            continue
        rho = sps.spearmanr([r["t0"] for r in rs], [r["fraction_bad"] for r in rs])
        res["fraksi_buruk"][c] = {"n": len(rs), "rho": float(rho.statistic), "p": float(rho.pvalue)}
    v = [(r["t0"], r["cpu_per_request_lambda0_ms"]) for r in runs if r.get("cpu_per_request_lambda0_ms") is not None]
    rho = sps.spearmanr([a for a, _ in v], [b for _, b in v])
    res["cpu_per_permintaan"] = {"n": len(v), "rho": float(rho.statistic), "p": float(rho.pvalue)}
    return res


def exploratory_lag1(runs):
    """Serial effect promised in the design: residual = fraction bad minus the median of its configuration; correlation of
    the residuals of consecutive runs in session order. Also the mean of hidup runs split by the state of the previous run."""
    med = {c: st.median(r["fraction_bad"] for r in runs if r["config"] == c) for c in CONFIGS}
    seq = sorted(runs, key=lambda r: r["t0"])
    res = [r["fraction_bad"] - med[r["config"]] for r in seq]
    rho = sps.spearmanr(res[:-1], res[1:])
    pearson = sps.pearsonr(res[:-1], res[1:])
    prev = {}
    for x, y in zip(seq, seq[1:]):
        if y["config"] in ("laju-hidup", "cpu-hidup"):
            prev.setdefault(y["config"], {"sesudah_mati": [], "sesudah_hidup": []})[
                "sesudah_mati" if not x["shedding"] else "sesudah_hidup"].append(y["fraction_bad"])
    return {"tanggal": EXPLORATORY_DATE, "n_pasangan": len(res) - 1, "spearman": float(rho.statistic), "spearman_p": float(rho.pvalue),
            "pearson": float(pearson.statistic), "pearson_p": float(pearson.pvalue),
            "hidup_menurut_run_sebelumnya": {c: {k: {"n": len(v), "median": st.median(v) if v else None} for k, v in d.items()}
                                             for c, d in prev.items()}}


def hpa_peak(run_dir):
    """Highest per-pod reading of the Pods metric in the stored HPA snapshots, in req/s."""
    peak = 0.0
    for line in open(run_dir / "hpa-timeline.jsonl", encoding="utf-8"):
        rec = json.loads(line)
        for h in rec.get("hpas") or []:
            for m in h.get("current_metrics") or []:
                v = ((m.get("pods") or {}).get("current") or {}).get("averageValue")
                if v is None:
                    continue
                v = str(v)
                peak = max(peak, float(v[:-1]) / 1000 if v.endswith("m") else float(v))
    return peak


def failed_metric_time(run_dir, onset):
    """First HPA snapshot after the onset with ScalingActive False and reason FailedGetPodsMetric, in seconds after it."""
    for line in open(run_dir / "hpa-timeline.jsonl", encoding="utf-8"):
        rec = json.loads(line)
        if rec["ts"] < onset:
            continue
        for h in rec.get("hpas") or []:
            c = (h.get("conditions") or {}).get("ScalingActive") or {}
            if c.get("status") == "False" and c.get("reason") == "FailedGetPodsMetric":
                return rec["ts"] - onset
    return None


def blind_detail(runs):
    """Signal loss in each block of the two rate configurations without shedding. Stored values, no test."""
    res = {}
    for c in ("laju-mati", "laju-mati-t"):
        rs = [r for r in runs if r["config"] == c]
        res[c] = {"n": len(rs), "t_first_up0_s": summary([r.get("t_first_up0_s") for r in rs], 1),
                  "t_first_unavailable_s": summary([r.get("t_first_unavailable_s") for r in rs], 1),
                  "t_first_notready_s": summary([r.get("t_first_notready_s") for r in rs], 1),
                  "t_failed_get_metric_s": summary([failed_metric_time(CAMPAIGN / "runs" / r["run_id"], r["t0"] + 120) for r in rs], 1),
                  "puncak_bacaan_req_s": summary([hpa_peak(CAMPAIGN / "runs" / r["run_id"]) for r in rs], 2)}
    return res


def exploratory_raw(runs):
    """One pass over the raw k6 records: status 503 against the shed counter; send rate on the plateau; share of bad
    requests that started after T_cukup-Ready; whether a 10 s bin after T_cukup-Ready + 10 s has p95 above the SLO."""
    rows, plateau, after = {}, [], {}
    for r in runs:
        d = CAMPAIGN / "runs" / r["run_id"]
        raw = k2_raw.load(d)
        k6 = sum(1 for s in raw["status"] if s == 503)
        f = d / "prom_shed_counter.json"
        shed = 0.0
        if f.exists():
            for s in json.load(open(f, encoding="utf-8"))["data"]["result"]:
                v = [float(x[1]) for x in s["values"]]
                shed += sum(max(0.0, b - a) for a, b in zip(v, v[1:]))
        rows[r["run_id"]] = (r["config"], k6, shed)
        t0 = raw["t0"]
        plateau.append(sum(1 for x in raw["start"] if t0 + 130 <= x < t0 + 540) / 410)
        if r["config"] in ("laju-hidup", "dilayani-hidup", "cpu-hidup", "cpu-mati"):
            tt = t0 + 120 + r["t_cukup_ready_s"]
            bad = late = 0
            for x, ms, stt in zip(raw["start"], raw["ms"], raw["status"]):
                if t0 + 120 <= x < t0 + 540 and (not 200 <= stt < 400 or ms > r["_slo"]):
                    bad += 1
                    late += x >= tt
            after.setdefault(r["config"], []).append(late / bad if bad else 0.0)
    diffs = [k - s for _, k, s in rows.values()]
    return {"status503": {"tanggal": EXPLORATORY_DATE, "n_run": len(rows), "selisih_maks_mutlak": max(abs(x) for x in diffs),
                          "total_503_k6": sum(k for _, k, _ in rows.values()), "total_penghitung": sum(s for _, _, s in rows.values())},
            "laju_plato": dict(summary(plateau, 2), tanggal=EXPLORATORY_DATE),
            "buruk_sesudah_cukup": {"tanggal": EXPLORATORY_DATE,
                                    **{c: dict(summary(v, 2), nol=sum(1 for x in v if x == 0)) for c, v in after.items()}}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--skip-raw", action="store_true", help="skip the exploratory check that reads raw k6 files")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    res = json.load(open(CAMPAIGN / "analysis" / "results.json", encoding="utf-8"))
    runs, inf = res["runs"], res["inference"]
    blocks = by_block(runs)
    conf = confirmatory(inf)
    margin, delta = conf["margin"], conf["delta"]

    per_block = {}
    for name in CONTRASTS:
        d = contrast_diffs(blocks, name)
        per_block[name] = {"nilai": d, "positif": sum(1 for x in d if x[2] > 0), "negatif": sum(1 for x in d if x[2] < 0),
                           "n": len(d)}
    derived = {
        "label": res["label"], "delta": delta, "m": margin, "delta_dalam_siklus": delta / margin,
        "per_jenis_blok": per_type(runs), "keluaran": outcomes(runs), "konfirmatori": conf,
        "kontras_per_blok": per_block, "mutu": fidelity(runs),
        "rasio_jenuh_per_blok": inf["levels"]["delta"]["RM4"]["saturation_ratio_per_block"],
        "kalibrasi_cpu": inf["kalibrasi_cpu_per_sesi"], "efek_perlindungan": inf["proteksi_langsung"],
        "dilayani_mati": res["descriptive"]["B_dilayani_mati"],
        "eksploratori": {"slo1500": exploratory_slo(blocks, runs, None), "urutan_h3": exploratory_order(blocks, margin),
                         "drift": exploratory_drift(runs), "lag1": exploratory_lag1(runs)},
    }
    mech = inf["levels"]["delta"]["RM2"].get("mechanism") or {}
    derived["delta_eval"] = {"median": st.median(r["delta_eval_n"] for r in runs if r["config"] == "b1-hidup"),
                             "porsi_ge_1": sum(1 for r in runs if r["config"] == "b1-hidup" and r["delta_eval_n"] >= 1) / 10,
                             "n": 10, "mekanisme_tersimpan": mech}
    derived["kebutaan_per_blok"] = blind_detail(runs)
    derived["hpa_period_cpu_mati"] = summary([r.get("hpa_metric_update_period_s") for r in runs if r["config"] == "cpu-mati"], 4)
    cal = json.load(open(REPO / "experiment-results-topik-a" / "kampanye-S1-r09" / "analysis" / "calibration.json", encoding="utf-8"))
    derived["plato_sesi"] = cal.get("plateau_P")
    derived["cpu_per_permintaan_klaster_sesi"] = cal.get("cpu_per_request_at_C_ms")
    if not a.skip_raw:
        derived["eksploratori"].update(exploratory_raw(runs))
    json.dump(derived, open(out / "derived.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)

    L = ["# Lembar angka BAB 4–5 topik A", "",
         "Dibuat otomatis oleh `scripts/thesis_topik_a_outputs.py` dari `analysis/results.json`. Jangan disalin dari sumber lain.",
         "Median [minimum–maksimum]. n blok penuh 10; CPU-hidup dan laju-hidup 19 (penuh + H3′); dilayani-mati 3.", "",
         f"δ = {idn(delta)}; m = {idn(margin)}; δ / m = {idn(delta / margin, 2)} siklus.", ""]

    L += ["## 1. Fraksi permintaan buruk per konfigurasi", ""]
    L += table(["Konfigurasi", "n", "Blok penuh", "Blok H3′", "Semua blok"],
               [[LABEL[c], derived["keluaran"][c]["n"], derived["per_jenis_blok"]["full"].get(c, {}).get("text", "—"),
                 derived["per_jenis_blok"]["h3"].get(c, {}).get("text", "—"), derived["keluaran"][c]["fraction_bad"]["text"]]
                for c in CONFIGS])

    L += ["", "## 2. Komposisi fraksi buruk (semua blok)", ""]
    L += table(["Konfigurasi", "Ditolak 503", "Gagal lain", "Lambat (> SLO)"],
               [[LABEL[c]] + [derived["keluaran"][c][k]["text"] for k in ("fraction_shed", "fraction_failed_other", "fraction_slow")]
                for c in CONFIGS])

    L += ["", "## 3. Keluaran sekunder dan RM3 (semua blok)", ""]
    L += table(["Konfigurasi", "*Goodput* (req/s)", "O1 (s)", "Replika-detik", "CPU-detik", "Ready maks",
                "T_cukup-Ready (s) [disensor]", "T_cukup-sehat (s) [disensor]"],
               [[LABEL[c], derived["keluaran"][c]["goodput_rps"]["text"], derived["keluaran"][c]["o1_s"]["text"],
                 derived["keluaran"][c]["replica_s"]["text"], derived["keluaran"][c]["cpu_s"]["text"],
                 derived["keluaran"][c]["ready_pods_max"]["text"],
                 f"{derived['keluaran'][c]['t_cukup_ready_s']['text']} [{derived['keluaran'][c]['ready_censored']}]",
                 f"{derived['keluaran'][c]['t_cukup_sehat_s']['text']} [{derived['keluaran'][c]['sehat_censored']}]"]
                for c in CONFIGS])

    L += ["", "## 4. Mekanisme sinyal (semua blok)", ""]
    L += table(["Konfigurasi", "Tak tersedia", "Buta", "`up` = 0", "NotReady (pod-s)", "Rasio metrik/k6", "Pertama > 1,1 × target (s)"],
               [[LABEL[c]] + [derived["keluaran"][c][k]["text"] for k in
                              ("unavailable_fraction", "blind_fraction", "up0_fraction", "notready_pod_s",
                               "metric_to_k6_per_pod_median", "t_first_ratio_over_1_1_s")] for c in CONFIGS])

    r1, r2, r4 = conf["RM1"], conf["RM2"], conf["RM4"]
    bd = derived["kebutaan_per_blok"]
    L += ["", "### 4a. Kehilangan sinyal per blok (detik sesudah lonjakan; nilai tersimpan)", ""]
    L += table(["Konfigurasi", "n", "`up` = 0 pertama", "Tak tersedia pertama", "`FailedGetPodsMetric` pertama", "NotReady pertama", "Puncak bacaan HPA (req/s)"],
               [[LABEL[c], v["n"], v["t_first_up0_s"]["text"], v["t_first_unavailable_s"]["text"], v["t_failed_get_metric_s"]["text"],
                 v["t_first_notready_s"]["text"], v["puncak_bacaan_req_s"]["text"]] for c, v in bd.items()])
    L += ["", "## 5. Kontras per blok", ""]
    rows = []
    for name, v in per_block.items():
        d = [x[2] for x in v["nilai"]]
        hl = k2_stats.hodges_lehmann(d)
        rows.append([name, f"{LABEL[CONTRASTS[name][0]]} − {LABEL[CONTRASTS[name][1]]}", v["n"], idn(hl["estimate"]),
                     f"{v['positif']} / {v['negatif']}", idn(hl["estimate"] / margin, 2)])
    L += table(["Kontras", "Definisi", "n", "HL (interval 95% di `results.json`)", "Blok positif / negatif", "HL dalam siklus (HL / m)"], rows)
    h = r2["HL"]
    L += ["", f"H3′ dalam siklus: {idn(h['estimate'] / margin, 2)} [{idn(h['lower'] / margin, 2)}; {idn(h['upper'] / margin, 2)}].",
          f"S2 dalam siklus: {idn(per_block and k2_stats.hodges_lehmann([x[2] for x in per_block['S2']['nilai']])['estimate'] / margin, 1)}.",
          f"S4a dalam siklus: {idn(r4['HL']['estimate'] / margin, 2)}.", ""]

    L += ["## 6. Rasio jenuh per blok penuh", ""]
    L += table(["Blok (`block`)", "Rasio"], [[k.split(":")[1], idn(v, 3)] for k, v in sorted(
        derived["rasio_jenuh_per_blok"].items(), key=lambda kv: int(kv[0].split(":")[1]))])

    m = derived["mutu"]
    L += ["", "## 7. Mutu pelaksanaan", ""]
    L += table(["Besaran", "Nilai"], [
        ["*Run* lolos DQ", f"{m['dq_pass']} dari {len(runs)}"], ["*Run* ulang", m["attempt_gt_1"]],
        ["*Run* pertama dan terakhir dimulai (t0, UTC)", f"{m['t0_first_utc']}; {m['t0_last_utc']}"],
        ["Permintaan terkirim per *run*", m["sent"]["text"]], ["Laju k6 terukur di jendela (req/s)", m["k6_rate_rps"]["text"]],
        ["CPU k6 maksimum (inti)", m["k6_cpu_max"]["text"]], ["*Throttle* k6 maksimum", m["k6_throttle_max"]["text"]],
        ["*Steal* maksimum", m["steal_max"]["text"]], ["Periode metrik HPA (s)", m["hpa_metric_update_period_s"]["text"]],
        ["CPU per permintaan pada λ0 (ms)", m["cpu_per_request_lambda0_ms"]["text"]],
        ["Umur *pod* pertama saat lonjakan (s)", m["first_pod_age_at_onset_s"]["text"]],
        ["*Snapshot* HPA menyentuh batas *scale-up*", m["scale_up_limit_snapshots_total"]],
        ["T_CPU (m)", m["t_cpu_m"]], ["L\\* (req/s)", m["l_star"]],
        ["Periode metrik HPA pada 10 *run* CPU-mati (s)", derived["hpa_period_cpu_mati"]["text"]],
        ["Plato sesi P (cek awal, req/s)", idn(derived["plato_sesi"], 2)],
        ["CPU per permintaan pada C, klaster sesi (ms)", idn(derived["cpu_per_permintaan_klaster_sesi"], 2)]])

    e = derived["eksploratori"]
    L += ["", f"## 8. EKSPLORATORI ({EXPLORATORY_DATE}; tidak mengubah putusan)", "", "### 8.1 Kepekaan SLO 1.500 ms", ""]
    L += table(["Konfigurasi", "Fraksi buruk pada SLO 1.500 ms"], [[LABEL[c], e["slo1500"]["per_konfigurasi"][c]["text"]] for c in CONFIGS])
    L += [""] + table(["Kontras", "n", "HL", "Interval 95%", "Positif / negatif"],
                      [[k, v["n"], idn(v["HL"]), f"[{idn(v['lower'])}; {idn(v['upper'])}]", f"{v['positif']} / {v['negatif']}"]
                       for k, v in e["slo1500"]["kontras"].items()])
    L += ["", f"Satu siklus pada SLO 1.500 ms (B1-hidup × 15 / 420): {idn(e['slo1500']['satu_siklus_slo1500'])}.", "",
          "### 8.2 Urutan di dalam pasangan H3′", ""]
    o = e["urutan_h3"]
    L += table(["Yang jalan lebih dulu", "n", "Median S3", "HL S3"],
               [["CPU-hidup", o["cpu_dulu"]["n"], idn(o["cpu_dulu"]["median"]), idn(o["cpu_dulu"]["HL"])],
                ["laju-hidup", o["laju_dulu"]["n"], idn(o["laju_dulu"]["median"]), idn(o["laju_dulu"]["HL"])]])
    L += ["", f"Mann–Whitney eksak dua sisi, tanpa koreksi: p = {idn(o['mann_whitney_p_dua_sisi'], 3)}. "
              f"HL seimbang (rerata kedua HL): {idn(o['HL_seimbang'])} = {idn(o['HL_seimbang_siklus'], 2)} siklus.", "",
          "### 8.3 *Drift* sepanjang sesi (Spearman fraksi buruk terhadap waktu)", ""]
    L += table(["Konfigurasi", "n", "ρ", "p"], [[LABEL[k], v["n"], idn(v["rho"], 2), idn(v["p"], 3)] for k, v in e["drift"]["fraksi_buruk"].items()])
    cp = e["drift"]["cpu_per_permintaan"]
    L += ["", f"CPU per permintaan pada λ0 terhadap waktu: ρ = {idn(cp['rho'], 2)}, p = {idn(cp['p'], 3)}, n = {cp['n']}.", ""]
    if "laju_plato" in e:
        q = e["buruk_sesudah_cukup"]
        L += ["### 8.6 Laju k6 pada masa puncak [130, 540) detik, semua *run*", "", f"{e['laju_plato']['text']} req/s.", "",
              "### 8.7 Porsi permintaan buruk yang dimulai sesudah T_cukup-Ready", ""]
        L += table(["Konfigurasi", "n", "Median [min–maks]", "*Run* dengan porsi 0"],
                   [[LABEL[c], q[c]["n"], q[c]["text"], q[c]["nol"]] for c in ("laju-hidup", "dilayani-hidup", "cpu-hidup", "cpu-mati")])
        L += [""]
    if "status503" in e:
        s = e["status503"]
        L += ["### 8.4 Status 503 terhadap penghitung *shedding*", "",
              f"{s['n_run']} *run*; total 503 k6 {idn(s['total_503_k6'], 0)}; total kenaikan penghitung {idn(s['total_penghitung'], 0)}; "
              f"selisih mutlak terbesar per *run* {idn(s['selisih_maks_mutlak'], 0)}.", ""]
    g = e["lag1"]
    L += ["### 8.5 Efek berurutan (korelasi residu *lag*-1)", "",
          f"Residu = fraksi buruk dikurangi median konfigurasinya, urut waktu *run*. Spearman ρ = {idn(g['spearman'], 2)}, p = {idn(g['spearman_p'], 3)}; "
          f"Pearson r = {idn(g['pearson'], 2)}, p = {idn(g['pearson_p'], 3)}; {g['n_pasangan']} pasangan *run* berurutan.", ""]
    L += table(["Konfigurasi", "Sesudah *run* mati: n, median", "Sesudah *run* hidup: n, median"],
               [[LABEL[c], f"{v['sesudah_mati']['n']}, {idn(v['sesudah_mati']['median'])}", f"{v['sesudah_hidup']['n']}, {idn(v['sesudah_hidup']['median'])}"]
                for c, v in sorted(g["hidup_menurut_run_sebelumnya"].items())])
    L += ["", "## 8a. Mekanisme H3′ (deskriptif, bagian rencana beku)", "",
          f"Δ_eval pada B1-hidup: median {idn(derived['delta_eval']['median'], 1)} evaluasi; porsi ≥ 1 = {idn(derived['delta_eval']['porsi_ge_1'], 2)} (n = 10).", ""]
    sb = derived["dilayani_mati"]
    L += ["## 8b. Dilayani-mati per blok (deskriptif, bagian rencana beku)", ""]
    L += table(["`block`", "S4b = dilayani-mati − laju-mati", "dilayani-mati − B1-mati"],
               [[k.split(":")[1], idn(v, 4), idn(dict(sb["S4b_B1"]["per_block"])[k], 4)]
                for k, v in sorted(sb["S4b"]["per_block"], key=lambda kv: int(kv[0].split(":")[1]))])
    L += [""]
    L += ["## 9. Data per blok (untuk Lampiran J)", "", "### 9.1 Fraksi buruk", ""]
    rows = []
    for no in sorted(blocks):
        c = blocks[no]
        first = next(iter(c.values()))
        rows.append([no, first.get("full_number") or "—", "penuh" if first["block_type"] == "full" else "H3′"] +
                    [idn(c[k]["fraction_bad"]) if k in c else "—" for k in CONFIGS])
    L += table(["`block`", "`full_number`", "Jenis"] + [LABEL[c] for c in CONFIGS], rows)
    L += ["", "### 9.2 Selisih per blok", ""]
    rows = []
    for no in sorted(blocks):
        row = [no]
        for name in CONTRASTS:
            hit = [x[2] for x in per_block[name]["nilai"] if x[0] == no]
            row.append(idn(hit[0]) if hit else "—")
        rows.append(row)
    L += table(["`block`"] + list(CONTRASTS), rows)
    (out / "lembar-angka-hasil.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("written", out)


if __name__ == "__main__":
    main()
