"""Non-overlapping polling jobs with rate limiting and backoff."""
from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Awaitable, Callable

from radar.streams.rate_limiter import RateLimiter


@dataclass
class PollingJob:
    key: str
    exchange_id: str
    callback: Callable[[], Awaitable[object]]
    interval: float
    transport: str = "rest"
    failures: int = 0
    last_error: str | None = None


class PollingScheduler:
    def __init__(
        self, *, rate_limiter: RateLimiter | None = None,
        max_backoff: float = 60.0,
    ):
        if max_backoff <= 0:
            raise ValueError("max_backoff must be positive")
        self.rate_limiter = rate_limiter or RateLimiter()
        self.max_backoff = max_backoff
        self.jobs: dict[str, PollingJob] = {}
        self._tasks: dict[str, asyncio.Task] = {}
        self._stopping = asyncio.Event()

    def add_job(
        self, key: str, exchange_id: str, callback: Callable[[], Awaitable[object]],
        *, interval: float, transport: str = "rest",
    ) -> bool:
        if interval <= 0:
            raise ValueError("interval must be positive")
        if key in self.jobs:
            return False
        self.jobs[key] = PollingJob(key, exchange_id, callback, interval, transport)
        if self._tasks:
            self._tasks[key] = asyncio.create_task(self._run(self.jobs[key]))
        return True

    async def remove_job(self, key: str) -> bool:
        job = self.jobs.pop(key, None)
        task = self._tasks.pop(key, None)
        if task is not None:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
        return job is not None

    async def start(self) -> None:
        if self._tasks:
            return
        self._stopping.clear()
        self._tasks = {
            key: asyncio.create_task(self._run(job), name=f"poll:{key}")
            for key, job in self.jobs.items()
        }

    async def _run(self, job: PollingJob) -> None:
        delay = 0.0
        while not self._stopping.is_set():
            if delay:
                try:
                    await asyncio.wait_for(self._stopping.wait(), timeout=delay)
                    return
                except asyncio.TimeoutError:
                    pass
            try:
                await self.rate_limiter.acquire(job.exchange_id, job.transport)
                await job.callback()
                job.failures = 0
                job.last_error = None
                delay = job.interval
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                job.failures += 1
                job.last_error = f"{type(exc).__name__}: {exc}"
                delay = min(self.max_backoff, job.interval * (2 ** min(job.failures, 20)))

    async def stop(self) -> None:
        self._stopping.set()
        tasks = tuple(self._tasks.values())
        for task in tasks:
            task.cancel()
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
        self._tasks.clear()
