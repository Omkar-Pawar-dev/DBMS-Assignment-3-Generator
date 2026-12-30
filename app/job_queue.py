"""
Lightweight in-process FIFO queue for throttling resource-heavy
assignment generation jobs (MySQL + Faker + Graphviz + FPDF2).

Defaults are tuned for low-RAM / low-CPU deployments (1 active job at a time).
Override via environment variables:
  - MAX_CONCURRENT_JOBS (default: 1)
  - MAX_QUEUE_SIZE (default: 20)
  - QUEUE_WAIT_TIMEOUT_SECONDS (default: 180)
"""

from __future__ import annotations

import asyncio
import os
import time
import uuid
from collections import deque
from dataclasses import dataclass, field


def _env_int(name: str, default: int, *, minimum: int) -> int:
    raw = os.getenv(name, "").strip()
    if not raw:
        return default
    try:
        return max(minimum, int(raw))
    except ValueError:
        return default


class QueueFullError(Exception):
    """Raised when the waiting queue is at capacity."""


class QueueTimeoutError(Exception):
    """Raised when a queued ticket waits longer than the configured timeout."""


@dataclass
class QueueTicket:
    ticket_id: str
    enqueued_at: float = field(default_factory=time.monotonic)
    started_at: float | None = None
    event: asyncio.Event = field(default_factory=asyncio.Event)
    status: str = "queued"  # queued | running | done | cancelled


class GenerationQueue:
    """Async FIFO concurrency limiter with live position and ETA reporting."""

    def __init__(
        self,
        max_concurrent: int | None = None,
        max_queue_size: int | None = None,
        wait_timeout: int | None = None,
    ) -> None:
        self.max_concurrent = (
            max_concurrent
            if max_concurrent is not None
            else _env_int("MAX_CONCURRENT_JOBS", 1, minimum=1)
        )
        self.max_queue_size = (
            max_queue_size
            if max_queue_size is not None
            else _env_int("MAX_QUEUE_SIZE", 20, minimum=1)
        )
        self.wait_timeout = (
            wait_timeout
            if wait_timeout is not None
            else _env_int("QUEUE_WAIT_TIMEOUT_SECONDS", 180, minimum=5)
        )

        self._lock = asyncio.Lock()
        self._active: dict[str, QueueTicket] = {}
        self._waiting: deque[QueueTicket] = deque()
        self._recent_durations: deque[float] = deque(maxlen=15)

    def _avg_duration(self) -> float:
        if not self._recent_durations:
            return 4.0
        return sum(self._recent_durations) / len(self._recent_durations)

    def _wake_next_locked(self) -> None:
        while self._waiting and len(self._active) < self.max_concurrent:
            next_ticket = self._waiting.popleft()
            if next_ticket.status == "cancelled":
                continue
            next_ticket.status = "running"
            next_ticket.started_at = time.monotonic()
            self._active[next_ticket.ticket_id] = next_ticket
            next_ticket.event.set()

    async def acquire(self, ticket_id: str | None = None) -> tuple[QueueTicket, float]:
        """
        Acquire an execution slot in FIFO order.
        Returns (ticket, wait_seconds).
        """
        tid = (ticket_id or "").strip()[:64] or uuid.uuid4().hex
        ticket = QueueTicket(ticket_id=tid)

        async with self._lock:
            if len(self._active) < self.max_concurrent and not self._waiting:
                ticket.status = "running"
                ticket.started_at = time.monotonic()
                ticket.event.set()
                self._active[tid] = ticket
                return ticket, 0.0

            if len(self._waiting) >= self.max_queue_size:
                raise QueueFullError(
                    f"Queue is full ({self.max_queue_size} waiting). Please try again shortly."
                )

            self._waiting.append(ticket)

        try:
            await asyncio.wait_for(ticket.event.wait(), timeout=self.wait_timeout)
        except (asyncio.TimeoutError, asyncio.CancelledError) as exc:
            async with self._lock:
                if ticket in self._waiting:
                    self._waiting.remove(ticket)
                if ticket.status == "queued":
                    ticket.status = "cancelled"
                elif ticket.ticket_id in self._active:
                    # Slot was granted right as timeout/cancel fired; release cleanly
                    self._active.pop(ticket.ticket_id, None)
                    self._wake_next_locked()
            if isinstance(exc, asyncio.TimeoutError):
                raise QueueTimeoutError(
                    "Timed out waiting in queue. Please try again in a moment."
                ) from exc
            raise

        waited = max(0.0, (ticket.started_at or time.monotonic()) - ticket.enqueued_at)
        return ticket, waited

    async def release(self, ticket: QueueTicket, duration_seconds: float | None = None) -> None:
        """Release an active slot and wake the next waiting ticket."""
        async with self._lock:
            if ticket.ticket_id in self._active:
                self._active.pop(ticket.ticket_id, None)
            ticket.status = "done"
            if duration_seconds is not None and duration_seconds > 0:
                self._recent_durations.append(duration_seconds)
            self._wake_next_locked()

    async def snapshot(self, ticket_id: str | None = None) -> dict:
        """Return live queue stats and optional position/ETA for a specific ticket."""
        avg = self._avg_duration()
        async with self._lock:
            active_count = len(self._active)
            waiting_count = len(self._waiting)
            status = "idle"
            position = 0
            eta_seconds = 0

            if ticket_id:
                tid = ticket_id.strip()[:64]
                if tid in self._active:
                    status = "running"
                    position = 0
                    eta_seconds = 0
                else:
                    for idx, item in enumerate(self._waiting):
                        if item.ticket_id == tid:
                            status = "queued"
                            position = idx + 1
                            eta_seconds = int(round((position / self.max_concurrent) * avg))
                            break

            if status == "idle" and waiting_count > 0:
                eta_seconds = int(round(((waiting_count + 1) / self.max_concurrent) * avg))

            return {
                "active": active_count,
                "max_concurrent": self.max_concurrent,
                "waiting": waiting_count,
                "max_queue_size": self.max_queue_size,
                "avg_duration_seconds": round(avg, 1),
                "status": status,
                "position": position,
                "estimated_wait_seconds": eta_seconds,
            }


generation_queue = GenerationQueue()
