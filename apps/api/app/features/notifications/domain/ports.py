from typing import Protocol
from uuid import UUID

from app.features.notifications.domain.entities import AchievementUnlock, Notification


class AchievementUnlockStore(Protocol):
    async def list_for_user(self, user_id: UUID) -> list[AchievementUnlock]: ...

    async def insert(self, unlock: AchievementUnlock) -> None: ...


class NotificationStore(Protocol):
    async def list_for_user(
        self, *, user_id: UUID, unread_only: bool = False, limit: int = 50
    ) -> list[Notification]: ...

    async def insert(self, notification: Notification) -> None: ...

    async def mark_read(self, *, user_id: UUID, notification_id: UUID) -> bool: ...

    async def mark_all_read(self, *, user_id: UUID) -> int: ...

    async def count_unread(self, *, user_id: UUID) -> int: ...
