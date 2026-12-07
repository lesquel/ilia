"""In-process domain events.

A tiny publish/subscribe bus, dependency-free on purpose. A use case that has
just changed state publishes a fact ("a course was published"); other features
react without the producer knowing they exist.

Guarantees, stated plainly because they are limits as much as features:

- In-process and synchronous: `publish` returns after every handler has run.
- At-most-once and not durable: an event lives only in memory. If the process
  dies between the state change and the handlers, the event is lost. There is
  no outbox and no retry.
- Handlers are isolated: one that raises is logged and skipped, and neither the
  other handlers nor the producer ever see the exception.
"""

from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field, fields
from datetime import datetime
from enum import Enum
from typing import Any, ClassVar
from uuid import UUID, uuid4

import structlog


def _current_request_id() -> str | None:
    """The correlation id bound by `CorrelationIdMiddleware`, if any."""
    value = structlog.contextvars.get_contextvars().get("request_id")
    return str(value) if value is not None else None


@dataclass(frozen=True, kw_only=True)
class DomainEvent:
    """Base of every event: who, when and under which request it happened.

    `occurred_at` has no default: the producer passes the injected clock's
    reading, so events are testable without sleeping and never read the wall
    clock themselves.
    """

    name: ClassVar[str] = "domain.event"

    occurred_at: datetime
    event_id: UUID = field(default_factory=uuid4)
    request_id: str | None = field(default_factory=_current_request_id)

    def payload(self) -> dict[str, object]:
        """The event-specific fields, JSON-friendly, without the envelope."""
        envelope = {"occurred_at", "event_id", "request_id"}
        return {
            item.name: _jsonable(getattr(self, item.name))
            for item in fields(self)
            if item.name not in envelope
        }


def _jsonable(value: object) -> object:
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, UUID):
        return str(value)
    if isinstance(value, datetime):
        return value.isoformat()
    return value


# Variance is not worth the complexity here: handlers are registered against the
# concrete event class they expect.
Handler = Callable[[Any], Awaitable[None]]


class EventBus:
    def __init__(self) -> None:
        self._handlers: dict[type[DomainEvent], list[Handler]] = {}

    def subscribe[E: DomainEvent](
        self, event_type: type[E], handler: Callable[[E], Awaitable[None]]
    ) -> None:
        self._handlers.setdefault(event_type, []).append(handler)

    async def publish(self, event: DomainEvent) -> None:
        """Deliver to every handler of the event's exact type.

        Never raises because of a handler: the state change has already
        happened, and failing the request over a side effect would report an
        error for work that was done.
        """
        # Resolved per call, not at import: a module-level logger is cached once
        # logging is configured and then ignores `structlog.testing.capture_logs`.
        logger = structlog.get_logger()
        logger.info(
            "event_published",
            event_name=event.name,
            event_id=str(event.event_id),
            request_id=event.request_id,
            occurred_at=event.occurred_at.isoformat(),
            payload=event.payload(),
        )

        for handler in list(self._handlers.get(type(event), [])):
            handler_name = _handler_name(handler)
            try:
                await handler(event)
            except Exception as error:
                logger.exception(
                    "event_handler_failed",
                    event_name=event.name,
                    event_id=str(event.event_id),
                    request_id=event.request_id,
                    handler=handler_name,
                    error=type(error).__name__,
                )
            else:
                logger.info(
                    "event_handled",
                    event_name=event.name,
                    event_id=str(event.event_id),
                    request_id=event.request_id,
                    handler=handler_name,
                )


def _handler_name(handler: Handler) -> str:
    # A bound method reports "Class.method", which is what an operator needs.
    return str(getattr(handler, "__qualname__", type(handler).__name__))
