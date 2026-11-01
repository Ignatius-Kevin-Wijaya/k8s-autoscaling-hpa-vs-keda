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
Topik A (Part 23 §23.8 butir 5, §23.12 butir 5; k2-config.json "design": "topik-a"):
  trigger  ONE HPA with the four signals (received rate, served rate, H2p series, Resource cpu) and min = max = 1
           on one pod; 3 replicate steps at 1.1 x L*: metric/target per path from status.currentMetrics, the R18
           tolerance max(0.03, 2 x SD) per path, and whether every currentMetrics entry was reported (else the
           sequential fallback of R18 is needed).
  received from the ladders: received counter = k6 rate (<= 1 %) below C with and without shedding; completed
           ("served") = received (<= 1 %) below C; with shedding received = served + shed and served holds no shed.
  static-a one signal group (received + served moved in), the four adapter metrics, no `behavior` in any HPA, one
           scrape target per pod (laju-mati-T only on METRICS_PORT, no duplicate series) and `up` of laju-mati-T vs
           laju-mati over the runs.
  fresh    cek 17 (§23.8 butir 4), descriptive: one pod without shedding, steps 0.1 x C and 0.6 x C alternating, and ONE
           HPA (templates/fresh-check.yaml, targets never reached) on it; every 5 s its status.currentMetrics (CPU
           Resource and received rate), the pod's Metrics API entry and the adapter value. Reports how often each value
           changes, the Metrics API timestamp interval and window, the lag from a load step to the first change and to
           the half-way point, and the HPA event reasons.
  behavior cek 6 (§23.8 butir 6) on the platform: every HPA template of the design, with the session's numbers, through
           `kubectl apply --dry-run=server` (the object as the API server would store it, defaults included, nothing
           created): no `behavior` and no tolerance anywhere (R19).
