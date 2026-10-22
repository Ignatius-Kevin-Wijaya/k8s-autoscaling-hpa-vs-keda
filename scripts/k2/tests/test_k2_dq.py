"""Negative tests for DQ1-DQ9 (Part 19 §19.3.11): a clean synthetic run passes, each injected defect fails
exactly its own rule. Synthetic run directories mimic what scripts/k2/k2_runner.py writes."""

import copy
import gzip
import hashlib
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import k2_dq  # noqa: E402

T0 = 1_800_000_000.0
CFG = {"slo_ms": 1000, "services": {"shipping-rate-service": {"b2_replicas": 3}},
       "dq4_allowed_daemonsets": ["kube-proxy-", "kindnet-", "prometheus-prometheus-node-exporter-"],
       "b2_sd_k1": {}}
RUN = {"run_id": "t-b01-p1-ship-h3-spike", "service": "shipping-rate-service", "config": "h3", "pattern": "spike",
       "block": 1, "position": 1, "attempt": 1}


def _iso(t):
    from datetime import datetime, timezone
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f") + "Z"


def _pod(name, node="sut-node", ready_t=T0 - 200, app="shipping-rate-service", ns="ecommerce", owner="ReplicaSet",
         scheduled=True, restarts=0, uid=None):
    return {"name": name, "uid": uid or f"uid-{name}", "ns": ns, "app": app, "owner": owner, "node": node,
            "phase": "Running", "deleting": False, "restarts": restarts,
            "conditions": {"Ready": {"status": "True", "t": ready_t},
                           "PodScheduled": {"status": "True" if scheduled else "False",
                                            "reason": None if scheduled else "Unschedulable"}}}


def _hpa(desired=1, active="True", limited=None):
    conds = {"ScalingActive": {"status": active, "reason": "ValidMetricFound"},
             "AbleToScale": {"status": "True", "reason": "ReadyForNewScale"}}
    if limited:
        conds["ScalingLimited"] = {"status": "True", "reason": limited}
    return {"name": "shipping-rate-service-h3", "target": "shipping-rate-service", "desired": desired,
            "current": desired, "conditions": conds}


