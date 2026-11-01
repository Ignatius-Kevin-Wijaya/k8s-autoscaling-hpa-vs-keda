"""
Shared helpers for the Kampanye 2 (K2) runner and kind checks (Part 19; thesis_blueprint/21-*).

Standard library only, so the same code runs in WSL (kind) and on the GKE runner VM (e2-micro,
Ubuntu, python3 without extra packages). Everything talks to the cluster through `kubectl`;
Prometheus is reached through the API server service proxy, so no port-forward is needed.
"""

import json
import os
import string
import subprocess
import time
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
K2_DIR = ROOT / "infrastructure" / "k2"
TEMPLATES = K2_DIR / "templates"
K6_FILE = K2_DIR / "load" / "k6-k2.yaml"
NAMESPACE = "ecommerce"
PROM_PROXY = "/api/v1/namespaces/monitoring/services/prometheus-server:80/proxy"

SERVICES = ("auth-service", "shipping-rate-service")
CONFIGS = ("b1", "b2", "h2p", "h3", "k1")
AUTOSCALED = ("h2p", "h3", "k1")
PATTERNS = ("spike", "gradual")
SHORT = {"auth-service": "auth", "shipping-rate-service": "ship"}

# ── Topik A (Part 23 §23.5.1, §23.5.3): configurations and block types ─────────
# Session config key "design": "topik-a" selects them; without it everything is K2. Per configuration: the HPA
# template (None = no autoscaler, 1 pod), shedding on (MAX_INFLIGHT_REQUESTS = K) or off (0), and where the pod
# serves its metrics ("thread" = METRICS_PORT daemon-thread server, laju-mati-T only).
TOPIK_A = {
    "b1-mati": {"autoscaler": None, "shedding": False, "metrics": "service"},
    "cpu-mati": {"autoscaler": "cpu", "shedding": False, "metrics": "service"},
    "laju-mati": {"autoscaler": "h3-received", "shedding": False, "metrics": "service"},
    "laju-mati-t": {"autoscaler": "h3-received", "shedding": False, "metrics": "thread"},
    "b1-hidup": {"autoscaler": None, "shedding": True, "metrics": "service"},
    "cpu-hidup": {"autoscaler": "h2p", "shedding": True, "metrics": "service"},
    "laju-hidup": {"autoscaler": "h3-received", "shedding": True, "metrics": "service"},
    "dilayani-hidup": {"autoscaler": "h3-served", "shedding": True, "metrics": "service"},
    "dilayani-mati": {"autoscaler": "h3-served", "shedding": False, "metrics": "service"},   # descriptive (23.5.6 B)
}
TOPIK_A_BLOCKS = {
    "full": ("b1-mati", "cpu-mati", "laju-mati", "laju-mati-t", "b1-hidup", "cpu-hidup", "laju-hidup", "dilayani-hidup"),
    "h3": ("cpu-hidup", "laju-hidup"),
    "lp2": ("b1-mati", "cpu-mati", "laju-mati", "b1-hidup", "cpu-hidup", "laju-hidup"),
}
TOPIK_A_SERVED_OFF = "dilayani-mati"
TOPIK_A_HPAS = ("h2p", "cpu", "h3-received", "h3-served", "trigger", "fresh")   # HPA name suffixes (templates)
# The CPU-mati metric path (Resource metrics API), watched by DQ5 in topik A (owner decision 2026-10-28, Part 24 G-3):
# metrics-server (kind: the chart of kind-up.sh; EKS since Part 23 v0.5.3: the same chart, install-stack.sh; GKE: the
# managed Deployment) and gke-metrics-agent (GKE only, Performance HPA profile; no such pods on kind or EKS). Pods in
# kube-system whose name starts with one of these prefixes.
TOPIK_A_METRIC_PATH_NS = "kube-system"
TOPIK_A_METRIC_PATH_PREFIXES = ("metrics-server", "gke-metrics-agent")


def design(cfg: dict) -> str:
    return "topik-a" if cfg.get("design") == "topik-a" else "k2"