"""

import argparse
import json
import math
import sys
import threading
import time
import urllib.parse
from datetime import datetime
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


def k6_steps_run(s, service, steps, out: Path, before=None, poll=None, config=None):
    """B1-shaped Deployment (plus optional autoscaler) + k6 PATTERN=steps; raw data + exports into out."""
    out.mkdir(parents=True, exist_ok=True)
    R.delete_k6_jobs(service)
    R.delete_autoscalers(s, service)
    if service == "auth-service":
        R.ensure_auth_pods_for_preauth(s)
        R.preauth_tokens(s)
    L.kubectl("delete", "deployment", service, "-n", L.NAMESPACE, "--ignore-not-found", check=False)
    L.wait_pods_gone(f"app={service}", 180)
    config = config or ("b1-hidup" if s.design == "topik-a" else "b1")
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
    L.write_json(out / "prom-status.json", R.export_prometheus(service, out, t_start - 60, L.now(), s.design))
    R.export_objects(service, out, s.design)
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


# ── Topik A (Part 23) ─────────────────────────────────────────────────────────

TRIGGER_PATHS = {  # path -> (status.currentMetrics type, metric name, target key)
    "received": ("Pods", "k2_http_requests_received_per_second", "l_star"),
    "served": ("Pods", "k2_http_requests_served_per_second", "l_star"),
    "h2p": ("Pods", "k2_cpu_usage_cores_ready", "t_cpu"),
    "resource": ("Resource", "cpu", "t_cpu"),
}


def current_metrics(hpa_status):
    """{path: current averageValue} from an HPA status (only the entries the HPA reported)."""
    out = {}
    for e in hpa_status.get("currentMetrics") or []:
        if e.get("type") == "Pods":
            name, cur = e["pods"]["metric"]["name"], e["pods"].get("current", {})
        elif e.get("type") == "Resource":
            name, cur = e["resource"]["name"], e["resource"].get("current", {})
        else:
            continue
        for path, (kind, metric, _) in TRIGGER_PATHS.items():
            if kind == e.get("type") and metric == name and cur.get("averageValue") is not None:
                out[path] = quantity(cur["averageValue"])
    return out


def check_trigger(s, args):
    """§23.8 butir 5 / R18 on kind: one multi-metric HPA, min = max = 1, three replicate steps at 1.1 x L*."""
    service = args.service
    sc = s.svc(service)
    l_star, base, t_cpu = float(sc["l_star"]), float(sc["base_rate"]), float(sc["t_cpu_m"]) / 1000.0
    target = {"l_star": l_star, "t_cpu": t_cpu}
    name = f"{service}-trigger"

    def before():
        L.apply_yaml(R.autoscaler_yaml(s, service, "trigger-check"))

    def poll():
        hpa = L.kjson("get", "hpa", name, "-n", L.NAMESPACE, check=False)
        st = hpa.get("status", {})
        return {"current": current_metrics(st), "n_current_metrics": len(st.get("currentMetrics") or []),
                "conditions": {c["type"]: [c["status"], c.get("reason")] for c in st.get("conditions") or []},
                "replicas": st.get("currentReplicas"), "desired": st.get("desiredReplicas"),
                "adapter_received": custom_values("k2_http_requests_received_per_second", service),
                "adapter_served": custom_values("k2_http_requests_served_per_second", service),
                "adapter_cpu_ready": custom_values("k2_cpu_usage_cores_ready", service)}

    hi = round(1.1 * l_star, 1)
    steps = [(base, 120), (hi, 180), (base, 90), (hi, 180), (base, 90), (hi, 180)]
    out_dir = s.dir / "checks" / f"trigger-{L.SHORT[service]}"
    try:
        if not (args.reuse and (out_dir / "poll.json").exists()):
            out_dir = k6_steps_run(s, service, steps, out_dir, before=before, poll=poll)
    finally:
        if not args.reuse:
            L.kubectl("delete", "hpa", name, "-n", L.NAMESPACE, "--ignore-not-found", check=False)
    rows = json.loads((out_dir / "poll.json").read_text())
    raw = k2_raw.load(out_dir)
    # The high steps are found in the k6 data itself (5 s bins above the midpoint of the two rates), not from the
    # nominal durations: on kind 2026-10-27/28 k6 stretched every step in wall-clock time (Part 24 F-T1). Steady part
    # of each = from 100 s after its start (1 m rate window + scrape + rule + HPA sync) to its end.
    import numpy as np
    starts = np.sort(np.asarray(raw["start"]))
    edges = np.arange(starts[0], starts[-1] + 5.0, 5.0)
    rate5 = np.histogram(starts, bins=np.append(edges, edges[-1] + 5.0))[0] / 5.0
    # 30 s moving average: on kind the wall-clock steps of WSL make single 5 s bins dip or spike.
    smooth = np.convolve(rate5, np.ones(6) / 6.0, mode="same")
    high = smooth > (base + hi) / 2.0
    reps, i = [], 0
    while i < len(high):
        if high[i]:
            j = i
            while j + 1 < len(high) and high[j + 1]:
                j += 1
            if (j - i + 1) * 5.0 >= 120.0:
                reps.append((edges[i] + 100.0, edges[j] + 5.0))
            i = j + 1
        else:
            i += 1
    paths = {}
    for path, (_, _, tkey) in TRIGGER_PATHS.items():
        ratios = []
        for lo, up in reps:
            vals = [r["current"][path] for r in rows if lo <= r["ts"] < up and path in (r.get("current") or {})]
            ratios.append(sum(vals) / len(vals) / target[tkey] if vals else None)
        paths[path] = {"replicate_ratios": ratios, "target": target[tkey]}
    steady = [r for r in rows for lo, up in reps if lo <= r["ts"] < up]
    complete = [r for r in steady if len(r.get("current") or {}) == len(TRIGGER_PATHS)]
    res = {"check": "trigger (Part 23 §23.8 butir 5, R18)", "service": service, "label": s.cfg.get("data_label"),
           "step_rate": hi, "replicate_windows_k6_t": [(round(lo - raw["t0"], 1), round(up - raw["t0"], 1)) for lo, up in reps],
           "steady_polls": len(steady), "polls_with_all_current_metrics": len(complete),
           "all_current_metrics_reported": bool(steady) and len(complete) == len(steady),
           "fallback_sequential_needed": not (bool(steady) and len(complete) == len(steady)),
           "max_desired": max((r.get("desired") or 0) for r in rows), "paths": paths}
    if s.cfg.get("design") == "topik-a":
        # Part 23 v0.5.5 (MF-1): the T_CPU of the session from this check on its own sut node; the operator writes it
        # to k2-config.json before the session's first run (R09, R17).
        import k2_topik_a
        res["t_cpu_session"] = k2_topik_a.session_t_cpu(paths)
    L.write_json(s.dir / "checks" / f"trigger-check-{L.SHORT[service]}.json", res)
    print(json.dumps(res, indent=1))


def counter_at(path: Path, ts):
    """Sum over pods of a raw counter export at time ts (the last scraped value <= ts). A pod series that does not
    exist yet at ts counts 0 (a Prometheus client counter with labels appears only after its first increment);
    None when the export has no series at all."""
    if not path.exists():
        return None
    result = json.loads(path.read_text())["data"]["result"]
    if not result:
        return None
    total = 0.0
    for r in result:
        vals = [(float(t_), float(v)) for t_, v in r["values"] if float(t_) <= ts]
        if vals:
            total += vals[-1][1]
    return total


def check_received(s, args):
    """§23.12 butir 5 from the ladders, with EXACT counts: the raw counters (received, completed, shed) are read in
    the idle gap before and after each step (no load, >= one scrape in each 30 s gap), so their increase is the
    number of requests of that step; it is compared with the k6 requests of the step. Criteria (<= 1 %): received =
    k6 below C with and without shedding; completed = received below C; with shedding received = completed + shed,
    and completed = the k6 requests that were not shed (no shed request in the completed rate)."""
    service = args.service
    c = float(s.svc(service).get("c_slo") or args.c_slo or 0)
    rows = []
    for d in sorted((s.dir / "ladders").glob("*")):
        meta = json.loads((d / "metadata.json").read_text()) if (d / "metadata.json").exists() else {}
        if not (d / "k6-results.json.gz").exists() or meta.get("service") != service:
            continue
        raw = k2_raw.load(d)
        gap = 30.0
        ordered = sorted(raw["starts"].items(), key=lambda kv: kv[1])
        for i, (sname, t_start) in enumerate(ordered):
            rate = float(sname.split("_")[1].replace("rps", "").replace("p", "."))
            sts = [st_ for st_, scn in zip(raw["status"], raw["scenario"]) if scn == sname]
            n_k6, n_k6_shed = len(sts), sum(1 for st_ in sts if st_ == 503)
            n_k6_other_fail = sum(1 for st_ in sts if not (200 <= st_ < 400) and st_ != 503)   # timeouts, 5xx
            # Counter values just before the step starts and just before the NEXT step starts (k6 start times, wall
            # clock): the last scrape <= those times lies inside the idle gap (scrape 15 s < gap 30 s). The next start
            # is used rather than start + step + gap, because on kind a step can last longer in wall-clock time than
            # its nominal 120 s (Part 24 F-T1). The last step is read 30 s after its last request.
            t_a = t_start - 1.0
            t_b = ordered[i + 1][1] - 1.0 if i + 1 < len(ordered) else max(
                x for x, scn in zip(raw["start"], raw["scenario"]) if scn == sname) + gap
            d_rec, d_srv, d_shed = (None if (x := counter_at(d / f"prom_{n}.json", t_b)) is None or (y := counter_at(d / f"prom_{n}.json", t_a)) is None
                                    else x - y for n in ("received_counter", "served_counter", "shed_counter"))
            row = {"ladder": d.name, "K": meta.get("max_inflight"), "metrics": meta.get("metrics_mode"), "rate": rate,
                   "k6_requests": n_k6, "k6_shed": n_k6_shed, "k6_other_failures": n_k6_other_fail, "received": d_rec,
                   "served": d_srv, "shed": d_shed, "below_C": bool(c) and rate < c}
            if d_rec is not None and n_k6:
                row["received_vs_k6"] = d_rec / n_k6 - 1
            if d_srv is not None and d_rec:
                row["served_vs_received"] = d_srv / d_rec - 1
            if d_rec is not None and meta.get("max_inflight"):
                tot = (d_srv or 0) + (d_shed or 0)
                row["received_vs_served_plus_shed"] = (d_rec / tot - 1) if tot else None
            # Completed = the k6 requests that were not shed, only where no client timed out: once clients time out
            # (overload past the plateau) part of the 503s and completions never reach k6 (Part 24, 24.6).
            if d_srv is not None and meta.get("max_inflight") and n_k6 - n_k6_shed > 0 and n_k6_other_fail == 0:
                row["served_vs_k6_not_shed"] = d_srv / (n_k6 - n_k6_shed) - 1
            rows.append(row)

    def worst(key, pred):
        vals = [abs(r[key]) for r in rows if pred(r) and r.get(key) is not None]
        return max(vals) if vals else None
    res = {"check": "received/served counters, exact counts (Part 23 §23.12 butir 5)", "service": service, "C": c,
           "steps": rows,
           "max_abs_received_vs_k6_below_C_off": worst("received_vs_k6", lambda r: r["below_C"] and not r["K"]),
           "max_abs_received_vs_k6_below_C_on": worst("received_vs_k6", lambda r: r["below_C"] and r["K"]),
           "max_abs_served_vs_received_below_C": worst("served_vs_received", lambda r: r["below_C"]),
           "max_abs_received_vs_served_plus_shed_on": worst("received_vs_served_plus_shed", lambda r: bool(r["K"])),
           "max_abs_served_vs_k6_not_shed_on_above_C": worst("served_vs_k6_not_shed", lambda r: bool(r["K"]) and not r["below_C"]),
           "steps_above_C_on_without_client_timeouts": sorted({r["rate"] for r in rows if r["K"] and not r["below_C"]
                                                              and r.get("served_vs_k6_not_shed") is not None})}
    res["pass"] = all(v is not None and v <= 0.01 for k, v in res.items() if k.startswith("max_abs"))
    L.write_json(s.dir / "checks" / f"received-{L.SHORT[service]}.json", res)
    print(json.dumps({k: v for k, v in res.items() if k != "steps"}, indent=1))


def check_static_a(s, args):
    """Topik A static checks over the cluster config and the exported runs."""
    res = {"label": s.cfg.get("data_label")}
    groups = L.prom_get("/api/v1/rules", {})["data"]["groups"]
    sig = next(g for g in groups if g["name"] == "k2-autoscaling-signals")
    rules = {r["name"] for r in sig["rules"]}
    cm = L.kjson("get", "configmap", "-n", "monitoring", "prometheus-adapter")
    adapter_cfg = next(iter(cm["data"].values()))
    need = ("k2:http_requests_received:rate1m", "k2:http_requests_served:rate1m", "k2:container_cpu_usage_cores:rate1m_ready")
    diag = next((g for g in groups if g["name"] == "k2-diagnostics"), {"rules": []})
    res["signal_group"] = {"interval_s": sig["interval"], "rules": sorted(rules),
                           "served_not_in_diagnostics": "k2:http_requests_served:rate1m" not in {r["name"] for r in diag["rules"]},
                           "adapter_reads": [x for x in need if x in adapter_cfg],
                           "pass": sig["interval"] == 15 and all(x in rules and x in adapter_cfg for x in need)}
    seen, bad, targets = set(), [], {}
    for d in sorted(list((s.dir / "runs").glob("*")) + list((s.dir / "singles").glob("*")) + list((s.dir / "checks").glob("*"))):
        p = d / "hpa-timeline.jsonl"
        if p.exists():
            for line in p.read_text().splitlines():
                if line.strip():
                    for h in json.loads(line)["hpas"]:
                        seen.add(h["name"])
                        if h.get("behavior"):
                            bad.append(f'{d.name}:{h["name"]}')
        meta = json.loads((d / "metadata.json").read_text()) if (d / "metadata.json").exists() else {}
        config = (meta.get("run") or {}).get("config")
        up_file = d / "prom_up_services.json"
        if config and up_file.exists():
            # Only the run's own pods: the export window starts before the reset, so pods of the previous run appear too.
            own = {pp["name"] for pp in meta.get("pods_at_start") or []}
            pt = d / "pod-timeline.jsonl"
            if pt.exists():
                own |= {pp["name"] for line in pt.read_text().splitlines() if line.strip()
                        for pp in json.loads(line)["pods"] if pp.get("app") == args.service}
            series = [r for r in json.loads(up_file.read_text())["data"]["result"] if r["metric"].get("pod") in own]
            per_pod = {}
            for r in series:
                per_pod.setdefault(r["metric"].get("pod"), set()).add(r["metric"].get("instance", "").rsplit(":", 1)[-1])
            rec = d / "prom_k2_received.json"
            dup = {}
            if rec.exists():
                for r in json.loads(rec.read_text())["data"]["result"]:
                    if r["metric"].get("pod") in own:
                        dup[r["metric"].get("pod")] = dup.get(r["metric"].get("pod"), 0) + 1
            ups = [float(v) for r in series for _, v in r["values"]]
            targets[d.name] = {"config": config, "ports_per_pod": {k: sorted(v) for k, v in per_pod.items()},
                               "one_target_per_pod": all(len(v) == 1 for v in per_pod.values()),
                               "received_series_per_pod_max": max(dup.values(), default=0),
                               "up_min": min(ups, default=None), "up_zero_samples": sum(1 for x in ups if x < 1)}
    port = str(s.cfg.get("metrics_port", 9464))
    t_runs = {k: v for k, v in targets.items() if v["config"] == "laju-mati-t"}
    res["targets"] = targets
    res["laju_mati_t"] = {"runs": sorted(t_runs), "only_metrics_port": all(all(ps == [port] for ps in v["ports_per_pod"].values())
                                                                           for v in t_runs.values()) if t_runs else None,
                          "one_target_per_pod": all(v["one_target_per_pod"] for v in t_runs.values()) if t_runs else None,
                          "no_duplicate_series": all(v["received_series_per_pod_max"] <= 1 for v in t_runs.values()) if t_runs else None,
                          "up_zero_samples": {k: v["up_zero_samples"] for k, v in t_runs.items()},
                          "laju_mati_up_zero_samples": {k: v["up_zero_samples"] for k, v in targets.items() if v["config"] == "laju-mati"}}
    res["no_behavior"] = {"hpas_seen": sorted(seen), "with_behavior": sorted(set(bad)), "pass": bool(seen) and not bad}
    res["pass"] = bool(res["signal_group"]["pass"] and res["no_behavior"]["pass"] and res["laju_mati_t"]["only_metrics_port"]
                       and res["laju_mati_t"]["one_target_per_pod"] and res["laju_mati_t"]["no_duplicate_series"])
    L.write_json(s.dir / "checks" / "static-topik-a.json", res)
    print(json.dumps({k: v for k, v in res.items() if k != "targets"}, indent=1))


def cpu_cores(text):
    """A Kubernetes CPU quantity (n, u, m or plain cores) in cores."""
    text = str(text)
    for suffix, scale in (("n", 1e-9), ("u", 1e-6), ("m", 1e-3)):
        if text.endswith(suffix):
            return float(text[:-1]) * scale
    return float(text)


def pod_metrics(service):
    """The service's pods in the Resource metrics API (metrics-server): timestamp, window and CPU usage (cores)."""
    sel = urllib.parse.quote(f"app={service}")
    try:
        data = json.loads(L.kubectl("get", "--raw", f"/apis/metrics.k8s.io/v1beta1/namespaces/{L.NAMESPACE}/pods"
                                    f"?labelSelector={sel}", timeout=30))
    except L.K2Error:
        return []
    return [{"pod": i["metadata"]["name"], "timestamp": i.get("timestamp"), "window": i.get("window"),
             "cpu": sum(cpu_cores(c["usage"]["cpu"]) for c in i.get("containers", []))} for i in data.get("items", [])]


