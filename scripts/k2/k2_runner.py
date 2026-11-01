#!/usr/bin/env python3
"""
Kampanye 2 (K2) runner — five-configuration blocks, single runs and ladders (Part 19).

Usage (from the repository root, with kubectl pointing at the K2 cluster):
  scripts/k2/k2_runner.py DIR plan  --strata auth-service:spike,shipping-rate-service:spike \
                                    --blocks-per-stratum 1 --session S1 [--seed N]
  scripts/k2/k2_runner.py DIR run   [--max-runs N] [--no-repeat]
  scripts/k2/k2_runner.py DIR single --service S --config C --pattern P [--tag NAME] [--no-dq]
  scripts/k2/k2_runner.py DIR ladder --service S --rates "2,4,6" [--replicas N] [--step 2m]
                                     [--gap 30s] [--cpu-limit 1000m] [--max-inflight K] [--slots W]
                                     [--session L1]
  scripts/k2/k2_runner.py DIR transient --service S --config b1|b2 --peak X [--replicas N]
                                        [--max-inflight K] [--session L1]
Topik A (Part 23; k2-config.json "design": "topik-a", shipping only):
  scripts/k2/k2_runner.py DIR plan-topik-a --session S [--full N] [--full-start G] [--h3 N] [--lp2 N]
                                           [--campaign-seed C] [--served-off-count 3] [--full-total 10]
                                           [--lp2-configs a,b] [--seed N]
  ladder: --max-inflight 0 (round 1), --metrics-thread (round 1b, laju-mati-T), --sample-accept-queue
  single / transient: --config takes the topik A names (b1-mati, cpu-mati, laju-mati, laju-mati-t, b1-hidup,
  cpu-hidup, laju-hidup, dilayani-hidup, dilayani-mati); transient --config b1-mati|b1-hidup

DIR holds k2-config.json (session parameters, see thesis_blueprint/21-catatan-gerbang-k2.md §21.4)
and images.env (image references). Per run (Part 19 §19.3.10):
  reset: server/node versions recorded -> delete the service's autoscalers (wait for deletion, 60 s) ->
  [auth] pre-authenticate the test users against the OLD pods, count and TRUNCATE auth-db `sessions` ->
  delete the old Deployment -> RESET_WAIT 120 s
  configure: new Deployment (pod UIDs recorded), rollout status (180 s), autoscaler ->
  STABILIZE_WAIT 120 s -> random delay U(0, 15) s (seed in the plan) -> k6 Job (720 s scenario)
  collect: raw per-request data (md5 + gzip -t) -> EXPORT_WAIT 30 s -> Prometheus, objects,
  versions, CPU model per node, placement, metadata -> DQ1-DQ9 (scripts/k2/k2_dq.py)
A run that fails a DQ is repeated once at the end of its block (position recorded); the session
stops on the rules of Part 19 §19.3.11: every stop is immediate, and the interrupted block is
repeated whole in the next session plan (v0.8.3, M-5); B2 drift is a flag. A 5 s watcher records
pods, HPAs and ScaledObjects. Transients (K-1 a) are B1/B2 spike runs at a given peak, stored in
DIR/transients with the accept queue of every service pod sampled every 5 s.
"""

import argparse
import gzip
import hashlib
import json
import random
import subprocess
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import k2lib as L  # noqa: E402
import k2_dq  # noqa: E402

SCENARIO_SECONDS = {"spike": 720, "gradual": 720, "spike-tail": 1000}
K6_DONE_TIMEOUT = 1500
PREAUTH_TIMEOUT = 300
TOKENS_CM = "k6-k2-auth-tokens"
INFRA_NAMESPACES = ("monitoring", "keda")
DEPS_APPS = ("auth-db", "carrier-mock-service")


# ── Session configuration ─────────────────────────────────────────────────────

class Session:
    def __init__(self, results: Path):
        self.dir = results
        self.cfg = json.loads((results / "k2-config.json").read_text(encoding="utf-8"))
        self.images = L.read_env_file(results / "images.env")
        self.logfile = results / "k2-runner.log"
        w = self.cfg["waits"]
        self.reset_wait = int(w["reset_s"])
        self.stabilize_wait = int(w["stabilize_s"])
        self.export_wait = int(w["export_s"])
        self.delay_max = float(w["random_delay_max_s"])
        self.watch_interval = float(w["watch_interval_s"])

    def log(self, msg):
        L.log(msg, self.logfile)

    @property
    def design(self):
        return L.design(self.cfg)

    def check_cluster(self, need_rates=True):
        """The deployed carrier-mock scale must be the session's; run parameters must be filled."""
        dep = L.kjson("get", "deployment", "carrier-mock-service", "-n", L.NAMESPACE)
        env = {e["name"]: e.get("value") for e in dep["spec"]["template"]["spec"]["containers"][0].get("env", [])}
        if float(env.get("CARRIER_DELAY_SCALE", "nan")) != float(self.cfg["carrier_delay_scale"]):
            raise L.K2Error(f"carrier-mock CARRIER_DELAY_SCALE={env.get('CARRIER_DELAY_SCALE')} but the session "
                            f"config says {self.cfg['carrier_delay_scale']}; re-run install-stack.sh")
        if dep.get("status", {}).get("readyReplicas") != 5:
            raise L.K2Error("carrier-mock is not at 5 ready replicas")
        if need_rates:
            keys = ("l_star", "t_cpu_m", "base_rate", "peak_rate", "max_inflight", "b2_replicas")
            if self.design == "topik-a":   # one pod or HPA from one pod; no B2 (Part 23 §23.5.1)
                keys = ("c_slo", "l_star", "t_cpu_m", "base_rate", "peak_rate", "max_inflight")
            for service, sc in self.cfg["services"].items():
                missing = [k for k in keys if sc.get(k) in (None, "")]
                if missing:
                    raise L.K2Error(f"k2-config.json: {service} has no {missing} (filled from the ladder)")

    def svc(self, service):
        return self.cfg["services"][service]

    def image(self, service):
        key = {"auth-service": "AUTH_IMAGE", "shipping-rate-service": "SHIPPING_IMAGE"}[service]
        return self.images[key]


# ── Objects ───────────────────────────────────────────────────────────────────

def config_max_inflight(s: Session, service, config):
    """K of a configuration: topik A shedding off = 0, on = K of the session; K2 always K."""
    k = s.svc(service)["max_inflight"]
    if config in L.TOPIK_A:
        return k if L.TOPIK_A[config]["shedding"] else 0
    return k


def deployment_yaml(s: Session, service, config, run_label, replicas=None, cpu_limit=None,
                    max_inflight=None, slots=None, metrics_thread=None):
    sc = s.svc(service)
    if replicas is None:
        replicas = sc["b2_replicas"] if config == "b2" else 1
    values = dict(
        CONFIG=config, REPLICAS=replicas, RUN_LABEL=run_label, IMAGE=s.image(service),
        MAX_INFLIGHT=config_max_inflight(s, service, config) if max_inflight is None else max_inflight,
        CPU_REQUEST=s.cfg["cpu_request"], CPU_LIMIT=cpu_limit or s.cfg["cpu_limit"],
    )
    if service == "shipping-rate-service":
        values["BULKHEAD_SLOTS"] = sc["bulkhead_slots"] if slots is None else slots
        # Topik A laju-mati-T (R50): metrics from the daemon-thread server; everything else "service", port 0.
        if metrics_thread is None:
            metrics_thread = L.TOPIK_A.get(config, {}).get("metrics") == "thread"
        values["METRICS_MODE"] = "thread" if metrics_thread else "service"
        values["METRICS_PORT"] = int(s.cfg.get("metrics_port", 9464)) if metrics_thread else 0
    else:
        values["EXECUTOR_THREADS"] = sc.get("executor_threads", s.cfg.get("executor_threads", 12))
    return L.render(L.TEMPLATES / f"deployment-{service}.yaml", **values)


def autoscaler_yaml(s: Session, service, config, max_replicas=None):
    sc = s.svc(service)
    template = L.autoscaler_template(config)
    values = dict(SERVICE=service, MAX_REPLICAS=max_replicas or s.cfg["max_replicas"], CONFIG=config)
    if template in ("h2p", "cpu", "trigger-check"):
        values["T_CPU_M"] = sc["t_cpu_m"]
    if template != "h2p":
        values["L_STAR"] = sc["l_star"]
    return L.render(L.TEMPLATES / f"{template}.yaml", **values)


