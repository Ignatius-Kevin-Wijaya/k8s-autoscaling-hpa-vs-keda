"""
Metrics on a separate port, served from a daemon thread (topik A configuration laju-mati-T, Part 23 §23.5.1, R50).

Off unless METRICS_PORT > 0, so every other configuration runs the service unchanged.

Why: Instrumentator's /metrics is a sync endpoint, so FastAPI runs it in the anyio threadpool (40 tokens) of the
same event loop as the load requests; under overload a scrape can wait longer than Prometheus' scrape_timeout
(10 s). prometheus_client.start_http_server serves the SAME default registry (REGISTRY, the one Instrumentator
exposes) from its own daemon thread, outside the event loop and the threadpool. The thread still shares the GIL
and the container's CPU quota, so the scrape is not guaranteed to survive; that is what H1c measures.
Prometheus scrapes only this port on pods labelled k2-metrics=thread (relabel in prometheus-values.yaml), so a
pod is never scraped twice.
"""

import logging
import os

METRICS_PORT = int(os.getenv("METRICS_PORT", "0") or 0)

logger = logging.getLogger("shipping-rate-service")


def start_metrics_server(port: int = METRICS_PORT, addr: str = "0.0.0.0"):
    """Start the threaded metrics server on `port`; 0 (or less) opens nothing. Returns (server, thread) or None."""
    if port <= 0:
        return None
    from prometheus_client import REGISTRY, start_http_server

    server, thread = start_http_server(port, addr=addr, registry=REGISTRY)
    logger.info("metrics served from a daemon thread on port %d (METRICS_PORT)", port)
    return server, thread