def step_edges(raw, lo, hi):
    """Wall-clock times where the k6 rate crosses between the two step levels, with the direction: 5 s bins and a 30 s
    moving average, as in check_trigger (the steps are found in the k6 data, not from the nominal durations)."""
    import numpy as np
    starts = np.sort(np.asarray(raw["start"]))
    edges = np.arange(starts[0], starts[-1] + 5.0, 5.0)
    rate5 = np.histogram(starts, bins=np.append(edges, edges[-1] + 5.0))[0] / 5.0
    smooth = np.convolve(rate5, np.ones(6) / 6.0, mode="same")
    high = smooth > (lo + hi) / 2.0
    last = float(starts[-1]) - 30.0     # the fall to zero after the last step is not a step edge
    return [(float(edges[i]), "up" if high[i] else "down") for i in range(1, len(high))
            if high[i] != high[i - 1] and edges[i] < last]


def iso_ts(text):
    return datetime.fromisoformat(str(text).replace("Z", "+00:00")).timestamp()


def fresh_series(rows):
    """{series: [(poll ts, value)]} from the `fresh` poll rows: the HPA's CPU Resource and received-rate values, the
    Metrics API CPU of the pod(s) and the newest Metrics API timestamp."""
    out = {"resource": [], "received": [], "metrics_api_cpu": [], "metrics_api_timestamp": []}
    for r in rows:
        cur = r.get("current") or {}
        for key in ("resource", "received"):
            if cur.get(key) is not None:
                out[key].append((r["ts"], float(cur[key])))
        pm = [p for p in r.get("metrics_api") or [] if p.get("timestamp")]
        if pm:
            out["metrics_api_cpu"].append((r["ts"], sum(float(p["cpu"]) for p in pm)))
            out["metrics_api_timestamp"].append((r["ts"], max(iso_ts(p["timestamp"]) for p in pm)))
    return out


