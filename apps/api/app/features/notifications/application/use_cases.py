from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from app.features.auth.domain.ports import Clock
from app.features.notifications.domain.achievements import ACHIEVEMENT_CATALOG, definition_for
from app.features.notifications.domain.entities import (
    AchievementUnlock,
    Notification,
    NotificationKind,
)
from app.features.notifications.domain.ports import AchievementUnlockStore, NotificationStore


@dataclass(frozen=True)
class ProgressSnapshot:
    completed_lessons: int
    passed_activities: int
    finished_courses: int


@dataclass(frozen=True)
class SyncResult:
    achievements: list[str]
    newly_unlocked: list[str]
    notifications_created: int


class SyncAchievements:
    def __init__(
        self,
        *,
        unlocks: AchievementUnlockStore,
        notifications: NotificationStore,
        clock: Clock,
    ) -> None:
        self._unlocks = unlocks
        self._notifications = notifications
        self._clock = clock

    async def execute(self, *, user_id: UUID, progress: ProgressSnapshot) -> SyncResult:
        lessons = max(0, progress.completed_lessons)
        practices = max(0, progress.passed_activities)
        finished = max(0, progress.finished_courses)

        already = {row.achievement_id for row in await self._unlocks.list_for_user(user_id)}
        newly: list[str] = []
        notifications_created = 0
        now = self._clock.now()

        for definition in ACHIEVEMENT_CATALOG:
            if definition.id in already:
                continue
            if not definition.earned_at(
                lessons=lessons, practices=practices, finished_courses=finished
            ):
                continue

            await self._unlocks.insert(
                AchievementUnlock(
                    user_id=user_id,
                    achievement_id=definition.id,
                    unlocked_at=now,
                )
            )
            newly.append(definition.id)

            notification = Notification.create(
                user_id=user_id,
                kind=NotificationKind.ACHIEVEMENT_UNLOCKED,
                title=f"Logro desbloqueado: {definition.title}",
                body=definition.criterion,
                payload={"achievement_id": definition.id},
                at=now,
            )
            await self._notifications.insert(notification)
            notifications_created += 1

        all_unlocked = sorted(already | set(newly))
        return SyncResult(
            achievements=all_unlocked,
            newly_unlocked=newly,
            notifications_created=notifications_created,
        )


class ListNotifications:
    def __init__(self, *, notifications: NotificationStore) -> None:
        self._notifications = notifications

    async def execute(self, *, user_id: UUID, unread_only: bool) -> list[Notification]:
        return await self._notifications.list_for_user(
            user_id=user_id, unread_only=unread_only
        )


class MarkNotificationRead:
    def __init__(self, *, notifications: NotificationStore) -> None:
        self._notifications = notifications

    async def execute(self, *, user_id: UUID, notification_id: UUID) -> bool:
        return await self._notifications.mark_read(user_id=user_id, notification_id=notification_id)


class MarkAllNotificationsRead:
    def __init__(self, *, notifications: NotificationStore) -> None:
        self._notifications = notifications

    async def execute(self, *, user_id: UUID) -> int:
        return await self._notifications.mark_all_read(user_id=user_id)


class CountUnreadNotifications:
    def __init__(self, *, notifications: NotificationStore) -> None:
        self._notifications = notifications

    async def execute(self, *, user_id: UUID) -> int:
        return await self._notifications.count_unread(user_id=user_id)