def autoscaler_objects(service, design="k2"):
    """(kind, name) of every autoscaler the design may create for the service, incl. KEDA's HPA (K2 only; topik A
    installs no KEDA, so there is no ScaledObject resource type to ask for)."""
    if design == "topik-a":
        return [("hpa", f"{service}-{h}") for h in L.TOPIK_A_HPAS]
    return [("hpa", f"{service}-h2p"), ("hpa", f"{service}-h3"),
            ("scaledobject", f"{service}-k1"), ("hpa", f"keda-hpa-{service}-k1")]


def delete_autoscalers(s: Session, service):
    for kind, name in autoscaler_objects(service, s.design):
        L.kubectl("delete", kind, name, "-n", L.NAMESPACE, "--ignore-not-found", "--wait=false", check=False)
    ok = all(L.wait_deleted(kind, name, 60) for kind, name in autoscaler_objects(service, s.design))
    if not ok:
        raise L.K2Error(f"autoscalers of {service} still present after 60 s")


def delete_k6_jobs(service=None):
    """All k6 Jobs (campaign runs start from a clean namespace), or only the service's (kind checks)."""
    selector = "app=k6" if service is None else f"app=k6,target={service}"
    L.kubectl("delete", "jobs", "-n", L.NAMESPACE, "-l", selector, "--ignore-not-found", "--wait=true",
              check=False, timeout=180)


def k6_job_yaml(s: Session, service, job_name, env: dict, template=None):
    docs = L.load_k6_documents()
    base = template or ("k6-k2-auth" if service == "auth-service" else "k6-k2-shipping")
    doc = docs[base]
    doc = doc.replace(f"  name: {base}\n", f"  name: {job_name}\n", 1).replace("  suspend: true\n", "  suspend: false\n", 1)
    full_env = {"REQUEST_TIMEOUT": s.cfg["request_timeout"], "VU_FACTOR": s.cfg["vu_factor"]}
    full_env.update(env)
    doc = L.env_override(doc, full_env)
    req, lim = s.cfg["k6_resources"]["requests"], s.cfg["k6_resources"]["limits"]
    doc = doc.replace('              cpu: "1000m"\n              memory: "1Gi"\n',
                      f'              cpu: "{req["cpu"]}"\n              memory: "{req["memory"]}"\n', 1)
    doc = doc.replace('              cpu: "2000m"\n              memory: "4Gi"\n',
                      f'              cpu: "{lim["cpu"]}"\n              memory: "{lim["memory"]}"\n', 1)
    return doc


def apply_k6_configmaps():
    docs = L.load_k6_documents()
    for name in ("k6-k2-common", "k6-k2-auth-script", "k6-k2-shipping-script"):
        L.apply_yaml(docs[name])


def job_pod(job_name):
    pods = L.kjson("get", "pods", "-n", L.NAMESPACE, "-l", f"job-name={job_name}").get("items", [])
    return pods[0]["metadata"]["name"] if pods else None


def job_conditions(job_name):
    job = L.kjson("get", "job", job_name, "-n", L.NAMESPACE, check=False)
    return {c["type"]: c["status"] for c in job.get("status", {}).get("conditions", []) or []}


# ── Pre-authentication (auth) ─────────────────────────────────────────────────

def preauth_tokens(s: Session, retry=True):
    """Log the test users in against the CURRENT auth pods; tokens -> ConfigMap for the k6 Job."""
    L.kubectl("delete", "configmap", TOKENS_CM, "-n", L.NAMESPACE, "--ignore-not-found", check=False)
    apply_k6_configmaps()
    job = "k6-k2-auth-preauth-run"
    L.kubectl("delete", "job", job, "-n", L.NAMESPACE, "--ignore-not-found", "--wait=true", check=False)
    docs = L.load_k6_documents()
    doc = docs["k6-k2-auth-preauth"].replace("  name: k6-k2-auth-preauth\n", f"  name: {job}\n", 1)
    doc = doc.replace("  suspend: true\n", "  suspend: false\n", 1)
    doc = L.env_override(doc, {"NUM_TEST_USERS": s.cfg["num_test_users"]})
    L.apply_yaml(doc)
    deadline = L.now() + PREAUTH_TIMEOUT
    while L.now() < deadline:
        conds = job_conditions(job)
        if conds.get("Complete") == "True" or conds.get("Failed") == "True":
            break
        time.sleep(3)
    pod = job_pod(job)
    logs = L.kubectl("logs", pod, "-n", L.NAMESPACE, check=False) if pod else ""
    L.kubectl("delete", "job", job, "-n", L.NAMESPACE, "--ignore-not-found", check=False)
    line = next((ln for ln in logs.splitlines() if ln.startswith("PREAUTH_TOKENS ")), "")
    tokens = json.loads(line[len("PREAUTH_TOKENS "):]) if line else []
    if not tokens and retry:
        # auth-db keeps its data in an emptyDir: after an auth-db restart the tables only come back
        # when auth-service starts (create_all in its lifespan). Restart the old pods once and retry;
        # login-first then re-registers the users (found in kind 2026-10-21, Part 21 §21.6).
        L.kubectl("rollout", "restart", "deployment/auth-service", "-n", L.NAMESPACE)
        L.kubectl("rollout", "status", "deployment/auth-service", "-n", L.NAMESPACE, "--timeout=180s", timeout=200)
        return preauth_tokens(s, retry=False)
    if not tokens:
        raise L.K2Error("pre-authentication produced no tokens")
    cm = {"apiVersion": "v1", "kind": "ConfigMap",
          "metadata": {"name": TOKENS_CM, "namespace": L.NAMESPACE},
          "data": {"tokens.json": json.dumps(tokens)}}
    L.kubectl("apply", "-f", "-", input_text=json.dumps(cm))
    return len(tokens)


def ensure_auth_pods_for_preauth(s: Session):
    """The first auth run of a session needs pods to log in against: a 1-replica B1 Deployment."""
    ready = L.kjson("get", "deployment", "auth-service", "-n", L.NAMESPACE, check=False)
    if ready.get("status", {}).get("readyReplicas"):
        return False
    L.apply_yaml(deployment_yaml(s, "auth-service", "b1", "preauth-warmup"))
    L.kubectl("rollout", "status", "deployment/auth-service", "-n", L.NAMESPACE, "--timeout=180s", timeout=200)
    return True


def truncate_auth_sessions():
    """m-1 (2026-10-22): every login inserts a `sessions` row; count and empty the table at the reset so
    every auth run starts from the same table size (/auth/me uses the JWT only, so tokens stay valid)."""
    sql = "SELECT count(*) FROM sessions; TRUNCATE sessions;"
    out = L.kubectl("exec", "auth-db-0", "-n", L.NAMESPACE, "--", "sh", "-c",
                    f'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -tAc "{sql}"', check=False)
    first = (out or "").strip().splitlines()[:1]
    try:
        return {"sessions_rows_before": int(first[0])}
    except (IndexError, ValueError):
        return {"sessions_rows_before": None, "error": (out or "")[:200]}


def server_versions():
    """M-6: Kubernetes server and kubelet versions, compared with the end of the run by DQ8."""
    v = L.kjson("version")
    return {"server": (v.get("serverVersion") or {}).get("gitVersion"),
            "kubelets": sorted({n["status"]["nodeInfo"].get("kubeletVersion")
                                for n in L.kjson("get", "nodes").get("items", [])})}


def executor_threads(service):
    """m-2: os.cpu_count() and the fixed thread count seen inside the first service pod."""
    pods = L.kjson("get", "pods", "-n", L.NAMESPACE, "-l", f"app={service}").get("items", [])
    if not pods:
        return None
    out = L.kubectl("exec", pods[0]["metadata"]["name"], "-n", L.NAMESPACE, "--", "python", "-c",
                    "import os; print(os.cpu_count(), os.getenv('ASYNC_EXECUTOR_THREADS', ''))", check=False)
    parts = (out or "").split()
    return {"cpu_count": int(parts[0]) if parts and parts[0].isdigit() else None,
            "configured": parts[1] if len(parts) > 1 else None}


