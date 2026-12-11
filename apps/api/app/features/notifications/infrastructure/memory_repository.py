from datetime import UTC, datetime
from uuid import UUID

from app.features.notifications.domain.entities import AchievementUnlock, Notification


class InMemoryAchievementUnlockStore:
    def __init__(self) -> None:
        self._rows: dict[tuple[UUID, str], AchievementUnlock] = {}

    async def list_for_user(self, user_id: UUID) -> list[AchievementUnlock]:
        return [row for (uid, _), row in self._rows.items() if uid == user_id]

    async def insert(self, unlock: AchievementUnlock) -> None:
        key = (unlock.user_id, unlock.achievement_id)
        if key not in self._rows:
            stamped = AchievementUnlock(
                user_id=unlock.user_id,
                achievement_id=unlock.achievement_id,
                unlocked_at=unlock.unlocked_at or datetime.now(UTC),
            )
            self._rows[key] = stamped


class InMemoryNotificationStore:
    def __init__(self) -> None:
        self._rows: list[Notification] = []

    async def list_for_user(
        self, *, user_id: UUID, unread_only: bool = False, limit: int = 50
    ) -> list[Notification]:
        rows = [row for row in self._rows if row.user_id == user_id]
        if unread_only:
            rows = [row for row in rows if row.read_at is None]
        oldest = datetime.min.replace(tzinfo=UTC)
        rows.sort(key=lambda item: item.created_at or oldest, reverse=True)
        return rows[:limit]

    async def insert(self, notification: Notification) -> None:
        self._rows.append(notification)

    async def mark_read(self, *, user_id: UUID, notification_id: UUID) -> bool:
        for row in self._rows:
            if row.user_id == user_id and row.id == notification_id and row.read_at is None:
                row.read_at = datetime.now(UTC)
                return True
        return False

    async def mark_all_read(self, *, user_id: UUID) -> int:
        count = 0
        now = datetime.now(UTC)
        for row in self._rows:
            if row.user_id == user_id and row.read_at is None:
                row.read_at = now
                count += 1
        return count

    async def count_unread(self, *, user_id: UUID) -> int:
        return sum(1 for row in self._rows if row.user_id == user_id and row.read_at is None)
