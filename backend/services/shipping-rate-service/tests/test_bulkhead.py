"""Bulkhead tests (pure asyncio, no service dependencies)."""

import asyncio

from internal.middleware.admission_control import AdmissionControlMiddleware
from internal.service.bulkhead import Bulkhead


class Quotes:
    """A quote handler that holds its bulkhead slot until `release` is set."""

    def __init__(self, bulkhead):
        self.bulkhead = bulkhead
        self.release = asyncio.Event()
        self.running = 0
        self.max_running = 0

    async def quote(self):
        async with self.bulkhead.slot():
            self.running += 1
            self.max_running = max(self.max_running, self.running)
            try:
                await self.release.wait()
            finally:
                self.running -= 1

    async def __call__(self, scope, receive, send):
        await self.quote()
        await send({"type": "http.response.start", "status": 200, "headers": []})
        await send({"type": "http.response.body", "body": b"ok"})


async def _settle():
    for _ in range(5):
        await asyncio.sleep(0)


def test_disabled_by_default_is_a_no_op():
    async def run():
        quotes = Quotes(Bulkhead(slots=0))
        tasks = [asyncio.create_task(quotes.quote()) for _ in range(30)]
        await _settle()
        assert quotes.running == 30
        assert quotes.bulkhead.waiting == 0 and quotes.bulkhead.in_use == 0
        quotes.release.set()
        await asyncio.gather(*tasks)

    asyncio.run(run())


def test_at_most_w_run_and_the_rest_wait_in_order():
    async def run():
        quotes = Quotes(Bulkhead(slots=10))
        tasks = [asyncio.create_task(quotes.quote()) for _ in range(25)]
        await _settle()
        assert quotes.running == 10
        assert quotes.bulkhead.in_use == 10
        assert quotes.bulkhead.waiting == 15
        quotes.release.set()
        await asyncio.gather(*tasks)
        assert quotes.max_running == 10
        assert quotes.bulkhead.in_use == 0 and quotes.bulkhead.waiting == 0

    asyncio.run(run())


def test_slot_released_when_the_quote_raises():
    async def run():
        bulkhead = Bulkhead(slots=1)

        async def failing():
            async with bulkhead.slot():
                raise RuntimeError("carrier down")

        for _ in range(3):
            try:
                await failing()
            except RuntimeError:
                pass
        assert bulkhead.in_use == 0 and bulkhead.waiting == 0
        async with bulkhead.slot():
            assert bulkhead.in_use == 1

    asyncio.run(run())


def test_cancelled_waiter_takes_no_slot():
    async def run():
        quotes = Quotes(Bulkhead(slots=1))
        holder = asyncio.create_task(quotes.quote())
        waiter = asyncio.create_task(quotes.quote())
        await _settle()
        assert quotes.bulkhead.waiting == 1
        waiter.cancel()
        await _settle()
        assert quotes.bulkhead.waiting == 0 and quotes.bulkhead.in_use == 1
        quotes.release.set()
        await holder
        assert quotes.bulkhead.in_use == 0

    asyncio.run(run())


def test_admission_cap_k_counts_waiting_and_running_quotes():
    """K = admitted requests in the pod (in a slot + waiting); beyond K -> 503 at once."""

    async def run():
        quotes = Quotes(Bulkhead(slots=2))
        mw = AdmissionControlMiddleware(quotes, max_inflight=5)
        statuses = []

        async def call():
            messages = []

            async def send(message):
                messages.append(message)

            scope = {"type": "http", "path": "/shipping/quotes", "method": "POST", "headers": []}
            await mw(scope, lambda: None, send)
            statuses.append(messages[0]["status"])

        tasks = [asyncio.create_task(call()) for _ in range(8)]
        await _settle()
        assert mw.inflight == 5
        assert quotes.bulkhead.in_use == 2 and quotes.bulkhead.waiting == 3
        assert statuses == [503, 503, 503]
        quotes.release.set()
        await asyncio.gather(*tasks)
        assert sorted(statuses) == [200] * 5 + [503] * 3
        assert mw.inflight == 0

    asyncio.run(run())