PORTS = {"auth-service": 8001, "shipping-rate-service": 8006}


def accept_queue_sample(service):
    """K-1 (a): per service pod, the accept queue of the listening socket (rx_queue of the LISTEN row in
    /proc/net/tcp*, read inside the pod's network namespace) and TcpExt ListenOverflows/ListenDrops.
    node-exporter reads the host network namespace and does not see the pod sockets."""
    rows = []
    port = f"{PORTS[service]:04X}"
    for p in L.kjson("get", "pods", "-n", L.NAMESPACE, "-l", f"app={service}").get("items", []):
        name = p["metadata"]["name"]
        out = L.kubectl("exec", name, "-n", L.NAMESPACE, "--", "cat", "/proc/net/tcp", "/proc/net/tcp6",
                        "/proc/net/netstat", check=False, timeout=20) or ""
        recv_q, ext = 0, {}
        lines = out.splitlines()
        for ln in lines:
            f = ln.split()
            if len(f) > 4 and f[1].endswith(":" + port) and f[3] == "0A":
                recv_q = max(recv_q, int(f[4].split(":")[1], 16))
        for a, b in zip(lines, lines[1:]):
            if a.startswith("TcpExt:") and b.startswith("TcpExt:"):
                ext = dict(zip(a.split()[1:], (int(x) for x in b.split()[1:])))
        rows.append({"ts": L.now(), "pod": name, "max_recv_q": recv_q,
                     "listen_overflows": ext.get("ListenOverflows"), "listen_drops": ext.get("ListenDrops")})
    return rows


def accept_queue_sampler(service, path: Path, stop: threading.Event, interval=5.0):
    with open(path, "a", encoding="utf-8") as fh:
        while not stop.is_set():
            try:
                for row in accept_queue_sample(service):
                    fh.write(json.dumps(row) + "\n")
                fh.flush()
            except Exception:  # noqa: BLE001 - diagnostics only, never fails the run
                pass
            stop.wait(interval)


# ── Watcher ───────────────────────────────────────────────────────────────────

class Watcher(threading.Thread):
    """Every interval: pods + HPAs + ScaledObjects in ecommerce; every 3rd tick: pods on `sut`."""

    def __init__(self, run_dir: Path, interval: float, sut_nodes, keda=True):
        super().__init__(daemon=True)
        self.run_dir, self.interval, self.sut_nodes, self.keda = run_dir, interval, sut_nodes, keda
        self.stop_event = threading.Event()
        self.errors = 0

    def run(self):
        tick = 0
        while not self.stop_event.is_set():
            t = L.now()
            try:
                pods = L.kjson("get", "pods", "-n", L.NAMESPACE, timeout=30).get("items", [])
                L.append_jsonl(self.run_dir / "pod-timeline.jsonl",
                               {"ts": t, "pods": [L.pod_summary(p) for p in pods
                                                  if (p["metadata"].get("labels") or {}).get("app") != "k6"]})
                hpas = L.kjson("get", "hpa", "-n", L.NAMESPACE, timeout=30).get("items", [])
                L.append_jsonl(self.run_dir / "hpa-timeline.jsonl",
                               {"ts": t, "hpas": [L.hpa_summary(h) for h in hpas]})
                sos = L.kjson("get", "scaledobjects", "-n", L.NAMESPACE, timeout=30).get("items", []) if self.keda else []
                if sos:
                    L.append_jsonl(self.run_dir / "scaledobject-timeline.jsonl",
                                   {"ts": t, "scaledobjects": [{"name": o["metadata"]["name"],
                                                                "conditions": o.get("status", {}).get("conditions"),
                                                                "hpa": o.get("status", {}).get("hpaName")}
                                                               for o in sos]})
                if tick % 3 == 0:
                    for node in self.sut_nodes:
                        on_node = L.kjson("get", "pods", "-A", "--field-selector", f"spec.nodeName={node}",
                                          timeout=30).get("items", [])
                        L.append_jsonl(self.run_dir / "sut-pods.jsonl",
                                       {"ts": t, "node": node, "pods": [L.pod_summary(p) for p in on_node]})
            except Exception as exc:  # keep watching; a gap is visible in the timeline
                self.errors += 1
                L.append_jsonl(self.run_dir / "watcher-errors.jsonl", {"ts": t, "error": str(exc)[:300]})
            tick += 1
            self.stop_event.wait(max(0.0, self.interval - (L.now() - t)))

    def stop(self):
        self.stop_event.set()
        self.join(timeout=60)


# ── Cluster facts recorded per run ────────────────────────────────────────────

def pool_nodes(pool):
    nodes = L.kjson("get", "nodes", "-l", f"k2-pool={pool}").get("items", [])
    return [n["metadata"]["name"] for n in nodes]


def cpu_info_per_node():
    """CPU model and threads per core per node, read from /proc/cpuinfo inside the node-exporter pod."""
    out = {}
    pods = L.kjson("get", "pods", "-n", "monitoring", "-l", "app.kubernetes.io/name=prometheus-node-exporter").get("items", [])
    for pod in pods:
        node = pod["spec"].get("nodeName")
        text = L.kubectl("exec", "-n", "monitoring", pod["metadata"]["name"], "--", "cat", "/proc/cpuinfo",
                         check=False, timeout=30)
        models, siblings, cores, procs = set(), set(), set(), 0
        for line in text.splitlines():
            key, _, value = line.partition(":")
            key, value = key.strip(), value.strip()
            if key == "processor":
                procs += 1
            elif key == "model name":
                models.add(value)
            elif key == "siblings":
                siblings.add(value)
            elif key == "cpu cores":
                cores.add(value)
        tpc = None
        if len(siblings) == 1 and len(cores) == 1 and int(next(iter(cores))) > 0:
            tpc = int(next(iter(siblings))) // int(next(iter(cores)))
        labels = L.kjson("get", "node", node)["metadata"].get("labels", {})
        out[node] = {"pool": labels.get("k2-pool"),
                     "machine_type": labels.get("node.kubernetes.io/instance-type"),
                     "model_name": sorted(models), "processors": procs, "threads_per_core": tpc}
    return out


def infra_snapshot(design="k2"):
    """Pods of the metric path and the dependencies: uid + restarts, for DQ5. Topik A adds the CPU-mati metric path
    (metrics-server / gke-metrics-agent in kube-system; owner decision 2026-10-28, Part 24 G-3)."""
    snap = []
    for ns in INFRA_NAMESPACES:
        snap += [L.pod_summary(p) for p in L.kjson("get", "pods", "-n", ns).get("items", [])]
    for app in DEPS_APPS:
        snap += [L.pod_summary(p) for p in L.kjson("get", "pods", "-n", L.NAMESPACE, "-l", f"app={app}").get("items", [])]
    if design == "topik-a":
        snap += [L.pod_summary(p) for p in L.kjson("get", "pods", "-n", L.TOPIK_A_METRIC_PATH_NS).get("items", [])
                 if p["metadata"]["name"].startswith(L.TOPIK_A_METRIC_PATH_PREFIXES)]
    return snap


def versions():
    v = {"kubernetes": L.kjson("version"), "nodes": [], "helm": [], "images": []}
    for n in L.kjson("get", "nodes").get("items", []):
        info = n["status"]["nodeInfo"]
        v["nodes"].append({"name": n["metadata"]["name"],
                           "pool": n["metadata"].get("labels", {}).get("k2-pool"),
                           "kubelet": info.get("kubeletVersion"), "os": info.get("osImage"),
                           "kernel": info.get("kernelVersion"), "runtime": info.get("containerRuntimeVersion"),
                           "allocatable": n["status"].get("allocatable"),
                           "boot_disk": {k: v2 for k, v2 in n["metadata"].get("labels", {}).items()
                                         if "disk" in k or "image" in k}})
    try:
        v["helm"] = json.loads(subprocess.run(["helm", "list", "-A", "-o", "json"], capture_output=True,
                                              text=True, timeout=60).stdout or "[]")
    except Exception as exc:
        v["helm"] = [{"error": str(exc)}]
    seen = set()
    for ns in (*INFRA_NAMESPACES, L.NAMESPACE, "kube-system"):
        for p in L.kjson("get", "pods", "-n", ns).get("items", []):
            for c in p.get("status", {}).get("containerStatuses", []) or []:
                key = (ns, c.get("image"), c.get("imageID"))
                if key not in seen:
                    seen.add(key)
                    v["images"].append({"ns": ns, "image": c.get("image"), "imageID": c.get("imageID")})
    try:
        v["prometheus_build"] = [r["metric"] for r in L.prom_query("prometheus_build_info")]
        v["prometheus_rule_groups"] = [{"name": g["name"], "interval": g["interval"],
                                        "rules": [{"name": r["name"], "query": r["query"]} for r in g["rules"]]}
                                       for g in L.prom_get("/api/v1/rules", {})["data"]["groups"]]
    except Exception as exc:
        v["prometheus_build"] = [{"error": str(exc)}]
    return v


