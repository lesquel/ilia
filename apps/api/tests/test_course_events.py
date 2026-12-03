"""Publishing and unpublishing emit events, and the audit consumer records them."""

from dataclasses import replace
from datetime import UTC, datetime
from uuid import UUID, uuid4

import pytest

from app.core.events import EventBus
from app.features.admin.application.use_cases import RecordCourseStatusAudit
from app.features.admin.domain.entities import AuditAction
from app.features.admin.infrastructure.memory_repository import InMemoryAuditLog
from app.features.auth.domain.entities import Email, Role, User
from app.features.catalog.domain.entities import (
    Course,
    CourseStatus,
    Lesson,
    LessonKind,
    Level,
    Module,
    Slug,
)
from app.features.instructor.application.use_cases import PublishCourse, UnpublishCourse
from app.features.instructor.domain.errors import CourseNotReadyError, NotYourCourseError
from app.features.instructor.domain.events import CoursePublished, CourseUnpublished
from tests.fakes import FrozenClock

NOW = datetime(2026, 9, 8, 12, 0, tzinfo=UTC)


class Courses:
    """Serves and updates one in-memory store, standing in for repository and writer."""

    def __init__(self, course: Course, *, fail_on_write: bool = False) -> None:
        self.store = {course.id: course}
        self.fail_on_write = fail_on_write

    async def get_by_id(self, course_id: UUID) -> Course | None:
        return self.store.get(course_id)

    async def set_status(
        self, *, course_id: UUID, status: CourseStatus, published_at: datetime | None
    ) -> None:
        if self.fail_on_write:
            raise RuntimeError("database down")
        self.store[course_id] = replace(
            self.store[course_id], status=status, published_at=published_at
        )


def make_user(role: Role = Role.INSTRUCTOR) -> User:
    return User(
        id=uuid4(),
        email=Email("eduardo@manta.gob.ec"),
        full_name="Eduardo Calvache",
        password_hash="x",
        role=role,
    )


def make_course(
    owner: User, *, ready: bool = True, status: CourseStatus = CourseStatus.DRAFT
) -> Course:
    modules = (
        [
            Module(
                id=uuid4(),
                title="Módulo 1",
                position=1,
                lessons=[Lesson(id=uuid4(), title="L1", kind=LessonKind.TEXT, position=1)],
            )
        ]
        if ready
        else []
    )
    return Course(
        id=uuid4(),
        slug=Slug("prompting-docentes"),
        title="Prompting para docentes",
        summary="Un resumen suficientemente largo para publicar",
        description="",
        level=Level.BEGINNER,
        status=status,
        instructor_id=owner.id,
        instructor_name=owner.full_name,
        modules=modules,
    )


class Harness:
    def __init__(self, course: Course, *, fail_on_write: bool = False) -> None:
        self.courses = Courses(course, fail_on_write=fail_on_write)
        self.bus = EventBus()
        self.audit = InMemoryAuditLog()
        RecordCourseStatusAudit(audit=self.audit).subscribe_to(self.bus)
        self.published: list[CoursePublished] = []
        self.unpublished: list[CourseUnpublished] = []
        self.bus.subscribe(CoursePublished, self._on_published)
        self.bus.subscribe(CourseUnpublished, self._on_unpublished)

    async def _on_published(self, event: CoursePublished) -> None:
        self.published.append(event)

    async def _on_unpublished(self, event: CourseUnpublished) -> None:
        self.unpublished.append(event)

    def publish(self) -> PublishCourse:
        return PublishCourse(
            courses=self.courses,  # type: ignore[arg-type]
            writer=self.courses,  # type: ignore[arg-type]
            clock=FrozenClock(NOW),
            events=self.bus,
        )

    def unpublish(self) -> UnpublishCourse:
        return UnpublishCourse(
            courses=self.courses,  # type: ignore[arg-type]
            writer=self.courses,  # type: ignore[arg-type]
            clock=FrozenClock(NOW),
            events=self.bus,
        )


