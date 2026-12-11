"""In-app notifications and progressive achievement sync."""

from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Query
from pydantic import BaseModel, Field

from app.features.auth.interface.dependencies import ClockDep, CurrentUser
from app.features.notifications.application.use_cases import (
    ListNotifications,
    MarkAllNotificationsRead,
    MarkNotificationRead,
    ProgressSnapshot,
    SyncAchievements,
)
from app.features.notifications.domain.entities import Notification
from app.features.notifications.interface.dependencies import NotificationsDep, UnlocksDep

achievements_router = APIRouter(prefix="/achievements", tags=["achievements"])
notifications_router = APIRouter(prefix="/notifications", tags=["notifications"])


class SyncAchievementsRequest(BaseModel):
    completed_lessons: int = Field(ge=0)
    passed_activities: int = Field(ge=0)
    finished_courses: int = Field(ge=0)


class SyncAchievementsResponse(BaseModel):
    achievements: list[str]
    newly_unlocked: list[str]
    notifications_created: int


@achievements_router.post("/sync", response_model=SyncAchievementsResponse)
async def sync_achievements(
    payload: SyncAchievementsRequest,
    user: CurrentUser,
    unlocks: UnlocksDep,
    notifications: NotificationsDep,
    clock: ClockDep,
) -> SyncAchievementsResponse:
    result = await SyncAchievements(
        unlocks=unlocks,
        notifications=notifications,
        clock=clock,
    ).execute(
        user_id=user.id,
        progress=ProgressSnapshot(
            completed_lessons=payload.completed_lessons,
            passed_activities=payload.passed_activities,
            finished_courses=payload.finished_courses,
        ),
    )
    return SyncAchievementsResponse(
        achievements=result.achievements,
        newly_unlocked=result.newly_unlocked,
        notifications_created=result.notifications_created,
    )


class NotificationResponse(BaseModel):
    id: UUID
    kind: str
    title: str
    body: str
    payload: dict[str, object]
    read_at: datetime | None
    created_at: datetime | None

    @classmethod
    def from_entity(cls, item: Notification) -> "NotificationResponse":
        return cls(
            id=item.id,
            kind=item.kind.value,
            title=item.title,
            body=item.body,
            payload=item.payload,
            read_at=item.read_at,
            created_at=item.created_at,
        )


class NotificationListResponse(BaseModel):
    items: list[NotificationResponse]
    unread_count: int


@notifications_router.get("", response_model=NotificationListResponse)
async def list_notifications(
    user: CurrentUser,
    notifications: NotificationsDep,
    unread_only: bool = Query(default=False),
) -> NotificationListResponse:
    store = notifications
    items = await ListNotifications(notifications=store).execute(
        user_id=user.id, unread_only=unread_only
    )
    unread_count = await store.count_unread(user_id=user.id)
    return NotificationListResponse(
        items=[NotificationResponse.from_entity(item) for item in items],
        unread_count=unread_count,
    )


class MarkReadResponse(BaseModel):
    ok: bool


@notifications_router.post("/{notification_id}/read", response_model=MarkReadResponse)
async def mark_notification_read(
    notification_id: UUID,
    user: CurrentUser,
    notifications: NotificationsDep,
) -> MarkReadResponse:
    ok = await MarkNotificationRead(notifications=notifications).execute(
        user_id=user.id, notification_id=notification_id
    )
    return MarkReadResponse(ok=ok)


class MarkAllReadResponse(BaseModel):
    marked: int


@notifications_router.post("/read-all", response_model=MarkAllReadResponse)
async def mark_all_notifications_read(
    user: CurrentUser,
    notifications: NotificationsDep,
) -> MarkAllReadResponse:
    marked = await MarkAllNotificationsRead(notifications=notifications).execute(user_id=user.id)
    return MarkAllReadResponse(marked=marked)
