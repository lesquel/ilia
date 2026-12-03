"""The in-process event bus: delivery, isolation and correlation."""

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import ClassVar

import pytest
import structlog
from structlog.testing import capture_logs

from app.core.events import DomainEvent, EventBus

AT = datetime(2026, 9, 8, 12, 0, tzinfo=UTC)


@dataclass(frozen=True, kw_only=True)
class Pinged(DomainEvent):
    name: ClassVar[str] = "test.pinged"

    value: int


@dataclass(frozen=True, kw_only=True)
class Ponged(DomainEvent):
    name: ClassVar[str] = "test.ponged"


@pytest.fixture(autouse=True)
def clean_contextvars() -> None:
    structlog.contextvars.clear_contextvars()


class TestDelivery:
    async def test_every_subscriber_receives_the_event(self) -> None:
        bus = EventBus()
        seen: list[str] = []

        async def first(event: Pinged) -> None:
            seen.append(f"first:{event.value}")

        async def second(event: Pinged) -> None:
            seen.append(f"second:{event.value}")

        bus.subscribe(Pinged, first)
        bus.subscribe(Pinged, second)

        await bus.publish(Pinged(occurred_at=AT, value=7))

        assert seen == ["first:7", "second:7"]

    async def test_only_subscribers_of_that_event_type_run(self) -> None:
        bus = EventBus()
        seen: list[object] = []

        async def on_pong(event: Ponged) -> None:
            seen.append(event)

        bus.subscribe(Ponged, on_pong)

        await bus.publish(Pinged(occurred_at=AT, value=1))

        assert seen == []

    async def test_publishing_without_subscribers_is_fine(self) -> None:
        await EventBus().publish(Pinged(occurred_at=AT, value=1))


class TestIsolation:
    async def test_a_failing_handler_does_not_block_the_others_or_the_producer(self) -> None:
        bus = EventBus()
        seen: list[int] = []

        async def broken(event: Pinged) -> None:
            raise RuntimeError("boom")

        async def healthy(event: Pinged) -> None:
            seen.append(event.value)

        bus.subscribe(Pinged, broken)
        bus.subscribe(Pinged, healthy)

        with capture_logs() as logs:
            await bus.publish(Pinged(occurred_at=AT, value=3))  # must not raise

        assert seen == [3]
        failed = [entry for entry in logs if entry["event"] == "event_handler_failed"]
        assert len(failed) == 1
        assert failed[0]["error"] == "RuntimeError"
        assert failed[0]["handler"].endswith("broken")
        assert failed[0]["event_id"]
        handled = [entry for entry in logs if entry["event"] == "event_handled"]
        assert len(handled) == 1
        assert handled[0]["handler"].endswith("healthy")


class TestEnvelope:
    def test_each_event_gets_its_own_id(self) -> None:
        assert Pinged(occurred_at=AT, value=1).event_id != Pinged(occurred_at=AT, value=1).event_id

    def test_it_carries_the_request_id_when_one_is_bound(self) -> None:
        structlog.contextvars.bind_contextvars(request_id="req-123")

        assert Pinged(occurred_at=AT, value=1).request_id == "req-123"

    def test_it_has_none_outside_a_request(self) -> None:
        assert Pinged(occurred_at=AT, value=1).request_id is None

    async def test_publication_is_logged_with_the_request_id_and_payload(self) -> None:
        structlog.contextvars.bind_contextvars(request_id="req-9")
        bus = EventBus()

        with capture_logs() as logs:
            await bus.publish(Pinged(occurred_at=AT, value=5))

        published = [entry for entry in logs if entry["event"] == "event_published"]
        assert published[0]["request_id"] == "req-9"
        assert published[0]["payload"] == {"value": 5}
