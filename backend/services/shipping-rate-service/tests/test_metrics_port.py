"""METRICS_PORT and http_requests_received_total on the full app (topik A, Part 23 §23.12 butir 4).

Needs the service dependencies (fastapi, prometheus_client, prometheus-fastapi-instrumentator, httpx), so it runs
inside the locked service image: scripts/k2/test-service-image.sh. Plain test functions (no pytest fixtures), so
scripts/k2/tests/run_tests.py runs them too.
"""

import socket
import threading
import urllib.request
from pathlib import Path


def _families(text):
    from prometheus_client.parser import text_string_to_metric_families

    return {f.name: f for f in text_string_to_metric_families(text)}


def _value(families, name):
    for sample in families[name].samples:
        if sample.name == name + "_total" or sample.name == name:
            return sample.value
    raise KeyError(name)


def _free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _listening_ports():
    """Local TCP ports in LISTEN state (Linux /proc/net/tcp*); None where /proc is not available."""
    ports = set()
    for name in ("/proc/net/tcp", "/proc/net/tcp6"):
        path = Path(name)
        if not path.exists():
            return None
        for line in path.read_text().splitlines()[1:]:
            f = line.split()
            if len(f) > 3 and f[3] == "0A":
                ports.add(int(f[1].rsplit(":", 1)[1], 16))
    return ports


def test_metrics_port_zero_opens_nothing():
    from app.metrics_server import start_metrics_server

    threads, ports = set(threading.enumerate()), _listening_ports()
    assert start_metrics_server(0) is None
    assert start_metrics_server(-1) is None
    assert set(threading.enumerate()) == threads
    if ports is not None:
        assert _listening_ports() == ports


def test_app_default_does_not_start_the_threaded_server():
    import app.metrics_server as ms

    # The image default (no METRICS_PORT in the environment) is 0 = off.
    assert ms.METRICS_PORT == 0
    from fastapi.testclient import TestClient

    from app.main import app

    threads = set(threading.enumerate())
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
    assert not [t for t in set(threading.enumerate()) - threads if "serve_forever" in repr(t)]


def test_threaded_server_serves_the_instrumentator_registry():
    from fastapi.testclient import TestClient

    from app.main import app
    from app.metrics_server import start_metrics_server

    port = _free_port()
    server, thread = start_metrics_server(port, addr="127.0.0.1")
    try:
        assert thread.daemon
        with TestClient(app) as client:
            client.get("/")
            client.post("/shipping/quotes", json={})   # 403 from the gateway check
            via_app = _families(client.get("/metrics").text)
            via_thread = _families(urllib.request.urlopen(f"http://127.0.0.1:{port}/metrics", timeout=5).read().decode())
        # Same registry: the same metric families, and the received counter (not touched between the two scrapes,
        # /metrics is exempt) has the same value.
        assert set(via_app) == set(via_thread)
        for name in ("http_requests_received", "http_requests_shed", "http_requests_inflight", "http_requests"):
            assert name in via_thread, name
        assert _value(via_app, "http_requests_received") == _value(via_thread, "http_requests_received")
    finally:
        server.shutdown()
        server.server_close()


def test_received_counter_on_the_full_app():
    from fastapi.testclient import TestClient
    from prometheus_client import REGISTRY

    from app.main import app

    def received():
        return REGISTRY.get_sample_value("http_requests_received_total") or 0.0

    with TestClient(app) as client:
        before = received()
        for path in ("/metrics", "/health", "/ready"):
            assert client.get(path).status_code == 200
        assert received() == before
        assert client.get("/").status_code == 200
        assert client.get("/docs").status_code == 200
        assert client.get("/openapi.json").status_code == 200
        assert client.post("/shipping/quotes", json={}).status_code == 403    # gateway rejection is counted
        assert received() == before + 4