# ── Raw data and exports ──────────────────────────────────────────────────────

def wait_k6_done(job_name, timeout):
    deadline = L.now() + timeout
    pod = None
    while L.now() < deadline:
        pod = pod or job_pod(job_name)
        if pod:
            phase = L.kjson("get", "pod", pod, "-n", L.NAMESPACE, check=False).get("status", {}).get("phase")
            if phase == "Running":
                rc = subprocess.run(["kubectl", "exec", "-n", L.NAMESPACE, pod, "-c", "k6", "--", "sh", "-c",
                                     "test -f /results/.k6-done"], capture_output=True)
                if rc.returncode == 0:
                    return pod
            elif phase in ("Succeeded", "Failed"):
                raise L.K2Error(f"k6 pod {pod} ended ({phase}) before the raw data was fetched")
        if job_conditions(job_name).get("Failed") == "True":
            raise L.K2Error(f"k6 job {job_name} failed")
        time.sleep(10)
    raise L.K2Error(f"k6 did not finish within {timeout} s")


def fetch_raw(pod, run_dir: Path) -> dict:
    raw = run_dir / "k6-results.json.gz"
    result = {"raw_ok": False}
    for attempt in range(1, 4):
        data = L.kubectl("exec", "-n", L.NAMESPACE, pod, "-c", "k6", "--", "cat", "/results/results.json.gz",
                         binary=True, check=False, timeout=600)
        raw.write_bytes(data)
        remote = L.kubectl("exec", "-n", L.NAMESPACE, pod, "-c", "k6", "--", "cat",
                           "/results/results.json.gz.md5", check=False).split()
        local = hashlib.md5(data).hexdigest()
        gzip_ok = subprocess.run(["gzip", "-t", str(raw)], capture_output=True).returncode == 0
        result.update(attempt=attempt, remote_md5=remote[0] if remote else None, local_md5=local,
                      gzip_ok=gzip_ok, bytes=len(data))
        if remote and remote[0] == local and gzip_ok:
            result["raw_ok"] = True
            break
        time.sleep(5)
    log = L.kubectl("exec", "-n", L.NAMESPACE, pod, "-c", "k6", "--", "cat", "/results/k6.log",
                    binary=True, check=False, timeout=600)
    (run_dir / "k6-console.log").write_bytes(log)
    rc = L.kubectl("exec", "-n", L.NAMESPACE, pod, "-c", "k6", "--", "cat", "/results/k6-exit-code", check=False).strip()
    result["k6_exit_code"] = int(rc) if rc.isdigit() else None
    L.kubectl("exec", "-n", L.NAMESPACE, pod, "-c", "k6", "--", "sh", "-c", "touch /results/.fetched", check=False)
    (run_dir / "k6-results.json.gz.md5").write_text(f"{result.get('local_md5')}  k6-results.json.gz\n")
    return result


def finish_job_logs(job_name, pod, run_dir: Path):
    deadline = L.now() + 120
    while L.now() < deadline:
        conds = job_conditions(job_name)
        if conds.get("Complete") == "True" or conds.get("Failed") == "True":
            break
        time.sleep(3)
    (run_dir / "k6-output.log").write_text(L.kubectl("logs", pod, "-n", L.NAMESPACE, "-c", "k6", check=False),
                                           encoding="utf-8")


def export_queries(service, design="k2"):
    svc, ns = service, L.NAMESPACE
    pods = f'pod=~"{svc}-.*"'
    extra = {}
    if design == "topik-a":
        # Part 23 §23.5.1, §23.5.5: the received and completed signals per pod, the raw counters (exact counts for
        # the kind checks of §23.12 butir 5) and the scrape duration of the service target (H5 mechanism).
        extra = {
            "k2_received": f'k2:http_requests_received:rate1m{{job="{svc}"}}',
            "k2_received_total": f'sum(k2:http_requests_received:rate1m{{job="{svc}"}})',
            "received_counter": f'sum by (pod) (http_requests_received_total{{job="{svc}"}})',
            "served_counter": f'sum by (pod) (http_requests_total{{job="{svc}",handler!~"/metrics|/ready|/health.*"}})',
            "shed_counter": f'sum by (pod) (http_requests_shed_total{{job="{svc}"}})',
            "scrape_duration": f'scrape_duration_seconds{{job="{svc}"}}',
        }
    return extra | {
        # The three autoscaling signals exactly as recorded (check 2; the per-pod series H2p/H3 read).
        "k2_arrived": f'k2:http_requests_arrived:rate1m{{job="{svc}"}}',
        "k2_cpu_ready": f'k2:container_cpu_usage_cores:rate1m_ready{{{pods}}}',
        "k2_arrived_total": f'sum(k2:http_requests_arrived:rate1m{{job="{svc}"}})',
        "k2_cpu_all": f'k2:container_cpu_usage_cores:rate1m{{{pods}}}',
        "k2_cpu_ready_minonly": f'k2:container_cpu_usage_cores:rate1m_ready_minonly{{{pods}}}',
        "k2_served": f'k2:http_requests_served:rate1m{{job="{svc}"}}',
        "k2_shed": f'k2:http_requests_shed:rate1m{{job="{svc}"}}',
        "handlers": f'sum by (handler, status) (rate(http_requests_total{{job="{svc}"}}[1m]))',
        "inflight": f'max by (pod) (http_requests_inflight{{job="{svc}"}})',
        "bulkhead_in_use": f'max by (pod) (bulkhead_slots_in_use{{job="{svc}"}})',
        "bulkhead_waiting": f'max by (pod) (bulkhead_waiting{{job="{svc}"}})',
        "cpu_throttled_ratio": (f'sum by (pod) (rate(container_cpu_cfs_throttled_periods_total{{namespace="{ns}",container="{svc}"}}[1m]))'
                                f' / sum by (pod) (rate(container_cpu_cfs_periods_total{{namespace="{ns}",container="{svc}"}}[1m]))'),
        "pod_ready": f'kube_pod_status_ready{{namespace="{ns}",condition="true",{pods}}}',
        "pod_ready_time": f'kube_pod_status_ready_time{{namespace="{ns}",{pods}}}',
        "up_services": f'up{{job="{svc}"}}',
        "up_all": 'up',
        "deps_cpu": f'sum by (pod, container) (rate(container_cpu_usage_seconds_total{{namespace="{ns}",container=~"carrier-mock-service|postgres"}}[1m]))',
        "deps_throttled_ratio": (f'sum by (pod) (rate(container_cpu_cfs_throttled_periods_total{{namespace="{ns}",container=~"carrier-mock-service|postgres"}}[1m]))'
                                 f' / sum by (pod) (rate(container_cpu_cfs_periods_total{{namespace="{ns}",container=~"carrier-mock-service|postgres"}}[1m]))'),
        "k6_cpu": f'sum by (pod) (rate(container_cpu_usage_seconds_total{{namespace="{ns}",container="k6"}}[1m]))',
        "k6_throttled_ratio": (f'sum by (pod) (rate(container_cpu_cfs_throttled_periods_total{{namespace="{ns}",container="k6"}}[1m]))'
                               f' / sum by (pod) (rate(container_cpu_cfs_periods_total{{namespace="{ns}",container="k6"}}[1m]))'),
        "k6_memory": f'max by (pod) (container_memory_working_set_bytes{{namespace="{ns}",container="k6"}})',
        "metric_path_cpu": 'sum by (namespace, pod, container) (rate(container_cpu_usage_seconds_total{namespace=~"monitoring|keda",container!=""}[1m]))',
        "metric_path_memory": 'max by (namespace, pod, container) (container_memory_working_set_bytes{namespace=~"monitoring|keda",container!=""})',
        "restarts": 'kube_pod_container_status_restarts_total{namespace=~"monitoring|keda|ecommerce"}',
        "node_steal": 'sum by (node) (rate(node_cpu_seconds_total{mode="steal"}[1m]))',
        "node_cpu_busy": 'sum by (node) (rate(node_cpu_seconds_total{mode!~"idle|iowait|steal"}[1m]))',
        "node_cpu_info": 'count by (node, model_name) (node_cpu_info)',
        "hpa_desired": f'kube_horizontalpodautoscaler_status_desired_replicas{{namespace="{ns}"}}',
        "hpa_current": f'kube_horizontalpodautoscaler_status_current_replicas{{namespace="{ns}"}}',
        "deployment_replicas": f'kube_deployment_status_replicas{{namespace="{ns}",deployment="{svc}"}}',
        "rule_group_interval": 'prometheus_rule_group_interval_seconds',
        "rule_group_last_duration": 'prometheus_rule_group_last_duration_seconds',
        "rule_group_last_evaluation": 'prometheus_rule_group_last_evaluation_timestamp_seconds',
    }


