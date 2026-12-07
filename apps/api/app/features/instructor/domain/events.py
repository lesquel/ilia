"""Events the instructor feature publishes (see docs/arquitectura/eventos-dominio.md)."""

from dataclasses import dataclass
from datetime import datetime
from typing import ClassVar
from uuid import UUID

from app.core.events import DomainEvent
from app.features.catalog.domain.entities import CourseStatus


@dataclass(frozen=True, kw_only=True)
class CourseStatusChanged(DomainEvent):
    """Shared payload of the two course lifecycle events."""

    course_id: UUID
    slug: str
    title: str
    instructor_id: UUID
    instructor_name: str
    # Who pressed the button. Usually the owner, but an admin may act on any
    # course (see `CourseOwnership`), and the audit trail must name the person
    # who did it, not the course's author.
    actor_id: UUID
    actor_name: str
    previous_status: CourseStatus
    new_status: CourseStatus
    published_at: datetime | None


@dataclass(frozen=True, kw_only=True)
class CoursePublished(CourseStatusChanged):
    name: ClassVar[str] = "course.published"


@dataclass(frozen=True, kw_only=True)
class CourseUnpublished(CourseStatusChanged):
    name: ClassVar[str] = "course.unpublished"