def is_autoscaled(config: str) -> bool:
    return config in AUTOSCALED or (config in TOPIK_A and TOPIK_A[config]["autoscaler"] is not None)


def autoscaler_template(config: str) -> str:
    return TOPIK_A[config]["autoscaler"] if config in TOPIK_A else config


class K2Error(RuntimeError):
    pass


def now() -> float:
    return time.time()


def iso(ts: float) -> str:
    return datetime.fromtimestamp(ts, timezone.utc).isoformat(timespec="milliseconds")


def parse_k8s_time(text):
    """RFC 3339 (seconds or fractional) -> epoch seconds; None stays None."""
    if not text:
        return None
    return datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp()


def log(msg: str, logfile: Path | None = None):
    line = f"[k2] {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')} {msg}"
    print(line, flush=True)
    if logfile is not None:
        with open(logfile, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")


# ── kubectl ───────────────────────────────────────────────────────────────────

def kubectl(*args, input_text=None, check=True, timeout=180, binary=False):
    cmd = ["kubectl", *args]
    proc = subprocess.run(cmd, input=input_text.encode() if input_text is not None else None,
                          capture_output=True, timeout=timeout)
    if check and proc.returncode != 0:
        raise K2Error(f"kubectl {' '.join(args)} failed ({proc.returncode}): "
                      f"{proc.stderr.decode(errors='replace').strip()[:500]}")
    return proc.stdout if binary else proc.stdout.decode(errors="replace")


def kjson(*args, check=True, timeout=180):
    out = kubectl(*args, "-o", "json", check=check, timeout=timeout)
    return json.loads(out) if out.strip() else {}


def apply_yaml(text: str):
    return kubectl("apply", "-f", "-", input_text=text)


def render(template: Path, **values) -> str:
    """${NAME} substitution; every placeholder must be filled."""
    text = Template(template.read_text(encoding="utf-8")).substitute(
        {k: str(v) for k, v in values.items()})
    return text


class Template(string.Template):
    # Leave k6/shell style $$ and $(VAR) alone; only ${NAME} is ours.
    pattern = r"""
    \$(?:
      (?P<escaped>(?!))|
      (?P<named>(?!))|
      {(?P<braced>[A-Z_][A-Z0-9_]*)}|
      (?P<invalid>(?!))
    )
    """


def wait_deleted(kind: str, name: str, timeout_s: int = 60, namespace: str = NAMESPACE) -> bool:
    proc = subprocess.run(["kubectl", "wait", f"--for=delete", f"{kind}/{name}", "-n", namespace,
                           f"--timeout={timeout_s}s"], capture_output=True)
    if proc.returncode == 0:
        return True
    # "not found" means it was already gone.
    return b"not found" in proc.stderr.lower() or b"notfound" in proc.stderr.lower()


def wait_pods_gone(selector: str, timeout_s: int = 180) -> bool:
    deadline = now() + timeout_s
    while now() < deadline:
        pods = kjson("get", "pods", "-n", NAMESPACE, "-l", selector).get("items", [])
        if not pods:
            return True
        time.sleep(2)
    return False


# ── Prometheus through the API server proxy ───────────────────────────────────

def prom_get(path: str, params: dict, timeout=120) -> dict:
    query = urllib.parse.urlencode(params, quote_via=urllib.parse.quote)
    out = kubectl("get", "--raw", f"{PROM_PROXY}{path}?{query}", timeout=timeout)
    data = json.loads(out)
    if data.get("status") != "success":
        raise K2Error(f"Prometheus {path} failed: {out[:300]}")
    return data


def prom_query(expr: str, at: float | None = None) -> list:
    params = {"query": expr}
    if at is not None:
        params["time"] = f"{at:.3f}"
    return prom_get("/api/v1/query", params)["data"]["result"]


def prom_range(expr: str, start: float, end: float, step: float = 5.0) -> dict:
    return prom_get("/api/v1/query_range",
                    {"query": expr, "start": f"{start:.3f}", "end": f"{end:.3f}", "step": f"{step:g}"})


# ── Compact snapshots (watcher and exports) ───────────────────────────────────

def _conditions(obj):
    return {c.get("type"): {"status": c.get("status"), "reason": c.get("reason"),
                            "t": parse_k8s_time(c.get("lastTransitionTime"))}
            for c in obj.get("status", {}).get("conditions", []) or []}


def pod_summary(pod: dict) -> dict:
    meta, spec, status = pod["metadata"], pod.get("spec", {}), pod.get("status", {})
    containers = status.get("containerStatuses", []) or []
    return {
        "name": meta["name"], "uid": meta["uid"], "ns": meta.get("namespace"),
        "app": (meta.get("labels") or {}).get("app"),
        "owner": next((o.get("kind") for o in meta.get("ownerReferences", []) or []), None),
        "node": spec.get("nodeName"), "phase": status.get("phase"),
        "created": parse_k8s_time(meta.get("creationTimestamp")),
        "deleting": meta.get("deletionTimestamp") is not None,
        "conditions": _conditions(pod),
        "restarts": sum(int(c.get("restartCount", 0)) for c in containers),
        "images": [{"name": c.get("name"), "image": c.get("image"), "imageID": c.get("imageID")}
                   for c in containers],
    }


def hpa_summary(hpa: dict) -> dict:
    meta, spec, status = hpa["metadata"], hpa.get("spec", {}), hpa.get("status", {})
    return {
        "name": meta["name"], "uid": meta["uid"],
        "created": parse_k8s_time(meta.get("creationTimestamp")),
        "owner": next((o.get("kind") for o in meta.get("ownerReferences", []) or []), None),
        "target": (spec.get("scaleTargetRef") or {}).get("name"),
        "min": spec.get("minReplicas"), "max": spec.get("maxReplicas"),
        "metrics": spec.get("metrics"),
        "behavior": spec.get("behavior"),
        "current": status.get("currentReplicas"), "desired": status.get("desiredReplicas"),
        "last_scale": parse_k8s_time(status.get("lastScaleTime")),
        "current_metrics": status.get("currentMetrics"),
        "conditions": {c.get("type"): {"status": c.get("status"), "reason": c.get("reason"),
                                       "message": c.get("message"),
                                       "t": parse_k8s_time(c.get("lastTransitionTime"))}
                       for c in status.get("conditions", []) or []},
    }


def write_json(path: Path, data):
    path.write_text(json.dumps(data, indent=1, sort_keys=False, default=str) + "\n", encoding="utf-8")


def append_jsonl(path: Path, data):
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(data, separators=(",", ":"), default=str) + "\n")


