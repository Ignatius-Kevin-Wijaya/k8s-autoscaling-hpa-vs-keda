#!/usr/bin/env python3
"""
Kampanye 2 (K2) kind checks 1-6 of Part 19 §19.12.2 (gate 3). Live checks drive the cluster; the
static checks read the cluster config and the exported runs. Results -> DIR/checks/<check>.json.

  arrival  check 1  B1 with constant steps (>= 180 s each, below/at/above capacity): recorded arrival
                    rate = k6 rate within 2 % on the steady part of each step; handler list complete;
                    /metrics, /ready, /health neither counted nor shed. Also the trigger ratios
                    H2p-series / T_CPU and H3-series / L* on a 1.1 x L* step (indicative for check 7).
  eprime   check 3  (e') H3 on the Deployment + a probe ScaledObject (KEDA, same query as K1) on a
                    dummy Deployment; every 5 s both APIs are read: sum of the adapter's per-pod values
                    (what H3 reads) vs KEDA's external total (what K1 reads) vs Prometheus; step from
                    one pod to 3 x L* so new pods are not yet ready.
  h2p      check 4  (g) H2p with a real scale-up: adapter value per pod = Prometheus CPU per pod; a new
                    pod enters the H2p series only after it has been Ready >= 60 s.
  static   checks 2, 5, 6  one recording-rule group/interval for all three signals; adapter memory and
                    restarts over all runs; no `behavior`/`tolerance` in any HPA (incl. KEDA's).
"""

import argparse
import json
import math
import sys
import threading
import time
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import k2lib as L  # noqa: E402
import k2_raw  # noqa: E402
import k2_runner as R  # noqa: E402

CUSTOM = "/apis/custom.metrics.k8s.io/v1beta1/namespaces/ecommerce/pods/*/{metric}?labelSelector={sel}"
EXTERNAL = "/apis/external.metrics.k8s.io/v1beta1/namespaces/ecommerce/{metric}?labelSelector={sel}"


def quantity(text):
    text = str(text)
    if text.endswith("m"):
        return float(text[:-1]) / 1000.0
    if text.endswith("k"):
        return float(text[:-1]) * 1000.0
    return float(text)


def custom_values(metric, service):
    sel = urllib.parse.quote(f"app={service}")
    try:
        data = json.loads(L.kubectl("get", "--raw", CUSTOM.format(metric=metric, sel=sel), timeout=30))
    except L.K2Error:
        return {}
    return {i["describedObject"]["name"]: quantity(i["value"]) for i in data.get("items", [])}


def external_value(metric, scaledobject):
    sel = urllib.parse.quote(f"scaledobject.keda.sh/name={scaledobject}")
    try:
        data = json.loads(L.kubectl("get", "--raw", EXTERNAL.format(metric=metric, sel=sel), timeout=30))
    except L.K2Error:
        return None
    items = data.get("items", [])
    return quantity(items[0]["value"]) if items else None


class Poller(threading.Thread):
    def __init__(self, fn, interval=5.0):
        super().__init__(daemon=True)
        self.fn, self.interval, self.rows, self.stop_event = fn, interval, [], threading.Event()

    def run(self):
        while not self.stop_event.is_set():
            t = L.now()
            try:
                self.rows.append({"ts": t, **self.fn()})
            except Exception as exc:
                self.rows.append({"ts": t, "error": str(exc)[:200]})
            self.stop_event.wait(max(0.0, self.interval - (L.now() - t)))

    def stop(self):
        self.stop_event.set()
        self.join(timeout=60)


