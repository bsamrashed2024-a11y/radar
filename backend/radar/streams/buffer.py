"""In-memory queues for market events.

These queues are volatile: they do not protect accepted data from power loss
or process termination. Persist durable data before acknowledging it.
"""
from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


DATA_TYPES = ("ticker", "orderbook", "trade", "ohlcv")
DROP_POLICIES = {
    "ticker": "drop_oldest",
    "orderbook": "drop_oldest",
    "trade": "no_drop",
    "ohlcv": "no_drop",
}


@dataclass
class BufferItem:
    data_type: str
    payload: dict[str, Any]
    source_id: str
    market_id: str
    symbol: str | None = None
    source_ts: str | None = None
    raw_sample: dict[str, Any] | None = None
    retry_count: int = 0
    created_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    )
    last_error: str | None = None
    _buffer: "MarketDataBuffer | None" = field(default=None, repr=False, compare=False)
    _queue: asyncio.Queue | None = field(default=None, repr=False, compare=False)
    _settled: bool = field(default=False, repr=False, compare=False)

    async def ack(self) -> None:
        if self._buffer is None:
            raise RuntimeError("buffer_item_not_enqueued")
        await self._buffer.ack(self)

    async def nack(self, error: str, *, max_retries: int = 3) -> bool:
        if self._buffer is None:
            raise RuntimeError("buffer_item_not_enqueued")
        return await self._buffer.nack(self, error, max_retries=max_retries)


class MarketDataBuffer:
    def __init__(
        self, *, capacities: dict[str, int] | None = None,
        policies: dict[str, str] | None = None,
    ):
        capacities = capacities or {}
        self.policies = {**DROP_POLICIES, **(policies or {})}
        if set(self.policies) != set(DATA_TYPES):
            raise ValueError("policies must define exactly the supported data types")
        if any(value not in {"drop_oldest", "no_drop"} for value in self.policies.values()):
            raise ValueError("unsupported_queue_policy")
        self.queues = {
            kind: asyncio.Queue(maxsize=capacities.get(kind, 1000))
            for kind in DATA_TYPES
        }
        self._retry_queues = {kind: asyncio.Queue() for kind in DATA_TYPES}
        if any(queue.maxsize <= 0 for queue in self.queues.values()):
            raise ValueError("queue capacities must be positive")
        self.dead_letters: list[BufferItem] = []
        self.dropped_counts = {kind: 0 for kind in DATA_TYPES}
        self._available = asyncio.Condition()

    async def put(self, item: BufferItem) -> None:
        if item.data_type not in self.queues:
            raise ValueError(f"unsupported_data_type:{item.data_type}")
        queue = self.queues[item.data_type]
        item._buffer = self
        item._queue = queue
        item._settled = False
        if self.policies[item.data_type] == "drop_oldest" and queue.full():
            dropped = queue.get_nowait()
            queue.task_done()
            self.dropped_counts[item.data_type] += 1
            dropped._settled = True
        await queue.put(item)
        async with self._available:
            self._available.notify_all()

    async def get(self, data_type: str) -> BufferItem:
        if data_type not in self.queues:
            raise ValueError(f"unsupported_data_type:{data_type}")
        async with self._available:
            while True:
                for queue in (self._retry_queues[data_type], self.queues[data_type]):
                    if not queue.empty():
                        return queue.get_nowait()
                await self._available.wait()

    async def get_any(self) -> BufferItem:
        async with self._available:
            while True:
                for kind in DATA_TYPES:
                    for queue in (self._retry_queues[kind], self.queues[kind]):
                        if not queue.empty():
                            return queue.get_nowait()
                await self._available.wait()

    async def ack(self, item: BufferItem) -> None:
        self._assert_pending(item)
        item._queue.task_done()
        item._settled = True

    async def nack(self, item: BufferItem, error: str, *, max_retries: int = 3) -> bool:
        self._assert_pending(item)
        if max_retries < 0:
            raise ValueError("max_retries must be non-negative")
        item.last_error = error
        item.retry_count += 1
        item._queue.task_done()
        item._settled = True
        if item.retry_count <= max_retries:
            retry_queue = self._retry_queues[item.data_type]
            item._queue = retry_queue
            item._settled = False
            retry_queue.put_nowait(item)
            async with self._available:
                self._available.notify_all()
            return True
        self.dead_letters.append(item)
        return False

    @staticmethod
    def _assert_pending(item: BufferItem) -> None:
        if item._settled or item._buffer is None or item._queue is None:
            raise RuntimeError("buffer_item_already_settled")

    async def drain(self, data_type: str | None = None) -> list[BufferItem]:
        kinds = (data_type,) if data_type is not None else DATA_TYPES
        if any(kind not in self.queues for kind in kinds):
            raise ValueError("unsupported_data_type")
        drained = []
        for kind in kinds:
            for queue in (self._retry_queues[kind], self.queues[kind]):
                while not queue.empty():
                    item = queue.get_nowait()
                    queue.task_done()
                    item._settled = True
                    drained.append(item)
        return drained

    async def recover_dead_letters(self, *, reset_retries: bool = True) -> int:
        items, self.dead_letters = self.dead_letters, []
        recovered = 0
        for item in items:
            if reset_retries:
                item.retry_count = 0
            item._queue = self._retry_queues[item.data_type]
            item._settled = False
            self._retry_queues[item.data_type].put_nowait(item)
            recovered += 1
        if recovered:
            async with self._available:
                self._available.notify_all()
        return recovered

    async def join(self, data_type: str | None = None) -> None:
        kinds = (data_type,) if data_type is not None else DATA_TYPES
        queues = [queue for kind in kinds
                  for queue in (self._retry_queues[kind], self.queues[kind])]
        while True:
            await asyncio.gather(*(queue.join() for queue in queues))
            if all(queue._unfinished_tasks == 0 for queue in queues):
                return

    def empty(self) -> bool:
        return all(
            queue.empty()
            for kind in DATA_TYPES
            for queue in (self._retry_queues[kind], self.queues[kind])
        )