def export_prometheus(service, run_dir: Path, start: float, end: float, design="k2") -> dict:
    status = {}
    for name, expr in export_queries(service, design).items():
        try:
            data = L.prom_range(expr, start, end, step=5)
            L.write_json(run_dir / f"prom_{name}.json", data)
            status[name] = len(data["data"]["result"])
        except Exception as exc:
            status[name] = f"error: {exc}"[:200]
    return status


def export_events(run_dir: Path, since: float):
    events = L.kjson("get", "events", "-n", L.NAMESPACE).get("items", [])
    keep = []
    for e in events:
        t = L.parse_k8s_time(e.get("lastTimestamp") or e.get("eventTime") or (e.get("metadata") or {}).get("creationTimestamp"))
        if t is not None and t >= since:
            keep.append({"t": t, "type": e.get("type"), "reason": e.get("reason"),
                         "object": f'{e["involvedObject"].get("kind")}/{e["involvedObject"].get("name")}',
                         "message": e.get("message"), "count": e.get("count")})
    L.write_json(run_dir / "k8s-events.json", sorted(keep, key=lambda x: x["t"]))


def export_objects(service, run_dir: Path, design="k2"):
    objs = {}
    for kind, name in [("deployment", service), *autoscaler_objects(service, design)]:
        o = L.kjson("get", kind, name, "-n", L.NAMESPACE, check=False)
        if o:
            o.get("metadata", {}).pop("managedFields", None)
            objs[f"{kind}/{name}"] = o
    L.write_json(run_dir / "objects.json", objs)


# ── One run ───────────────────────────────────────────────────────────────────

def k6_env(s: Session, service, pattern, inject=None, peak_rate=None):
    """peak_rate: the run's own lambda_p (topik A lambda_p2 blocks, Part 23 §23.5.6 A); else the session's."""
    sc = s.svc(service)
    inject = inject or {}
    env = {"PATTERN": pattern, "BASE_RATE": inject.get("base_rate", sc["base_rate"]),
           "PEAK_RATE": inject.get("peak_rate", sc["peak_rate"] if peak_rate is None else peak_rate)}
    if "vu_factor" in inject:
        env["VU_FACTOR"] = inject["vu_factor"]
    if service == "auth-service":
        env["NUM_TEST_USERS"] = s.cfg["num_test_users"]
    return env


# ── Fault injection for the live negative tests of DQ1-DQ7 (gate 3 only, never in a campaign) ──

FOREIGN_POD = "k2-dq4-foreign"


def inject_faults(s: Session, inject: dict, after_s: float, stop: threading.Event, log: list):
    """At k6 t ~ after_s: a foreign pod on `sut` (DQ4) and/or a prometheus-adapter restart (DQ5)."""
    if stop.wait(after_s):
        return
    if inject.get("foreign_pod"):
        pod = {"apiVersion": "v1", "kind": "Pod", "metadata": {"name": FOREIGN_POD, "namespace": "default"},
               "spec": {"nodeSelector": {"k2-pool": "sut"},
                        "tolerations": [{"key": "k2-pool", "operator": "Equal", "value": "sut", "effect": "NoSchedule"}],
                        "containers": [{"name": "sleep", "image": s.images["CARRIER_IMAGE"], "imagePullPolicy": "IfNotPresent",
                                        "command": ["sleep", "infinity"],
                                        "resources": {"requests": {"cpu": "10m", "memory": "16Mi"}}}]}}
        L.kubectl("apply", "-f", "-", input_text=json.dumps(pod))
        log.append({"t": L.now(), "fault": "foreign pod on sut"})
    if inject.get("restart_adapter"):
        L.kubectl("rollout", "restart", "deployment/prometheus-adapter", "-n", "monitoring")
        log.append({"t": L.now(), "fault": "prometheus-adapter restarted"})


def execute_run(s: Session, run: dict, run_dir: Path, dq=True) -> dict:
    """One run; the watcher thread is always stopped, also when a step fails."""
    holder = {}
    try:
        return _execute_run(s, run, run_dir, dq, holder)
    finally:
        if holder.get("watcher") is not None:
            holder["watcher"].stop()