def k6_steps_run(s, service, steps, out: Path, before=None, poll=None, config="b1"):
    """B1-shaped Deployment (plus optional autoscaler) + k6 PATTERN=steps; raw data + exports into out."""
    out.mkdir(parents=True, exist_ok=True)
    R.delete_k6_jobs(service)
    R.delete_autoscalers(s, service)
    if service == "auth-service":
        R.ensure_auth_pods_for_preauth(s)
        R.preauth_tokens(s)
    L.kubectl("delete", "deployment", service, "-n", L.NAMESPACE, "--ignore-not-found", check=False)
    L.wait_pods_gone(f"app={service}", 180)
    L.apply_yaml(R.deployment_yaml(s, service, config, f"check-{out.name}"[:63]))
    L.kubectl("rollout", "status", f"deployment/{service}", "-n", L.NAMESPACE, "--timeout=180s", timeout=200)
    if before:
        before()
    time.sleep(s.stabilize_wait)
    watcher = R.Watcher(out, s.watch_interval, R.pool_nodes("sut"))
    watcher.start()
    poller = Poller(poll) if poll else None
    if poller:
        poller.start()
    job = f"k6-k2-check-{out.name}"[:63].lower().rstrip("-")
    R.apply_k6_configmaps()
    env = {"PATTERN": "steps", "STEPS": ",".join(f"{r:g}@{d}" for r, d in steps)}
    if service == "auth-service":
        env["NUM_TEST_USERS"] = s.cfg["num_test_users"]
    t_start = L.now()
    L.apply_yaml(R.k6_job_yaml(s, service, job, env))
    try:
        pod = R.wait_k6_done(job, sum(d for _, d in steps) + 900)
        raw = R.fetch_raw(pod, out)
        R.finish_job_logs(job, pod, out)
    finally:
        time.sleep(s.export_wait)
        watcher.stop()
        if poller:
            poller.stop()
    L.write_json(out / "prom-status.json", R.export_prometheus(service, out, t_start - 60, L.now()))
    R.export_objects(service, out)
    L.kubectl("delete", "job", job, "-n", L.NAMESPACE, "--ignore-not-found", "--wait=false", check=False)
    L.write_json(out / "metadata.json", {"service": service, "steps": steps, "raw": raw, "start": t_start,
                                         "label": s.cfg.get("data_label")})
    if poller:
        L.write_json(out / "poll.json", poller.rows)
    return out


def series_mean(path: Path, lo, hi, agg=sum):
    data = json.loads(path.read_text())
    by_t = {}
    for r in data["data"]["result"]:
        for t, v in r["values"]:
            t = float(t)
            if lo <= t < hi:
                by_t.setdefault(t, []).append(float(v))
    vals = [agg(v) for v in by_t.values()]
    return sum(vals) / len(vals) if vals else None


