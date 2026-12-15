"""Job queue abstraction: in-process threads for dev, RQ for production."""

from __future__ import annotations

import logging
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from threading import Lock
from typing import Any, Protocol

from .config import get_settings

logger = logging.getLogger(__name__)


class JobQueue(Protocol):
    def enqueue_deployment(self, deployment_id: str) -> None: ...


class QueueMetricsProvider(Protocol):
    """Optional capability rendered by ``/metrics`` as queue gauges."""

    def job_counts(self) -> dict[str, int]: ...


class DeduplicatingJobQueue(Protocol):
    """Optional capability: report a deployment the backend already knows.

    Startup recovery uses it to re-enqueue persisted queued deployments
    without submitting a duplicate for a job that is still pending or running.
    """

    def has_deployment(self, deployment_id: str) -> bool: ...


@dataclass(frozen=True)
class QueueSnapshot:
    """Best-effort view of the deployment queue for the metrics endpoint."""

    up: bool
    jobs: dict[str, int]


class ThreadJobQueue:
    """Development fallback. Jobs do not survive a process restart."""

    def __init__(self, workers: int = 2):
        self._executor = ThreadPoolExecutor(
            max_workers=max(1, workers),
            thread_name_prefix="linsec-deploy",
        )
        self._lock = Lock()
        self._active: set[str] = set()
        self._queued = 0
        self._started = 0
        self._failed = 0

    def enqueue_deployment(self, deployment_id: str) -> None:
        from .workers.deployment_worker import run_deployment

        with self._lock:
            if deployment_id in self._active:
                return
            self._active.add(deployment_id)
            self._queued += 1
        self._executor.submit(self._run, run_deployment, deployment_id)

    def has_deployment(self, deployment_id: str) -> bool:
        with self._lock:
            return deployment_id in self._active

    def _run(self, job: Callable[[str], Any], deployment_id: str) -> None:
        with self._lock:
            self._queued -= 1
            self._started += 1
        try:
            job(deployment_id)
        except Exception:  # a failed job must not kill the worker
            with self._lock:
                self._failed += 1
            logger.exception("deployment job %s failed", deployment_id)
        finally:
            with self._lock:
                self._started -= 1
                self._active.discard(deployment_id)

    def job_counts(self) -> dict[str, int]:
        with self._lock:
            return {
                "queued": self._queued,
                "started": self._started,
                "failed": self._failed,
            }


class RqJobQueue:
    """Production queue backed by Redis + RQ."""

    def __init__(self, redis_url: str):
        from redis import Redis
        from rq import Queue

        # Short timeouts: the same connection serves the /metrics snapshot and
        # must not hang a scrape when Redis is unreachable.
        self._connection = Redis.from_url(
            redis_url, socket_connect_timeout=1, socket_timeout=2
        )
        self._queue = Queue("deployments", connection=self._connection)

    def enqueue_deployment(self, deployment_id: str) -> None:
        self._queue.enqueue(
            "backend.workers.deployment_worker.run_deployment",
            deployment_id,
            job_id=self._job_id(deployment_id),
            job_timeout="30m",
            result_ttl=86400,
            failure_ttl=86400,
        )

    @staticmethod
    def _job_id(deployment_id: str) -> str:
        """Deterministic id so recovery can tell whether the job already exists."""
        return f"linsec-deployment-{deployment_id}"

    def has_deployment(self, deployment_id: str) -> bool:
        from rq.exceptions import NoSuchJobError
        from rq.job import Job

        try:
            Job.fetch(self._job_id(deployment_id), connection=self._connection)
        except NoSuchJobError:
            return False
        return True

    def job_counts(self) -> dict[str, int]:
        queue = self._queue
        return {
            "queued": queue.count,
            "started": queue.started_job_registry.count,
            "scheduled": queue.scheduled_job_registry.count,
            "deferred": queue.deferred_job_registry.count,
            "finished": queue.finished_job_registry.count,
            "failed": queue.failed_job_registry.count,
        }


_queue: JobQueue | None = None


def get_queue() -> JobQueue:
    global _queue
    if _queue is None:
        settings = get_settings()
        if settings.redis_url:
            logger.info("Using RQ deployment queue")
            _queue = RqJobQueue(settings.redis_url)
        else:
            logger.info("Using in-process deployment queue")
            _queue = ThreadJobQueue(settings.deployment_worker_threads)
    return _queue


def set_queue(queue: JobQueue | None) -> None:
    """Testing/embedding hook."""
    global _queue
    _queue = queue


def queue_snapshot() -> QueueSnapshot:
    """Return queue depth for ``/metrics``. Never raises."""
    provider = getattr(_queue, "job_counts", None)
    if provider is None:
        return QueueSnapshot(up=True, jobs={})
    try:
        return QueueSnapshot(up=True, jobs=dict(provider()))
    except Exception:  # metrics must not fail the scrape
        logger.warning("deployment queue metrics unavailable", exc_info=True)
        return QueueSnapshot(up=False, jobs={})