def _execute_run(s: Session, run: dict, run_dir: Path, dq, holder) -> dict:
    service, config, pattern = run["service"], run["config"], run["pattern"]
    run_dir.mkdir(parents=True, exist_ok=True)
    meta = {"run": run, "label": s.cfg.get("data_label"), "platform": s.cfg.get("platform"),
            "session": run.get("session"), "params": {"service": s.svc(service), "cfg": {
                k: s.cfg[k] for k in ("slo_ms", "request_timeout", "vu_factor", "max_replicas", "cpu_request",
                                      "cpu_limit", "carrier_delay_scale", "waits")}},
            "images": s.images, "timings": {}}
    if s.design == "topik-a":
        meta.update(design="topik-a", metrics_port=s.cfg.get("metrics_port", 9464),
                    topik_a=L.TOPIK_A.get(config), block_type=run.get("block_type"))
    T = meta["timings"]
    T["start"] = L.now()
    s.log(f"run {run['run_id']} ({service} {config} {pattern}) -> {run_dir}")
    sut_nodes = pool_nodes("sut")
    meta["versions_start"] = server_versions()

    delete_k6_jobs()
    L.write_json(run_dir / "cpu-info.json", cpu_info_per_node())
    infra_before = infra_snapshot(s.design)

    # Reset (Part 19 §19.3.10). The other service leaves `sut` entirely (DQ4: only the run's test pods).
    for other in L.SERVICES:
        if other != service:
            delete_autoscalers(s, other)
            L.kubectl("delete", "deployment", other, "-n", L.NAMESPACE, "--ignore-not-found", "--wait=false", check=False)
            if not L.wait_pods_gone(f"app={other}", 180):
                raise L.K2Error(f"{other} pods still present after 180 s")
    delete_autoscalers(s, service)
    T["autoscalers_deleted"] = L.now()
    if service == "auth-service":
        meta["preauth_warmup_deployment"] = ensure_auth_pods_for_preauth(s)
        meta["preauth_tokens"] = preauth_tokens(s)
        T["preauth_done"] = L.now()
        meta["auth_db"] = truncate_auth_sessions()
    L.kubectl("delete", "deployment", service, "-n", L.NAMESPACE, "--ignore-not-found", "--wait=false", check=False)
    if not L.wait_pods_gone(f"app={service}", 180):
        raise L.K2Error(f"old {service} pods still present after 180 s")
    T["old_pods_gone"] = L.now()
    s.log(f"  RESET_WAIT {s.reset_wait} s")
    time.sleep(s.reset_wait)
    T["reset_wait_end"] = L.now()

    # Configure.
    run_label = run["run_id"][:63].strip("-.")
    L.apply_yaml(deployment_yaml(s, service, config, run_label, replicas=run.get("replicas"),
                                 max_inflight=run.get("max_inflight")))
    L.kubectl("rollout", "status", f"deployment/{service}", "-n", L.NAMESPACE, "--timeout=180s", timeout=200)
    T["deployment_ready"] = L.now()
    watcher = Watcher(run_dir, s.watch_interval, sut_nodes, keda=s.design != "topik-a")
    watcher.start()
    holder["watcher"] = watcher
    meta["pods_at_start"] = [L.pod_summary(p) for p in
                             L.kjson("get", "pods", "-n", L.NAMESPACE, "-l", f"app={service}").get("items", [])]
    if service == "auth-service":
        meta["executor_threads"] = executor_threads(service)
    sc = s.svc(service)
    # max_inflight 0 (shedding off) is a value, not "unset".
    meta.update(replicas=run.get("replicas") or (sc["b2_replicas"] if config == "b2" else 1),
                max_inflight=(run["max_inflight"] if run.get("max_inflight") is not None
                              else config_max_inflight(s, service, config)),
                base_rate=(run.get("inject") or {}).get("base_rate", sc["base_rate"]),
                peak_rate=(run.get("inject") or {}).get("peak_rate", run.get("peak_rate") or sc["peak_rate"]))
    inject = run.get("inject") or {}
    if inject:
        meta["inject"] = inject
    if L.is_autoscaled(config):
        L.apply_yaml(autoscaler_yaml(s, service, config, inject.get("max_replicas")))
        T["autoscaler_applied"] = L.now()
    s.log(f"  STABILIZE_WAIT {s.stabilize_wait} s")
    time.sleep(s.stabilize_wait)
    T["stabilize_end"] = L.now()
    expected = meta["replicas"]
    ready = L.kjson("get", "deployment", service, "-n", L.NAMESPACE).get("status", {}).get("readyReplicas", 0)
    meta["replicas_before_load"] = {"expected": expected, "ready": ready}

    delay = float(run["delay_s"])
    s.log(f"  random delay {delay:.3f} s")
    time.sleep(delay)
    T["delay_end"] = L.now()

    # Load.
    job = f"k6-k2-{run_label}"[:63].rstrip("-")
    apply_k6_configmaps()
    L.apply_yaml(k6_job_yaml(s, service, job, k6_env(s, service, pattern, inject, run.get("peak_rate"))))
    T["k6_job_created"] = L.now()
    fault_stop, fault_log = threading.Event(), []
    if inject.get("foreign_pod") or inject.get("restart_adapter"):
        threading.Thread(target=inject_faults, args=(s, inject, 240.0, fault_stop, fault_log), daemon=True).start()
    if run.get("sample_accept_queue"):
        threading.Thread(target=accept_queue_sampler, args=(service, run_dir / "accept-queue.jsonl", fault_stop),
                         daemon=True).start()
    try:
        pod = wait_k6_done(job, K6_DONE_TIMEOUT)
        T["k6_done"] = L.now()
        meta["raw"] = fetch_raw(pod, run_dir)
        finish_job_logs(job, pod, run_dir)
    finally:
        T["export_wait_start"] = L.now()
        time.sleep(s.export_wait)
        watcher.stop()
        meta["watcher_errors"] = watcher.errors
        fault_stop.set()
        if fault_log:
            meta["faults_injected"] = fault_log
    T["export_start"] = L.now()
    meta["prom_exports"] = export_prometheus(service, run_dir, T["start"] - 60, L.now(), s.design)
    export_events(run_dir, T["start"])
    export_objects(service, run_dir, s.design)
    L.write_json(run_dir / "infra-before.json", infra_before)
    L.write_json(run_dir / "infra-after.json", infra_snapshot(s.design))
    if inject.get("foreign_pod"):
        L.kubectl("delete", "pod", FOREIGN_POD, "-n", "default", "--ignore-not-found", "--wait=false", check=False)
    L.write_json(run_dir / "versions.json", versions())
    L.write_json(run_dir / "placement.json", [
        {"name": p["metadata"]["name"], "app": (p["metadata"].get("labels") or {}).get("app"),
         "node": p["spec"].get("nodeName")} for p in L.kjson("get", "pods", "-A").get("items", [])])
    hpas = [h for h in L.kjson("get", "hpa", "-n", L.NAMESPACE).get("items", [])
            if (h["spec"].get("scaleTargetRef") or {}).get("name") == service]
    meta["hpa_created"] = [L.parse_k8s_time(h["metadata"]["creationTimestamp"]) for h in hpas]
    T["end"] = L.now()
    L.kubectl("delete", "job", job, "-n", L.NAMESPACE, "--ignore-not-found", "--wait=false", check=False)
    L.write_json(run_dir / "metadata.json", meta)
    result = {"run_dir": str(run_dir)}
    if dq:
        cfg = s.cfg
        if run.get("replicas"):   # transients with another N: DQ3 expects the deployed replicas
            cfg = json.loads(json.dumps(s.cfg))
            cfg["services"][service]["b2_replicas"] = run["replicas"]
        result["dq"] = k2_dq.evaluate_run(run_dir, cfg, write=True)
    s.log(f"  done in {T['end'] - T['start']:.0f} s; DQ {result.get('dq', {}).get('pass')}")
    return result


# ── Plan and campaign loop ────────────────────────────────────────────────────

def make_plan(s: Session, strata, blocks_per_stratum, session_id, seed, carry=()):
    """carry: interrupted blocks of earlier sessions (M-5): each is repeated whole as a new block of this
    session, shuffled in with the others; the interrupted original is never analysed."""
    rng = random.Random(seed)
    order = [(*x.split(":"), None) for x in strata for _ in range(blocks_per_stratum)]
    order += [(c["service"], c["pattern"], f'{c["session"]}:{c["block"]}') for c in carry]
    rng.shuffle(order)
    plan = {"seed": seed, "session": session_id, "created": L.now(), "blocks": []}
    for b, (service, pattern, carried) in enumerate(order, start=1):
        configs = list(L.CONFIGS)
        rng.shuffle(configs)
        runs = []
        for pos, config in enumerate(configs, start=1):
            runs.append({"run_id": f"{session_id.lower()}-b{b:02d}-p{pos}-{L.SHORT[service]}-{config}-{pattern}",
                         "block": b, "position": pos, "service": service, "config": config, "pattern": pattern,
                         "session": session_id, "attempt": 1, "delay_s": round(rng.uniform(0, s.delay_max), 3),
                         "plan_seed": seed})
        plan["blocks"].append({"block": b, "service": service, "pattern": pattern, "runs": runs,
                               "repeats_interrupted": carried})
    return plan


def served_off_blocks(campaign_seed, full_total=10, count=3):
    """Part 23 §23.5.3: dilayani-mati joins `count` of the `full_total` full blocks of the campaign, drawn with the
    campaign seed before the campaign; numbers are campaign-wide full-block numbers 1..full_total."""
    if not count:
        return []
    return sorted(random.Random(campaign_seed).sample(range(1, full_total + 1), count))