def check_arrival(s, args):
    service = args.service
    sc = s.svc(service)
    c, l_star = float(sc["c_slo"]), float(sc["l_star"])
    steps = [(round(0.5 * c, 1), 180), (round(1.1 * l_star, 1), 180), (round(1.0 * c, 1), 180),
             (round(2.0 * c, 1), 180), (round(3.0 * c, 1), 180)]
    out = s.dir / "checks" / f"arrival-{L.SHORT[service]}"
    if not (args.reuse and (out / "k6-results.json.gz").exists()):
        out = k6_steps_run(s, service, steps, out)
    raw = k2_raw.load(out)
    t0 = raw["t0"]
    rows, t = [], t0
    for rate, dur in steps:
        lo, hi = t + 90.0, t + dur       # steady part: 1 m window + scrape + rule evaluation
        k6_rate = sum(1 for x in raw["start"] if t + 30 <= x < t + dur) / (dur - 30)
        rec = series_mean(out / "prom_k2_arrived.json", lo, hi + 5)
        served = series_mean(out / "prom_k2_served.json", lo, hi + 5)
        shed = series_mean(out / "prom_k2_shed.json", lo, hi + 5)
        cpu = series_mean(out / "prom_k2_cpu_all.json", lo - 30, hi)
        cpu_ready = series_mean(out / "prom_k2_cpu_ready.json", lo - 30, hi)
        rows.append({"rate": rate, "k6_rps": round(k6_rate, 4), "recorded_arrival_rps": rec, "served_rps": served,
                     "shed_rps": shed, "rel_error": (rec - k6_rate) / k6_rate if rec and k6_rate else None,
                     "cpu_cores": cpu, "cpu_ready_series": cpu_ready,
                     "ratio_h3": (rec / l_star) if rec else None,
                     "ratio_h2p": (cpu_ready / (float(sc["t_cpu_m"]) / 1000.0)) if cpu_ready else None})
        t += dur
    handlers = json.loads((out / "prom_handlers.json").read_text())["data"]["result"]
    handler_set = sorted({r["metric"].get("handler") for r in handlers})
    load_handlers = {"auth-service": ["/auth/login", "/auth/me"], "shipping-rate-service": ["/shipping/quotes"]}[service]
    unexpected = [h for h in handler_set if h not in load_handlers and h not in ("/metrics", "/ready", "/health")]
    # Criterion on the steps up to 2 x C; the 3 x C step is reported (it may be past one pod's collapse,
    # where a blind counter is an outcome, not an implementation defect, §19.3.4).
    worst = max(abs(r["rel_error"]) for r in rows[:4] if r["rel_error"] is not None)
    # The shed counter never sees /metrics or the probes (admission control exempts them, unit tests) and the
    # recorded arrival excludes them: below capacity (no shedding) recorded == k6 within 2 %.
    res = {"check": 1, "service": service, "label": s.cfg.get("data_label"), "t0_source": raw.get("t0_source"),
           "steps": rows, "handlers_seen": handler_set,
           "unexpected_handlers": unexpected, "max_abs_rel_error": worst,
           "pass": worst <= 0.02 and not unexpected,
           "trigger_ratio_at_1.1Lstar": {"h3": rows[1]["ratio_h3"], "h2p": rows[1]["ratio_h2p"],
                                         "criterion_check7": "1.10 +- 0.03 (cloud ladder; kind indicative)"}}
    L.write_json(s.dir / "checks" / f"check1-arrival-{L.SHORT[service]}.json", res)
    print(json.dumps(res, indent=1))


def probe_objects(service, so_name):
    images = L.read_env_file(Path(L.ROOT) / "experiment-results-k2-kind" / "images.env")
    dep = {"apiVersion": "apps/v1", "kind": "Deployment",
           "metadata": {"name": "k2-probe", "namespace": L.NAMESPACE, "labels": {"app": "k2-probe"}},
           "spec": {"replicas": 1, "selector": {"matchLabels": {"app": "k2-probe"}},
                    "template": {"metadata": {"labels": {"app": "k2-probe"}},
                                 "spec": {"nodeSelector": {"k2-pool": "infra"},
                                          "containers": [{"name": "sleep", "image": images["CARRIER_IMAGE"],
                                                          "imagePullPolicy": "IfNotPresent",
                                                          "command": ["sleep", "infinity"],
                                                          "resources": {"requests": {"cpu": "10m", "memory": "16Mi"}}}]}}}}
    so = {"apiVersion": "keda.sh/v1alpha1", "kind": "ScaledObject",
          "metadata": {"name": so_name, "namespace": L.NAMESPACE},
          "spec": {"scaleTargetRef": {"name": "k2-probe"}, "minReplicaCount": 1, "maxReplicaCount": 1,
                   "triggers": [{"type": "prometheus", "metricType": "AverageValue", "useCachedMetrics": False,
                                 "metadata": {"serverAddress": "http://prometheus-server.monitoring.svc.cluster.local",
                                              "query": f'sum(k2:http_requests_arrived:rate1m{{namespace="ecommerce", job="{service}"}})',
                                              "threshold": "1"}}]}}
    return dep, so