class TestPublish:
    async def test_publishing_a_ready_course_emits_one_event_and_one_audit_entry(self) -> None:
        owner = make_user()
        course = make_course(owner)
        h = Harness(course)

        await h.publish().execute(user=owner, course_id=course.id)

        assert len(h.published) == 1
        event = h.published[0]
        assert event.previous_status is CourseStatus.DRAFT
        assert event.new_status is CourseStatus.PUBLISHED
        assert event.course_id == course.id
        assert event.slug == "prompting-docentes"
        assert event.instructor_id == owner.id
        assert event.published_at == NOW
        assert event.occurred_at == NOW

        entries = await h.audit.recent()
        assert len(entries) == 1
        entry = entries[0]
        assert entry.action is AuditAction.COURSE_PUBLISHED
        assert entry.target_type == "course"
        assert entry.target_id == course.id
        assert entry.actor_id == owner.id
        assert entry.detail == {
            "from": "draft",
            "to": "published",
            "event_id": str(event.event_id),
            "slug": "prompting-docentes",
        }

    async def test_a_course_that_is_not_ready_emits_nothing_and_audits_nothing(self) -> None:
        owner = make_user()
        course = make_course(owner, ready=False)
        h = Harness(course)

        with pytest.raises(CourseNotReadyError):
            await h.publish().execute(user=owner, course_id=course.id)

        assert h.published == []
        assert await h.audit.count() == 0

    async def test_someone_elses_course_emits_nothing(self) -> None:
        course = make_course(make_user())
        h = Harness(course)

        with pytest.raises(NotYourCourseError):
            await h.publish().execute(user=make_user(), course_id=course.id)

        assert h.published == []
        assert await h.audit.count() == 0

    async def test_a_failed_write_emits_nothing(self) -> None:
        owner = make_user()
        course = make_course(owner)
        h = Harness(course, fail_on_write=True)

        with pytest.raises(RuntimeError):
            await h.publish().execute(user=owner, course_id=course.id)

        assert h.published == []
        assert await h.audit.count() == 0

    async def test_an_admin_publishing_is_the_audited_actor(self) -> None:
        owner = make_user()
        admin = make_user(Role.ADMIN)
        course = make_course(owner)
        h = Harness(course)

        await h.publish().execute(user=admin, course_id=course.id)

        entry = (await h.audit.recent())[0]
        assert entry.actor_id == admin.id
        assert h.published[0].instructor_id == owner.id

    async def test_a_broken_consumer_does_not_fail_the_publication(self) -> None:
        owner = make_user()
        course = make_course(owner)
        h = Harness(course)

        async def broken(event: CoursePublished) -> None:
            raise RuntimeError("boom")

        h.bus.subscribe(CoursePublished, broken)

        result = await h.publish().execute(user=owner, course_id=course.id)

        assert result.status is CourseStatus.PUBLISHED


class TestUnpublish:
    async def test_unpublishing_emits_an_event_and_an_audit_entry(self) -> None:
        owner = make_user()
        course = make_course(owner, status=CourseStatus.PUBLISHED)
        h = Harness(course)

        await h.unpublish().execute(user=owner, course_id=course.id)

        assert len(h.unpublished) == 1
        assert h.unpublished[0].previous_status is CourseStatus.PUBLISHED
        assert h.unpublished[0].new_status is CourseStatus.ARCHIVED
        entry = (await h.audit.recent())[0]
        assert entry.action is AuditAction.COURSE_UNPUBLISHED
        assert entry.detail["from"] == "published"
        assert entry.detail["to"] == "archived"

    async def test_unpublishing_a_draft_emits_nothing(self) -> None:
        owner = make_user()
        course = make_course(owner)
        h = Harness(course)

        with pytest.raises(Exception):  # noqa: B017 - NotPublishedError, asserted via effects
            await h.unpublish().execute(user=owner, course_id=course.id)

        assert h.unpublished == []
        assert await h.audit.count() == 0
