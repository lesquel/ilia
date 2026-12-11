"""Redis-backed evaluation queue for multi-replica deployments.

One LIST holds pending submission IDs; each API process runs a background worker
that `BRPOP`s and hands work to the same `RunEvaluation.execute` callback as the
in-process queue. Horizontal scale is safe: Redis delivers each job to exactly
one consumer.
"""

import asyncio
import contextlib
from collections.abc import Awaitable, Callable
from uuid import UUID

import redis.asyncio as aioredis
import structlog

from app.core.config import Settings
from app.features.evaluation.domain.ports import EvaluationQueue
from app.features.evaluation.infrastructure.queue import InProcessEvaluationQueue

logger = structlog.get_logger()

DEFAULT_QUEUE_KEY = "ilia:evaluation:pending"


class RedisEvaluationQueue:
    def __init__(
        self,
        redis_url: str,
        runner: Callable[[UUID], Awaitable[object]],
        *,
        queue_key: str = DEFAULT_QUEUE_KEY,
    ) -> None:
        self._runner = runner
        self._queue_key = queue_key
        self._redis = aioredis.from_url(redis_url, decode_responses=True)
        self._tasks: set[asyncio.Task[object]] = set()
        self._worker: asyncio.Task[None] | None = None
        self._running = False

    async def start(self) -> None:
        """Begin consuming. Called from the application lifespan."""
        if self._worker is not None:
            return
        self._running = True
        self._worker = asyncio.create_task(self._consume_loop())
        logger.info("evaluation_redis_worker_started", queue_key=self._queue_key)

    async def stop(self) -> None:
        """Stop consuming and close the client. Called at shutdown."""
        self._running = False
        if self._worker is not None:
            self._worker.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await self._worker
            self._worker = None
        await self.drain()
        await self._redis.aclose()

    async def enqueue(self, submission_id: UUID) -> None:
        await self._redis.lpush(self._queue_key, str(submission_id))

    async def pending_count(self) -> int:
        """Jobs waiting in Redis, not yet claimed by a worker."""
        return int(await self._redis.llen(self._queue_key))

    async def drain(self) -> None:
        """Wait for evaluations this process started. Used by tests and shutdown."""
        if self._tasks:
            await asyncio.gather(*list(self._tasks), return_exceptions=True)

    async def _consume_loop(self) -> None:
        while self._running:
            try:
                # Short timeout so shutdown does not block on an empty queue.
                popped = await self._redis.brpop(self._queue_key, timeout=1)
            except asyncio.CancelledError:
                raise
            except Exception:
                logger.exception("evaluation_redis_brpop_failed")
                await asyncio.sleep(1)
                continue

            if popped is None:
                continue

            _, raw_id = popped
            try:
                submission_id = UUID(raw_id.decode() if isinstance(raw_id, bytes) else raw_id)
            except ValueError:
                logger.warning("evaluation_redis_invalid_job_id", raw=raw_id)
                continue

            task = asyncio.create_task(self._run(submission_id))
            self._tasks.add(task)
            task.add_done_callback(self._tasks.discard)

    async def _run(self, submission_id: UUID) -> None:
        try:
            await self._runner(submission_id)
        except Exception:
            logger.exception("evaluation_task_crashed", submission_id=str(submission_id))


def build_evaluation_queue(
    settings: Settings,
    runner: Callable[[UUID], Awaitable[object]],
) -> EvaluationQueue:
    url = settings.redis_url.strip()
    if url:
        return RedisEvaluationQueue(url, runner)
    return InProcessEvaluationQueue(runner)