def make_plan_topik_a(s: Session, session_id, seed, full=0, full_start=1, h3=0, lp2=0, campaign_seed=None,
                      served_off_count=3, full_total=10, lp2_configs=None, carry=()):
    """Topik A session plan (Part 23 §23.5.3): full blocks (8 configurations, + dilayani-mati in the full blocks drawn
    by served_off_blocks), H3 blocks (CPU-hidup, laju-hidup) and lambda_p2 blocks (6 base configurations at
    lambda_p2, descriptive, §23.5.6 A). Block order and the order inside each block are shuffled with the plan seed;
    every block keeps its type, so a test only pairs runs of one block. full_start: campaign-wide number of this
    session's first full block. lp2_configs: subset of the lambda_p2 block (gate-3 kind checks only).
    carry: interrupted blocks of earlier sessions, repeated whole (same type and full-block number)."""
    service = "shipping-rate-service"
    rng = random.Random(seed)
    off = set(served_off_blocks(seed if campaign_seed is None else campaign_seed, full_total, served_off_count))
    order = [("full", full_start + i, None) for i in range(full)] + [("h3", None, None)] * h3 + [("lp2", None, None)] * lp2
    order += [(c["block_type"], c.get("full_number"), f'{c["session"]}:{c["block"]}') for c in carry]
    rng.shuffle(order)
    sc = s.svc(service)
    plan = {"seed": seed, "session": session_id, "created": L.now(), "design": "topik-a",
            "campaign_seed": campaign_seed, "served_off_full_blocks": sorted(off), "blocks": []}
    tag = {"full": "f", "h3": "h", "lp2": "l"}
    for b, (btype, full_no, carried) in enumerate(order, start=1):
        configs = list(lp2_configs) if btype == "lp2" and lp2_configs else list(L.TOPIK_A_BLOCKS[btype])
        if btype == "full" and full_no in off:
            configs.append(L.TOPIK_A_SERVED_OFF)
        rng.shuffle(configs)
        peak = None
        if btype == "lp2":
            peak = sc.get("peak_rate_2")
            if peak in (None, ""):
                raise L.K2Error("k2-config.json: shipping-rate-service has no peak_rate_2 (lambda_p2, Part 23 §23.5.6 A)")
        runs = []
        for pos, config in enumerate(configs, start=1):
            run = {"run_id": f"{session_id.lower()}-b{b:02d}{tag[btype]}-p{pos}-{config}",
                   "block": b, "position": pos, "service": service, "config": config, "pattern": "spike",
                   "block_type": btype, "full_number": full_no, "session": session_id, "attempt": 1,
                   "delay_s": round(rng.uniform(0, s.delay_max), 3), "plan_seed": seed}
            if peak is not None:
                run["peak_rate"] = float(peak)
            runs.append(run)
        plan["blocks"].append({"block": b, "service": service, "pattern": "spike", "block_type": btype,
                               "full_number": full_no, "runs": runs, "repeats_interrupted": carried})
    return plan


def load_state(s: Session):
    path = s.dir / "k2-state.json"
    return json.loads(path.read_text()) if path.exists() else {"done": {}, "stopped": None}


def save_state(s: Session, state):
    L.write_json(s.dir / "k2-state.json", state)


def run_plan(s: Session, max_runs=None, repeat=True):
    plan = json.loads((s.dir / "plan.json").read_text())
    state = load_state(s)
    if state.get("stopped"):
        s.log(f"session stopped earlier: {state['stopped']}; clear k2-state.json 'stopped' to continue")
        return 2
    executed = 0
    rng = random.Random(plan["seed"] + 7919)
    interrupted = {f'{b["session"]}:{b["block"]}' for b in state.get("interrupted_blocks", [])}
    for block in plan["blocks"]:
        if f'{plan["session"]}:{block["block"]}' in interrupted:
            s.log(f"block {block['block']} was interrupted: it is repeated whole in a later session plan")
            continue
        queue = list(block["runs"])
        repeats = [r for r in state.get("repeats", []) if r["block"] == block["block"]]
        queue += repeats
        while queue:
            run = queue.pop(0)
            if run["run_id"] in state["done"]:
                continue
            if max_runs is not None and executed >= max_runs:
                return 0
            run_dir = s.dir / "runs" / run["run_id"]
            try:
                result = execute_run(s, run, run_dir)
                dq = result["dq"]
            except Exception as exc:
                s.log(f"  run {run['run_id']} aborted: {exc}")
                dq = {"pass": False, "failed": ["ABORT"], "abort": str(exc)}
                L.write_json(run_dir / "dq.json", dq) if run_dir.exists() else None
            executed += 1
            state["done"][run["run_id"]] = {"pass": dq["pass"], "failed": dq.get("failed", []), "t": L.now()}
            verdict = k2_dq.session_stop(s.dir, plan, state, run, dq, s.cfg)
            stop = verdict["reason"] if verdict and verdict["scope"] == "now" else None
            if verdict and verdict["scope"] == "flag":
                state.setdefault("flags", []).append({"run_id": run["run_id"], "flag": verdict["reason"], "t": L.now()})
                s.log(f"  FLAG: {verdict['reason']}")
            if not dq["pass"] and repeat and run["attempt"] == 1 and not stop:
                again = dict(run, attempt=2, position=len(block["runs"]) + 1 + len(repeats),
                             run_id=run["run_id"] + "-a2", delay_s=round(rng.uniform(0, s.delay_max), 3),
                             repeat_of=run["run_id"])
                state.setdefault("repeats", []).append(again)
                repeats.append(again)
                queue.append(again)
                s.log(f"  DQ failed {dq.get('failed')}: repeat {again['run_id']} queued at the end of block {block['block']}")
            save_state(s, state)
            if stop:
                state["stopped"] = stop
                left = [r for r in block["runs"] + repeats if r["run_id"] not in state["done"]]
                if left:
                    # M-5: the block is interrupted; it is repeated whole in the next session plan.
                    state.setdefault("interrupted_blocks", []).append(
                        {"session": plan["session"], "block": block["block"], "service": block["service"],
                         "pattern": block["pattern"], "reason": stop, "t": L.now(), "carried_to": None,
                         **{k: block[k] for k in ("block_type", "full_number") if k in block}})
                save_state(s, state)
                s.log(f"SESSION STOP: {stop}")
                return 3
        s.log(f"block {block['block']} complete")
    return 0


# ── Ladder ────────────────────────────────────────────────────────────────────

def run_ladder(s: Session, args):
    service = args.service
    ts = time.strftime("%Y%m%dT%H%M%S", time.gmtime())
    out = s.dir / "ladders" / f"{L.SHORT[service]}_n{args.replicas}_{ts}"
    out.mkdir(parents=True, exist_ok=True)
    meta = {"service": service, "rates": args.rates, "replicas": args.replicas, "step": args.step, "gap": args.gap,
            "cpu_limit": args.cpu_limit or s.cfg["cpu_limit"], "max_inflight": args.max_inflight,
            "slots": args.slots, "label": s.cfg.get("data_label"), "images": s.images, "start": L.now(),
            "session": args.session, "versions_start": server_versions()}
    if s.design == "topik-a":
        meta.update(design="topik-a", metrics_mode="thread" if args.metrics_thread else "service",
                    metrics_port=s.cfg.get("metrics_port", 9464) if args.metrics_thread else 0)
    s.log(f"ladder {service} N={args.replicas} rates {args.rates} -> {out}")
    delete_k6_jobs(service)
    delete_autoscalers(s, service)
    if service == "auth-service":
        ensure_auth_pods_for_preauth(s)
        meta["preauth_tokens"] = preauth_tokens(s)
    L.kubectl("delete", "deployment", service, "-n", L.NAMESPACE, "--ignore-not-found", check=False)
    L.wait_pods_gone(f"app={service}", 180)
    L.apply_yaml(deployment_yaml(s, service, "ladder", f"ladder-{ts}", replicas=args.replicas,
                                 cpu_limit=args.cpu_limit, max_inflight=args.max_inflight, slots=args.slots,
                                 metrics_thread=bool(args.metrics_thread)))
    L.kubectl("rollout", "status", f"deployment/{service}", "-n", L.NAMESPACE, "--timeout=180s", timeout=200)
    time.sleep(args.settle)
    L.write_json(out / "cpu-info.json", cpu_info_per_node())
    ref = s.dir / "cpu-reference.json"
    if not ref.exists():
        # m-8 (2026-10-22): the CPU model reference of the session-stop rule comes from the ladder.
        L.write_json(ref, json.loads((out / "cpu-info.json").read_text(encoding="utf-8")))
        meta["cpu_reference_written"] = True
    job = f"k6-k2-ladder-{L.SHORT[service]}-{ts.lower()}"
    apply_k6_configmaps()
    env = {"PATTERN": "ladder", "LADDER_RATES": args.rates, "LADDER_STEP": args.step, "LADDER_GAP": args.gap}
    if service == "auth-service":
        env["NUM_TEST_USERS"] = s.cfg["num_test_users"]
    L.apply_yaml(k6_job_yaml(s, service, job, env))
    meta["k6_job_created"] = L.now()
    stop = threading.Event()
    if args.sample_accept_queue:
        # Part 23 §23.8 butir 1b: the accept queue of the pod during the laju-mati-T steps.
        threading.Thread(target=accept_queue_sampler, args=(service, out / "accept-queue.jsonl", stop),
                         daemon=True).start()
    try:
        pod = wait_k6_done(job, 6 * 3600)
        meta["raw"] = fetch_raw(pod, out)
        finish_job_logs(job, pod, out)
    finally:
        stop.set()
    time.sleep(s.export_wait)
    meta["prom_exports"] = export_prometheus(service, out, meta["start"] - 60, L.now(), s.design)
    meta["end"] = L.now()
    L.write_json(out / "versions.json", versions())
    L.write_json(out / "metadata.json", meta)
    L.kubectl("delete", "job", job, "-n", L.NAMESPACE, "--ignore-not-found", "--wait=false", check=False)
    s.log(f"ladder done: {out}")
    return out