def fresh_summary(rows, edges):
    """Cek 17 numbers from the poll rows and the step edges (pure; descriptive, nothing is decided on them).
    Per series: the intervals between value changes (poll resolution 5 s), and per edge the lag to the first change
    and to the half-way point between the level before (last 45 s before the edge) and after (last 45 s before the
    next edge)."""
    import statistics as st_
    series = fresh_series(rows)
    t_end = rows[-1]["ts"] if rows else 0.0

    def changes(pts):
        return [t for (t, v), (_, prev) in zip(pts[1:], pts[:-1]) if v != prev]

    def level(pts, lo, hi):
        vals = [v for t, v in pts if lo <= t < hi]
        return st_.median(vals) if vals else None

    def stats(xs):
        return {"n": len(xs), "median": st_.median(xs), "min": min(xs), "max": max(xs)} if xs else {"n": 0}

    out = {}
    for key in ("resource", "received", "metrics_api_cpu"):
        pts = series[key]
        ch = changes(pts)
        per_edge = []
        for i, (t_e, direction) in enumerate(edges):
            t_next = edges[i + 1][0] if i + 1 < len(edges) else t_end
            before, after = level(pts, t_e - 45.0, t_e), level(pts, t_next - 45.0, t_next)
            first = next((t for t in ch if t >= t_e), None)
            half = None
            if before is not None and after is not None and after != before:
                mid, sign = (before + after) / 2.0, 1.0 if after > before else -1.0
                half = next((t for t, v in pts if t >= t_e and (v - mid) * sign >= 0), None)
            per_edge.append({"edge": direction, "before": before, "after": after,
                             "lag_first_change_s": None if first is None else round(first - t_e, 1),
                             "lag_half_s": None if half is None else round(half - t_e, 1)})
        out[key] = {"polls": len(pts), "changes": len(ch),
                    "change_interval_s": stats([round(b - a, 1) for a, b in zip(ch, ch[1:])]), "edges": per_edge}
    stamps = sorted({v for _, v in series["metrics_api_timestamp"]})
    out["metrics_api_timestamp"] = {"distinct": len(stamps),
                                    "interval_s": stats([round(b - a, 1) for a, b in zip(stamps, stamps[1:])])}
    out["metrics_api_window_s"] = stats([float(str(p["window"]).rstrip("s")) for r in rows
                                         for p in r.get("metrics_api") or [] if p.get("window")])
    return out


