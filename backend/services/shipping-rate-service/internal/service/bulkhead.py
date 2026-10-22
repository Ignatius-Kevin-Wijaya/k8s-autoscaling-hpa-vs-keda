"""
Bulkhead — at most W shipping quotes in progress per pod; the rest wait inside the pod.

Off unless BULKHEAD_SLOTS > 0, so Kampanye 1 (K1) and release v1.1.0 run the
service unchanged.

Why (Part 19 §19.3.5, second experiment): K1 showed the shipping pod was
limited by CPU, not by waiting, so the CPU-vs-request-rate contrast had no
"wait-limited" service. With W slots the capacity of one pod is roughly
C ~ W / T_svc (Little's law), where T_svc is almost entirely the carrier-mock
wait, so capacity is set by slots while CPU stays well below the limit. W = 10
is the HikariCP `maximumPoolSize` default, W = 25 the Resilience4j Bulkhead
`maxConcurrentCalls` default (fallback).

Interaction with admission control (internal/middleware/admission_control.py,
MAX_INFLIGHT_REQUESTS = K): K caps everything inside the pod (in a slot plus
waiting for one) and rejects the excess at once with 503; the bulkhead only
decides how many of the admitted requests call the carriers at the same time.
K >= W always holds because K = C_SLO x SLO and SLO >= T_svc.
"""

import asyncio
import os
from contextlib import asynccontextmanager

try:
    from prometheus_client import Gauge
except ImportError:  # unit tests without the service dependencies
    Gauge = None

BULKHEAD_SLOTS = int(os.getenv("BULKHEAD_SLOTS", "0") or 0)

_SLOTS = Gauge("bulkhead_slots", "Configured bulkhead slots W (0 = off)") if Gauge else None
_IN_USE = Gauge("bulkhead_slots_in_use", "Shipping quotes holding a bulkhead slot") if Gauge else None
_WAITING = Gauge("bulkhead_waiting", "Shipping quotes waiting for a bulkhead slot") if Gauge else None


class Bulkhead:
    """Async semaphore with in-use / waiting counters; slots <= 0 disables it."""

    def __init__(self, slots: int = BULKHEAD_SLOTS):
        self.slots = slots
        self.in_use = 0
        self.waiting = 0
        # Python >= 3.10 binds the semaphore to the running loop on first use.
        self._semaphore = asyncio.Semaphore(slots) if slots > 0 else None
        if _SLOTS is not None:
            _SLOTS.set(max(slots, 0))

    @asynccontextmanager
    async def slot(self):
        if self._semaphore is None:
            yield
            return
        self.waiting += 1
        if _WAITING is not None:
            _WAITING.inc()
        try:
            await self._semaphore.acquire()
        finally:
            # Also runs when the wait is cancelled (client gone): no slot taken.
            self.waiting -= 1
            if _WAITING is not None:
                _WAITING.dec()
        self.in_use += 1
        if _IN_USE is not None:
            _IN_USE.inc()
        try:
            yield
        finally:
            self.in_use -= 1
            if _IN_USE is not None:
                _IN_USE.dec()
            self._semaphore.release()


# One per worker process (uvicorn runs a single event loop per worker).
BULKHEAD = Bulkhead()