def make_run(tmp: Path, mutate=None):
    """Clean run: 1 pod during warm-up, scale to 3 at onset, even load, no restarts."""
    state = {
        "requests": [(T0 + 0.1 * i, 200.0, 200) for i in range(7000)],
        "dropped": 0, "exit_code": 0, "corrupt": False,
        "pods": lambda t: ([_pod("p1")] if t < T0 + 125 else
                           [_pod("p1"), _pod("p2", ready_t=T0 + 140), _pod("p3", ready_t=T0 + 141)]),
        "hpa": lambda t: _hpa(desired=1 if t < T0 + 125 else 3),
        "sut_extra": [], "arrival": lambda pod, t: 10.0,
        "infra_after_restart": False, "infra_after_new": False,
        "server_end": "v1.35.8", "events": [],
    }
    if mutate:
        mutate(state)
    tmp.mkdir(parents=True, exist_ok=True)
    lines = []
    for start, ms, status in state["requests"]:
        end = start + ms / 1000
        lines.append(json.dumps({"type": "Point", "data": {"time": _iso(end), "value": ms,
                                                           "tags": {"status": str(status), "scenario": "openloop_spike"}},
                                 "metric": "req_e2e_duration"}))
    for k in range(state["dropped"]):
        lines.append(json.dumps({"type": "Point", "data": {"time": _iso(T0 + 300 + k), "value": 1,
                                                           "tags": {"scenario": "openloop_spike"}},
                                 "metric": "dropped_iterations"}))
    data = gzip.compress(("\n".join(lines) + "\n").encode())
    if state["corrupt"]:
        data = data[: len(data) // 2]
    (tmp / "k6-results.json.gz").write_bytes(data)
    md5 = hashlib.md5(data).hexdigest()
    (tmp / "k6-output.log").write_text(f"SCENARIO_START name=openloop_spike start_ms={int(T0 * 1000)}\n")
    meta = {"run": RUN, "raw": {"raw_ok": not state["corrupt"], "remote_md5": md5, "local_md5": md5,
                                "k6_exit_code": state["exit_code"]},
            "versions_start": {"server": "v1.35.8", "kubelets": ["v1.35.8"]}}
    (tmp / "metadata.json").write_text(json.dumps(meta))
    (tmp / "versions.json").write_text(json.dumps({"kubernetes": {"serverVersion": {"gitVersion": state["server_end"]}},
                                                   "nodes": [{"kubelet": "v1.35.8"}]}))
    (tmp / "k8s-events.json").write_text(json.dumps(state["events"]))
    with open(tmp / "pod-timeline.jsonl", "w") as fp, open(tmp / "hpa-timeline.jsonl", "w") as fh, \
            open(tmp / "sut-pods.jsonl", "w") as fs:
        for k in range(0, 720, 5):
            t = T0 + k
            pods = state["pods"](t)
            fp.write(json.dumps({"ts": t, "pods": pods}) + "\n")
            fh.write(json.dumps({"ts": t, "hpas": [state["hpa"](t)]}) + "\n")
            ds = [_pod(f"kube-proxy-{n}", app=None, ns="kube-system", owner="DaemonSet") for n in "a"]
            fs.write(json.dumps({"ts": t, "node": "sut-node", "pods": pods + ds + state["sut_extra"]}) + "\n")
    infra = [_pod("prometheus-server-x", node="infra", app="prometheus", ns="monitoring"),
             _pod("keda-operator-y", node="infra", app="keda-operator", ns="keda"),
             _pod("auth-db-0", node="deps", app="auth-db"),
             _pod("carrier-mock-service-z", node="deps", app="carrier-mock-service")]
    (tmp / "infra-before.json").write_text(json.dumps(infra))
    after = copy.deepcopy(infra)
    if state["infra_after_restart"]:
        after[0]["restarts"] = 1
    if state["infra_after_new"]:
        after[1]["uid"] = "uid-new"
    (tmp / "infra-after.json").write_text(json.dumps(after))
    result = []
    for pod in ("p1", "p2", "p3"):
        values = [[T0 + k, str(state["arrival"](pod, T0 + k))] for k in range(0, 720, 5)]
        result.append({"metric": {"pod": pod}, "values": values})
    (tmp / "prom_k2_arrived.json").write_text(json.dumps({"data": {"result": result}}))
    return tmp


def _failed(mutate=None):
    with tempfile.TemporaryDirectory() as d:
        out = k2_dq.evaluate_run(make_run(Path(d) / "run", mutate), CFG)
    return out["failed"], out


def test_clean_run_passes():
    failed, out = _failed()
    assert failed == [], out


def test_dq1_corrupt_raw_or_nonzero_exit():
    failed, _ = _failed(lambda s: s.update(corrupt=True))
    assert "DQ1" in failed
    failed, _ = _failed(lambda s: s.update(exit_code=99))
    assert failed == ["DQ1"]


def test_dq2_dropped_iterations():
    failed, out = _failed(lambda s: s.update(dropped=3))
    assert failed == ["DQ2"] and out["DQ2"]["dropped_iterations"] == 3


def test_dq3_scaling_before_onset():
    def early(s):
        s["pods"] = lambda t: [_pod("p1"), _pod("p2", ready_t=T0 + 40), _pod("p3", ready_t=T0 + 41)] if t >= T0 + 30 else [_pod("p1")]
        s["hpa"] = lambda t: _hpa(desired=1 if t < T0 + 30 else 3)
    failed, _ = _failed(early)
    assert failed == ["DQ3"]


def test_dq3_metric_missing_before_onset():
    failed, _ = _failed(lambda s: s.update(hpa=lambda t: _hpa(active="False" if t < T0 + 60 else "True")))
    assert failed == ["DQ3"]


def test_dq4_foreign_pod_on_sut():
    failed, out = _failed(lambda s: s.update(sut_extra=[_pod("prepull-abc", app="prepull", ns="kube-system",
                                                             owner="DaemonSet")]))
    assert failed == ["DQ4"] and out["DQ4"]["foreign_pods"]


def test_dq4_test_pod_off_sut():
    def off(s):
        s["pods"] = lambda t: [_pod("p1")] if t < T0 + 125 else [_pod("p1"), _pod("p2", node="infra", ready_t=T0 + 140),
                                                                 _pod("p3", ready_t=T0 + 141)]
    failed, _ = _failed(off)
    assert failed == ["DQ4"]


def test_dq5_restart_or_recreation_on_metric_path():
    failed, _ = _failed(lambda s: s.update(infra_after_restart=True))
    assert failed == ["DQ5"]
    failed, _ = _failed(lambda s: s.update(infra_after_new=True))
    assert failed == ["DQ5"]


def test_dq6_pinned_connection_pod():
    failed, out = _failed(lambda s: s.update(arrival=lambda pod, t: 1.0 if pod == "p3" else 10.0))
    assert failed == ["DQ6"] and "p3" in out["DQ6"]["low_share"]


def test_dq7_too_many_replicas_or_unschedulable():
    failed, _ = _failed(lambda s: s.update(hpa=lambda t: _hpa(desired=1 if t < T0 + 125 else 3,
                                                               limited="TooManyReplicas" if t > T0 + 300 else None)))
    assert failed == ["DQ7"]
    def pending(s):
        s["pods"] = lambda t: [_pod("p1")] if t < T0 + 125 else [_pod("p1"), _pod("p2", ready_t=T0 + 140),
                                                                 _pod("p3", ready_t=T0 + 141, scheduled=False)]
    failed, _ = _failed(pending)
    assert "DQ7" in failed


def test_scale_up_limit_is_not_an_exclusion():
    failed, _ = _failed(lambda s: s.update(hpa=lambda t: _hpa(desired=1 if t < T0 + 125 else 3,
                                                               limited="ScaleUpLimit" if t > T0 + 125 else None)))
    assert failed == []


def test_outcome_counts_failed_and_slow():
    def mix(s):
        reqs = []
        for i in range(7000):
            t = T0 + 0.1 * i
            status = 503 if i % 10 == 0 else 200
            ms = 1500.0 if i % 10 == 1 else 200.0
            reqs.append((t, ms, status))
        s["requests"] = reqs
    _, out = _failed(mix)
    o = out["outcome"]
    assert o["sent"] == 4200 and abs(o["fraction_bad"] - 0.2) < 1e-9 and abs(o["fraction_failed"] - 0.1) < 1e-9


def test_dq8_version_changed_during_run():
    failed, out = _failed(lambda st: st.update(server_end="v1.35.9"))
    assert failed == ["DQ8"], failed


def test_dq9_image_pulled_during_run():
    ev = [{"t": T0 + 200, "reason": "Pulling", "object": "Pod/shipping-rate-service-abc-x1"}]
    failed, _ = _failed(lambda st: st.update(events=ev))
    assert failed == ["DQ9"], failed
    # A pull by another app's pod does not fail the run.
    other = [{"t": T0 + 200, "reason": "Pulling", "object": "Pod/k6-k2-job-x"}]
    assert _failed(lambda st: st.update(events=other))[0] == []


def test_session_stop_rules():
    with tempfile.TemporaryDirectory() as d:
        res = Path(d)
        state = {"done": {"a": {"failed": ["DQ5"], "t": 1}, "b": {"failed": ["DQ5"], "t": 2}}}
        run = dict(RUN, run_id="b")
        stop = k2_dq.session_stop(res, {}, state, run, {"failed": ["DQ5"]}, CFG)
        assert "two consecutive" in stop["reason"] and stop["scope"] == "now"
        stop = k2_dq.session_stop(res, {}, {"done": {}}, run, {"failed": ["DQ7"]}, CFG)
        assert "DQ7" in stop["reason"] and stop["scope"] == "now"
        assert k2_dq.session_stop(res, {}, {"done": {"b": {"failed": [], "t": 1}}}, run, {"failed": []}, CFG) is None


def test_b2_drift_is_a_flag_with_pre_campaign_sigma():
    with tempfile.TemporaryDirectory() as d:
        res = Path(d)
        run = dict(RUN, run_id="s1-b05-p2-ship-b2-spike", config="b2")
        cfg = dict(CFG, b2_sd_k1={"shipping-rate-service": {"spike": 0.001}},
                   b2_pre_campaign={"shipping-rate-service": {"spike": [0.02, 0.03, 0.025]}})
        # Pre-campaign SD 0.005 x upper factor (nu = 2: 2.12) -> 3 sigma ~ 0.032: 0.05 is no flag.
        assert k2_dq.b2_drift(res, {"done": {}}, run, 0.05, cfg) is None
        msg = k2_dq.b2_drift(res, {"done": {}}, run, 0.09, cfg)
        assert msg and "flag" in msg
        # Through session_stop the drift is a flag, never a stop.
        stop = k2_dq.session_stop(res, {}, {"done": {}}, run, {"failed": [], "outcome": {"fraction_bad": 0.09}}, cfg)
        assert stop["scope"] == "flag"
        assert abs(k2_dq.sd_upper80([0.0, 1.0, 2.0, 3.0, 4.0]) - 1.5811 * 1.557) < 0.01