def check_eprime(s, args):
    service = args.service
    sc = s.svc(service)
    l_star, base = float(sc["l_star"]), float(sc["base_rate"])
    so_name = "k2-probe-k1"
    dep, so = probe_objects(service, so_name)

    def before():
        L.kubectl("apply", "-f", "-", input_text=json.dumps(dep))
        L.kubectl("apply", "-f", "-", input_text=json.dumps(so))
        L.apply_yaml(R.autoscaler_yaml(s, service, "h3"))

    state = {}

    def poll():
        if "ext" not in state:
            o = L.kjson("get", "scaledobject", so_name, "-n", L.NAMESPACE, check=False)
            names = o.get("status", {}).get("externalMetricNames") or []
            if names:
                state["ext"] = names[0]
        per_pod = custom_values("k2_http_requests_arrived_per_second", service)
        total = external_value(state["ext"], so_name) if "ext" in state else None
        prom = L.prom_query(f'sum(k2:http_requests_arrived:rate1m{{namespace="ecommerce", job="{service}"}})')
        hpa = L.kjson("get", "hpa", f"{service}-h3", "-n", L.NAMESPACE, check=False).get("status", {})
        cm = (hpa.get("currentMetrics") or [{}])[0].get("pods", {}).get("current", {}).get("averageValue")
        return {"adapter_per_pod": per_pod, "adapter_sum": sum(per_pod.values()) if per_pod else None,
                "keda_total": total, "prom_total": float(prom[0]["value"][1]) if prom else None,
                "h3_status_average": quantity(cm) if cm else None, "h3_current": hpa.get("currentReplicas"),
                "h3_desired": hpa.get("desiredReplicas"),
                "k1_function_desired": math.ceil(total / l_star) if total else None}

    steps = [(base, 150), (round(3.0 * l_star, 1), 300), (base, 120)]
    try:
        out = k6_steps_run(s, service, steps, s.dir / "checks" / f"eprime-{L.SHORT[service]}", before=before, poll=poll)
    finally:
        L.kubectl("delete", "scaledobject", so_name, "-n", L.NAMESPACE, "--ignore-not-found", check=False)
        L.kubectl("delete", "deployment", "k2-probe", "-n", L.NAMESPACE, "--ignore-not-found", check=False)
    rows = json.loads((out / "poll.json").read_text())
    pairs = [r for r in rows if r.get("adapter_sum") is not None and r.get("keda_total") is not None]
    diffs = [abs(r["adapter_sum"] - r["keda_total"]) for r in pairs]
    # Same series and round: equal up to one rule evaluation; a mismatch is counted when the two differ
    # by more than the change of the recorded total over 15 s around that moment.
    prom = [(r["ts"], r["prom_total"]) for r in rows if r.get("prom_total") is not None]
    mism = 0
    for r in pairs:
        window = [v for t, v in prom if abs(t - r["ts"]) <= 15.0]
        tol = (max(window) - min(window)) if window else 0.0
        if abs(r["adapter_sum"] - r["keda_total"]) > tol + 1e-3 * max(1.0, r["keda_total"]):
            mism += 1
    exact = sum(1 for d in diffs if d <= 1e-3 * max(1.0, max(r["keda_total"] for r in pairs)))
    res = {"check": 3, "service": service, "label": s.cfg.get("data_label"), "polls": len(rows), "paired_polls": len(pairs),
           "identical_within_rounding": exact, "beyond_one_evaluation": mism, "max_abs_diff": max(diffs) if diffs else None,
           "pass": len(pairs) >= 20 and mism == 0,
           "replicas_per_round": [{"t": round(r["ts"] - rows[0]["ts"]), "h3_desired": r.get("h3_desired"),
                                   "k1_function_desired": r.get("k1_function_desired"),
                                   "pods_with_metric": len(r.get("adapter_per_pod") or {})} for r in rows[::3]]}
    L.write_json(s.dir / "checks" / f"check3-eprime-{L.SHORT[service]}.json", res)
    print(json.dumps({k: v for k, v in res.items() if k != "replicas_per_round"}, indent=1))