# ── CLI ───────────────────────────────────────────────────────────────────────

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dir", type=Path)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan")
    p.add_argument("--strata", required=True, help="service:pattern,...")
    p.add_argument("--blocks-per-stratum", type=int, default=1)
    p.add_argument("--session", required=True)
    p.add_argument("--seed", type=int, default=None)
    r = sub.add_parser("run")
    r.add_argument("--max-runs", type=int)
    r.add_argument("--no-repeat", action="store_true")
    pa = sub.add_parser("plan-topik-a", help="topik A session plan (Part 23 §23.5.3)")
    pa.add_argument("--session", required=True)
    pa.add_argument("--full", type=int, default=0, help="full blocks in this session")
    pa.add_argument("--full-start", type=int, default=1, help="campaign-wide number of the first full block")
    pa.add_argument("--h3", type=int, default=0, help="H3 blocks (CPU-hidup, laju-hidup)")
    pa.add_argument("--lp2", type=int, default=0, help="lambda_p2 blocks (descriptive)")
    pa.add_argument("--campaign-seed", type=int, help="seed of the dilayani-mati draw (fixed before the campaign)")
    pa.add_argument("--served-off-count", type=int, default=3)
    pa.add_argument("--full-total", type=int, default=10)
    pa.add_argument("--lp2-configs", default="", help="subset of the lambda_p2 block (gate-3 kind checks only)")
    pa.add_argument("--seed", type=int, default=None)
    g = sub.add_parser("single")
    g.add_argument("--service", required=True, choices=L.SERVICES)
    g.add_argument("--config", required=True, choices=(*L.CONFIGS, *L.TOPIK_A))
    g.add_argument("--peak-rate", type=float, help="the run's lambda_p (default: the session's)")
    g.add_argument("--pattern", required=True, choices=tuple(SCENARIO_SECONDS))
    g.add_argument("--tag", default="single")
    g.add_argument("--delay", type=float, default=None)
    g.add_argument("--no-dq", action="store_true")
    g.add_argument("--inject", default="", help="gate-3 negative tests only: foreign_pod,restart_adapter,"
                   "max_replicas=N,vu_factor=X,base_rate=X")
    d = sub.add_parser("ladder")
    d.add_argument("--service", required=True, choices=L.SERVICES)
    d.add_argument("--rates", required=True)
    d.add_argument("--replicas", type=int, default=1)
    d.add_argument("--step", default="2m")
    d.add_argument("--gap", default="30s")
    d.add_argument("--settle", type=int, default=90)
    d.add_argument("--cpu-limit")
    d.add_argument("--max-inflight", type=int)
    d.add_argument("--slots", type=int)
    d.add_argument("--session", help="ladder session label (two sessions on different days, §19.3.3)")
    d.add_argument("--metrics-thread", action="store_true",
                   help="topik A round 1b: metrics from the METRICS_PORT daemon thread (laju-mati-T)")
    d.add_argument("--sample-accept-queue", action="store_true", help="sample the pod accept queue every 5 s")
    t = sub.add_parser("transient")
    t.add_argument("--service", required=True, choices=L.SERVICES)
    t.add_argument("--config", required=True, choices=("b1", "b2", "b1-mati", "b1-hidup"))
    t.add_argument("--peak", required=True, type=float, help="lambda_p to test (req/s, total)")
    t.add_argument("--pattern", default="spike", choices=("spike", "gradual"))
    t.add_argument("--replicas", type=int)
    t.add_argument("--max-inflight", type=int)
    t.add_argument("--session", default="transient")
    args = ap.parse_args()
    s = Session(args.dir)
    if args.cmd in ("run", "single", "ladder", "transient"):
        s.check_cluster(need_rates=args.cmd not in ("ladder", "transient"))

    if args.cmd == "plan-topik-a":
        if s.design != "topik-a":
            raise L.K2Error('plan-topik-a needs "design": "topik-a" in k2-config.json')
        seed = args.seed if args.seed is not None else int.from_bytes(hashlib.sha256(args.session.encode()).digest()[:4], "big")
        state = load_state(s)
        carry = [b for b in state.get("interrupted_blocks", []) if not b.get("carried_to")]
        plan = make_plan_topik_a(s, args.session, seed, full=args.full, full_start=args.full_start, h3=args.h3,
                                 lp2=args.lp2, campaign_seed=args.campaign_seed, served_off_count=args.served_off_count,
                                 full_total=args.full_total,
                                 lp2_configs=[c for c in args.lp2_configs.split(",") if c] or None, carry=carry)
        for b in carry:
            b["carried_to"] = args.session
        if carry:
            state["stopped"] = None
            save_state(s, state)
        L.write_json(s.dir / "plan.json", plan)
        print(json.dumps([[r["run_id"] for r in b["runs"]] for b in plan["blocks"]], indent=1))
        return 0
    if args.cmd == "plan":
        if s.design == "topik-a":
            raise L.K2Error("a topik A session is planned with plan-topik-a")
        seed = args.seed if args.seed is not None else int.from_bytes(hashlib.sha256(args.session.encode()).digest()[:4], "big")
        state = load_state(s)
        carry = [b for b in state.get("interrupted_blocks", []) if not b.get("carried_to")]
        plan = make_plan(s, args.strata.split(","), args.blocks_per_stratum, args.session, seed, carry)
        for b in carry:
            b["carried_to"] = args.session
        if carry:
            state["stopped"] = None
            save_state(s, state)
        L.write_json(s.dir / "plan.json", plan)
        print(json.dumps([[r["run_id"] for r in b["runs"]] for b in plan["blocks"]], indent=1))
        return 0
    if args.cmd == "run":
        return run_plan(s, args.max_runs, repeat=not args.no_repeat)
    if args.cmd == "single":
        rid = f"{args.tag}-{L.SHORT[args.service]}-{args.config}-{args.pattern}-{time.strftime('%H%M%S', time.gmtime())}"
        delay = args.delay if args.delay is not None else round(random.uniform(0, s.delay_max), 3)
        inject = {}
        for item in filter(None, args.inject.split(",")):
            key, _, value = item.partition("=")
            inject[key] = float(value) if value else True
        if "max_replicas" in inject:
            inject["max_replicas"] = int(inject["max_replicas"])
        run = {"run_id": rid, "block": None, "position": None, "service": args.service, "config": args.config,
               "pattern": args.pattern, "session": args.tag, "attempt": 1, "delay_s": delay, "inject": inject}
        if args.peak_rate is not None:
            run["peak_rate"] = args.peak_rate
        res = execute_run(s, run, s.dir / "singles" / rid, dq=not args.no_dq)
        print(json.dumps(res.get("dq", {}), indent=1))
        return 0
    if args.cmd == "ladder":
        run_ladder(s, args)
        return 0
    if args.cmd == "transient":
        # K-1 (a): one pod (B1) or N pods (B2) from lambda0 to the given peak, spike shape of the runs.
        rid = (f"{args.session.lower()}-{L.SHORT[args.service]}-{args.config}-{args.pattern}-p{args.peak:g}"
               f"-{time.strftime('%H%M%S', time.gmtime())}").replace(".", "p")
        run = {"run_id": rid, "block": None, "position": None, "service": args.service, "config": args.config,
               "pattern": args.pattern, "session": args.session, "attempt": 1,
               "delay_s": round(random.uniform(0, s.delay_max), 3), "inject": {"peak_rate": args.peak},
               "replicas": args.replicas, "max_inflight": args.max_inflight, "sample_accept_queue": True}
        res = execute_run(s, run, s.dir / "transients" / rid)
        print(json.dumps(res.get("dq", {}).get("outcome", {}), indent=1))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