def check_fresh(s, args):
    """§23.8 butir 4 (cek 17), descriptive: freshness of the CPU Resource path and of the received-rate Pods path."""
    service = args.service
    c = float(s.svc(service).get("c_slo") or args.c_slo or 0)
    if not c:
        sys.exit("fresh: needs c_slo in k2-config.json or --c-slo (C_SLO of ladder round 1)")
    name = f"{service}-fresh"
    lo, hi = round(0.1 * c, 1), round(0.6 * c, 1)
    steps = [(lo, 150), (hi, 150), (lo, 150), (hi, 150)]

    def before():
        L.apply_yaml(L.render(L.TEMPLATES / "fresh-check.yaml", SERVICE=service))

    def poll():
        hpa = L.kjson("get", "hpa", name, "-n", L.NAMESPACE, check=False)
        st = hpa.get("status", {})
        res_cur = next((e["resource"].get("current", {}) for e in st.get("currentMetrics") or []
                        if e.get("type") == "Resource"), {})
        return {"current": current_metrics(st), "cpu_utilization_pct": res_cur.get("averageUtilization"),
                "n_current_metrics": len(st.get("currentMetrics") or []),
                "conditions": {c_["type"]: [c_["status"], c_.get("reason")] for c_ in st.get("conditions") or []},
                "replicas": st.get("currentReplicas"), "desired": st.get("desiredReplicas"),
                "metrics_api": pod_metrics(service),
                "adapter_received": custom_values("k2_http_requests_received_per_second", service)}

    out_dir = s.dir / "checks" / f"fresh-{L.SHORT[service]}"
    try:
        if not (args.reuse and (out_dir / "poll.json").exists()):
            # b1-mati: no shedding; both steps are below C, so nothing is shed and the pod never collapses.
            out_dir = k6_steps_run(s, service, steps, out_dir, before=before, poll=poll, config="b1-mati")
            L.write_json(out_dir / "hpa-events.json", L.kjson(
                "get", "events", "-n", L.NAMESPACE, "--field-selector",
                f"involvedObject.kind=HorizontalPodAutoscaler,involvedObject.name={name}", check=False))
    finally:
        if not args.reuse:
            L.kubectl("delete", "hpa", name, "-n", L.NAMESPACE, "--ignore-not-found", check=False)
    rows = json.loads((out_dir / "poll.json").read_text())
    edges = step_edges(k2_raw.load(out_dir), lo, hi)
    events = json.loads((out_dir / "hpa-events.json").read_text()) if (out_dir / "hpa-events.json").exists() else {}
    reasons = {}
    for e in events.get("items", []):
        reasons[e.get("reason")] = reasons.get(e.get("reason"), 0) + int(e.get("count") or 1)
    res = {"check": "fresh (cek 17, Part 23 §23.8 butir 4; descriptive)", "service": service,
           "label": s.cfg.get("data_label"), "steps_rps": [lo, hi, lo, hi], "edges": len(edges),
           "polls": len(rows), "polls_with_both_current_metrics": sum(1 for r in rows if len(r.get("current") or {}) == 2),
           "max_desired": max((r.get("desired") or 0) for r in rows) if rows else None,
           "conditions_last": rows[-1].get("conditions") if rows else None, "hpa_event_reasons": reasons,
           **fresh_summary(rows, edges)}
    L.write_json(s.dir / "checks" / f"fresh-check-{L.SHORT[service]}.json", res)
    print(json.dumps(res, indent=1))