def check_h2p(s, args):
    service = args.service
    sc = s.svc(service)
    base, c = float(sc["base_rate"]), float(sc["c_slo"])

    def before():
        L.apply_yaml(R.autoscaler_yaml(s, service, "h2p"))

    def poll():
        adapter = custom_values("k2_cpu_usage_cores_ready", service)
        prom = {r["metric"]["pod"]: float(r["value"][1]) for r in
                L.prom_query(f'k2:container_cpu_usage_cores:rate1m{{pod=~"{service}-.*"}}')}
        ready_series = {r["metric"]["pod"]: float(r["value"][1]) for r in
                        L.prom_query(f'k2:container_cpu_usage_cores:rate1m_ready{{pod=~"{service}-.*"}}')}
        minonly = {r["metric"]["pod"] for r in
                   L.prom_query(f'k2:container_cpu_usage_cores:rate1m_ready_minonly{{pod=~"{service}-.*"}}')}
        hpa = L.kjson("get", "hpa", f"{service}-h2p", "-n", L.NAMESPACE, check=False).get("status", {})
        return {"adapter": adapter, "prom_all": prom, "prom_ready": ready_series, "minonly_pods": sorted(minonly),
                "current": hpa.get("currentReplicas"), "desired": hpa.get("desiredReplicas")}

    steps = [(base, 150), (round(3.0 * c, 1), 420)]
    out = s.dir / "checks" / f"h2p-{L.SHORT[service]}"
    if not (args.reuse and (out / "poll.json").exists()):
        out = k6_steps_run(s, service, steps, out, before=before, poll=poll)
    rows = json.loads((out / "poll.json").read_text())
    ready_t = {}
    for snap in (json.loads(x) for x in (out / "pod-timeline.jsonl").read_text().splitlines() if x.strip()):
        for p in snap["pods"]:
            r = (p.get("conditions") or {}).get("Ready", {})
            if p.get("app") == service and r.get("status") == "True" and r.get("t"):
                ready_t.setdefault(p["name"], r["t"])
    first_in = {}
    first_minonly = {}
    value_err = []
    prev = {}
    for r in rows:
        cur = r.get("prom_ready") or {}
        for pod, v in (r.get("adapter") or {}).items():
            first_in.setdefault(pod, r["ts"])
            # The adapter is read before Prometheus in each poll: when a rule evaluation falls between the
            # two reads the adapter still holds the previous value, i.e. the previous poll's Prometheus value.
            # The custom metrics API returns milli-unit quantities ("1m" = 0.001 core), so the resolution is
            # one milli-unit; the error is measured beyond that resolution, relative to the value.
            cands = [x for x in (cur.get(pod), prev.get(pod)) if x is not None]
            if cands:
                value_err.append(min(max(0.0, abs(v - x) - 0.001) / max(x, 1e-6) for x in cands))
        prev = cur
        for pod in r.get("minonly_pods") or []:
            first_minonly.setdefault(pod, r["ts"])
    initial = min(ready_t, key=ready_t.get) if ready_t else None
    entries = []
    for pod, t_in in sorted(first_in.items(), key=lambda kv: kv[1]):
        if pod == initial or pod not in ready_t:
            continue
        entries.append({"pod": pod, "ready_to_h2p_series_s": round(t_in - ready_t[pod], 1),
                        "ready_to_minonly_series_s": round(first_minonly[pod] - ready_t[pod], 1) if pod in first_minonly else None})
    scaled = any((r.get("desired") or 0) > 1 for r in rows)
    res = {"check": 4, "service": service, "label": s.cfg.get("data_label"), "scaled_up": scaled,
           "new_pods": entries, "max_rel_value_error": max(value_err) if value_err else None,
           "values_compared": len(value_err),
           "pass": scaled and bool(entries) and all(e["ready_to_h2p_series_s"] >= 60 for e in entries)
           and (max(value_err) if value_err else 1) <= 0.01}
    L.write_json(s.dir / "checks" / f"check4-h2p-{L.SHORT[service]}.json", res)
    print(json.dumps(res, indent=1))