def read_env_file(path: Path) -> dict:
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        out[key.strip()] = value.split("#", 1)[0].strip()
    return out


def load_k6_documents() -> dict:
    """The k6-k2.yaml documents by metadata.name (plain-text split; the file is ours)."""
    docs = {}
    for doc in K6_FILE.read_text(encoding="utf-8").split("\n---\n"):
        for line in doc.splitlines():
            if line.startswith("  name: "):
                docs[line.split(":", 1)[1].strip()] = doc
                break
    return docs


def env_override(job_doc: str, env: dict) -> str:
    """Set `value:` of existing env entries in a k6 Job template (keeps every other field)."""
    lines = job_doc.splitlines()
    out, i = [], 0
    seen = set()
    while i < len(lines):
        line = lines[i]
        out.append(line)
        stripped = line.strip()
        if stripped.startswith("- name: ") and i + 1 < len(lines) and lines[i + 1].strip().startswith("value:"):
            key = stripped[len("- name: "):]
            if key in env:
                indent = lines[i + 1][: len(lines[i + 1]) - len(lines[i + 1].lstrip())]
                out.append(f'{indent}value: {json.dumps(str(env[key]))}')
                seen.add(key)
                i += 2
                continue
        i += 1
    missing = set(env) - seen
    if missing:
        raise K2Error(f"k6 template has no env entries {sorted(missing)}")
    return "\n".join(out) + "\n"


def stage_env(name: str) -> str:
    return os.environ.get(name, "")
