from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlalchemy import func, select, update

from app.core.database import Database
from app.features.notifications.domain.entities import (
    AchievementUnlock,
    Notification,
    NotificationKind,
)

from .models import AchievementUnlockModel, NotificationModel


def _to_notification(row: NotificationModel) -> Notification:
    return Notification(
        id=row.id,
        user_id=row.user_id,
        kind=NotificationKind(row.kind),
        title=row.title,
        body=row.body,
        payload=dict(row.payload or {}),
        read_at=row.read_at,
        created_at=row.created_at,
    )


class SqlAchievementUnlockStore:
    def __init__(self, database: Database) -> None:
        self._db = database

    async def list_for_user(self, user_id: UUID) -> list[AchievementUnlock]:
        async with self._db.session() as session:
            rows = (
                (
                    await session.execute(
                        select(AchievementUnlockModel).where(
                            AchievementUnlockModel.user_id == user_id
                        )
                    )
                )
                .scalars()
                .all()
            )
        return [
            AchievementUnlock(
                user_id=row.user_id,
                achievement_id=row.achievement_id,
                unlocked_at=row.unlocked_at,
            )
            for row in rows
        ]

    async def insert(self, unlock: AchievementUnlock) -> None:
        async with self._db.session() as session:
            session.add(
                AchievementUnlockModel(
                    id=uuid4(),
                    user_id=unlock.user_id,
                    achievement_id=unlock.achievement_id,
                    unlocked_at=unlock.unlocked_at or datetime.now(UTC),
                )
            )


class SqlNotificationStore:
    def __init__(self, database: Database) -> None:
        self._db = database

    async def list_for_user(
        self, *, user_id: UUID, unread_only: bool = False, limit: int = 50
    ) -> list[Notification]:
        statement = (
            select(NotificationModel)
            .where(NotificationModel.user_id == user_id)
            .order_by(NotificationModel.created_at.desc())
            .limit(limit)
        )
        if unread_only:
            statement = statement.where(NotificationModel.read_at.is_(None))

        async with self._db.session() as session:
            rows = (await session.execute(statement)).scalars().all()

        return [_to_notification(row) for row in rows]

    async def insert(self, notification: Notification) -> None:
        async with self._db.session() as session:
            session.add(
                NotificationModel(
                    id=notification.id,
                    user_id=notification.user_id,
                    kind=notification.kind.value,
                    title=notification.title,
                    body=notification.body,
                    payload=dict(notification.payload),
                    read_at=notification.read_at,
                    created_at=notification.created_at,
                )
            )

    async def mark_read(self, *, user_id: UUID, notification_id: UUID) -> bool:
        async with self._db.session() as session:
            result = await session.execute(
                update(NotificationModel)
                .where(
                    NotificationModel.id == notification_id,
                    NotificationModel.user_id == user_id,
                    NotificationModel.read_at.is_(None),
                )
                .values(read_at=datetime.now(UTC))
            )
            return int(getattr(result, "rowcount", 0) or 0) > 0

    async def mark_all_read(self, *, user_id: UUID) -> int:
        async with self._db.session() as session:
            result = await session.execute(
                update(NotificationModel)
                .where(
                    NotificationModel.user_id == user_id,
                    NotificationModel.read_at.is_(None),
                )
                .values(read_at=datetime.now(UTC))
            )
            return int(getattr(result, "rowcount", 0) or 0)

    async def count_unread(self, *, user_id: UUID) -> int:
        async with self._db.session() as session:
            count = await session.execute(
                select(func.count(NotificationModel.id)).where(
                    NotificationModel.user_id == user_id,
                    NotificationModel.read_at.is_(None),
                )
            )
            return int(count.scalar_one())