def check_static(s, args):
    res = {"label": s.cfg.get("data_label")}
    groups = L.prom_get("/api/v1/rules", {})["data"]["groups"]
    sig = next(g for g in groups if g["name"] == "k2-autoscaling-signals")
    cm = L.kjson("get", "configmap", "-n", "monitoring", "prometheus-adapter")
    adapter_cfg = next(iter(cm["data"].values()))
    k1 = R.autoscaler_yaml(s, "shipping-rate-service", "k1")
    rules = {r["name"] for r in sig["rules"]}
    res["check2"] = {"group": sig["name"], "interval_s": sig["interval"], "rules": sorted(rules),
                     "adapter_reads": [x for x in rules if x in adapter_cfg],
                     "keda_reads": [x for x in rules if x in k1],
                     "pass": sig["interval"] == 15 and "k2:http_requests_arrived:rate1m" in adapter_cfg
                     and "k2:container_cpu_usage_cores:rate1m_ready" in adapter_cfg
                     and "k2:http_requests_arrived:rate1m" in k1}
    # Check 5: adapter memory and restarts over every exported run.
    def injected(d):
        # Gate-3 negative tests restart the adapter on purpose; they are not evidence for check 5.
        try:
            return bool(json.loads((d / "metadata.json").read_text()).get("inject"))
        except (OSError, ValueError):
            return False

    mem_max, restarts = 0.0, set()
    for d in sorted(list((s.dir / "runs").glob("*")) + list((s.dir / "singles").glob("*")) + list((s.dir / "checks").glob("*"))):
        if injected(d):
            continue
        p = d / "prom_metric_path_memory.json"
        if p.exists():
            for r in json.loads(p.read_text())["data"]["result"]:
                if "adapter" in r["metric"].get("pod", ""):
                    mem_max = max(mem_max, max(float(v) for _, v in r["values"]))
        q = d / "dq.json"
        if q.exists():
            dq = json.loads(q.read_text())
            for name in dq.get("DQ5", {}).get("restarted", []) + dq.get("DQ5", {}).get("new", []):
                if "adapter" in name:
                    restarts.add(d.name)
    pods = L.kjson("get", "pods", "-n", "monitoring", "-l", "app.kubernetes.io/name=prometheus-adapter").get("items", [])
    rc = sum(int(c.get("restartCount", 0)) for p in pods for c in p["status"].get("containerStatuses", []))
    res["check5"] = {"adapter_memory_max_mib": round(mem_max / 2 ** 20, 1), "limit_mib": 512, "restart_count_now": rc,
                     "runs_with_adapter_restart": sorted(restarts), "pass": rc == 0 and not restarts and mem_max < 512 * 2 ** 20}
    # Check 6: no behavior / tolerance in any HPA seen by the watcher, incl. the one KEDA made.
    seen, bad = set(), []
    for d in sorted(list((s.dir / "runs").glob("*")) + list((s.dir / "singles").glob("*")) + list((s.dir / "checks").glob("*"))):
        p = d / "hpa-timeline.jsonl"
        if not p.exists():
            continue
        for line in p.read_text().splitlines():
            if not line.strip():
                continue
            for h in json.loads(line)["hpas"]:
                seen.add(h["name"])
                if h.get("behavior") or "tolerance" in json.dumps(h.get("behavior") or {}):
                    bad.append(f'{d.name}:{h["name"]}')
    res["check6"] = {"hpas_seen": sorted(seen), "with_behavior_or_tolerance": sorted(set(bad)),
                     "keda_hpa_seen": any(n.startswith("keda-hpa-") for n in seen),
                     "pass": bool(seen) and not bad and any(n.startswith("keda-hpa-") for n in seen)}
    L.write_json(s.dir / "checks" / "check2-5-6-static.json", res)
    print(json.dumps(res, indent=1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dir", type=Path)
    ap.add_argument("check", choices=("arrival", "eprime", "h2p", "static"))
    ap.add_argument("--service", choices=L.SERVICES, default="shipping-rate-service")
    ap.add_argument("--reuse", action="store_true", help="arrival: analyse the data already in checks/ again")
    args = ap.parse_args()
    s = R.Session(args.dir)
    (s.dir / "checks").mkdir(exist_ok=True)
    if args.check != "static" and not args.reuse:
        s.check_cluster(need_rates=True)
    {"arrival": check_arrival, "eprime": check_eprime, "h2p": check_h2p, "static": check_static}[args.check](s, args)


if __name__ == "__main__":
    main()