BEHAVIOR_CONFIGS = ("cpu-mati", "cpu-hidup", "laju-hidup", "dilayani-hidup")   # templates cpu, h2p, h3-received, h3-served


def behavior_findings(objs):
    """{HPA name: {"behavior": bool, "tolerance": bool}} for HPA objects as the API server returned them."""
    return {o["metadata"]["name"]: {"behavior": bool(o.get("spec", {}).get("behavior")),
                                    "tolerance": "tolerance" in json.dumps(o.get("spec", {}))} for o in objs}


def check_behavior(s, args):
    """§23.8 butir 6 (cek 6) on the platform: no `behavior`/tolerance in any HPA of the design (R19)."""
    service = args.service
    objs = []
    for config in BEHAVIOR_CONFIGS:
        out = L.kubectl("apply", "--dry-run=server", "-o", "json", "-f", "-",
                        input_text=R.autoscaler_yaml(s, service, config))
        objs.append(json.loads(out))
    found = behavior_findings(objs)
    res = {"check": "behavior (cek 6, Part 23 §23.8 butir 6, R19; kubectl apply --dry-run=server)", "service": service,
           "label": s.cfg.get("data_label"), "configs": list(BEHAVIOR_CONFIGS), "hpas": found,
           "pass": len(found) == len(BEHAVIOR_CONFIGS) and not any(v["behavior"] or v["tolerance"] for v in found.values())}
    L.write_json(s.dir / "checks" / "behavior-topik-a.json", res)
    print(json.dumps(res, indent=1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dir", type=Path)
    ap.add_argument("check", choices=("arrival", "eprime", "h2p", "static", "trigger", "received", "static-a", "fresh",
                                      "behavior"))
    ap.add_argument("--c-slo", type=float, help="received, fresh: C when k2-config.json has none yet")
    ap.add_argument("--service", choices=L.SERVICES, default="shipping-rate-service")
    ap.add_argument("--reuse", action="store_true", help="arrival, trigger, fresh: analyse the data already in checks/ again")
    args = ap.parse_args()
    s = R.Session(args.dir)
    (s.dir / "checks").mkdir(exist_ok=True)
    if args.check not in ("static", "received", "static-a") and not args.reuse:
        s.check_cluster(need_rates=args.check != "fresh")    # cek 17 needs only C (ladder round 1)
    {"arrival": check_arrival, "eprime": check_eprime, "h2p": check_h2p, "static": check_static, "trigger": check_trigger,
     "received": check_received, "static-a": check_static_a, "fresh": check_fresh,
     "behavior": check_behavior}[args.check](s, args)


if __name__ == "__main__":
    main()
