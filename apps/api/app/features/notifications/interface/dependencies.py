from typing import Annotated

import structlog
from fastapi import Depends, Request

from app.core.config import Settings
from app.core.database import Database
from app.features.notifications.domain.ports import AchievementUnlockStore, NotificationStore
from app.features.notifications.infrastructure.memory_repository import (
    InMemoryAchievementUnlockStore,
    InMemoryNotificationStore,
)
from app.features.notifications.infrastructure.sql_repository import (
    SqlAchievementUnlockStore,
    SqlNotificationStore,
)


def build_notifications_container(
    settings: Settings, database: Database | None = None
) -> dict[str, object]:
    if database is None:
        structlog.get_logger().warning(
            "notifications_using_in_memory_repositories",
            detail="ILIA_DATABASE_URL is not set; notifications will be lost on restart",
        )
        return {
            "unlocks": InMemoryAchievementUnlockStore(),
            "notifications": InMemoryNotificationStore(),
        }

    return {
        "unlocks": SqlAchievementUnlockStore(database),
        "notifications": SqlNotificationStore(database),
    }


def get_unlocks(request: Request) -> AchievementUnlockStore:
    return request.app.state.notifications["unlocks"]  # type: ignore[no-any-return]


def get_notifications(request: Request) -> NotificationStore:
    return request.app.state.notifications["notifications"]  # type: ignore[no-any-return]


UnlocksDep = Annotated[AchievementUnlockStore, Depends(get_unlocks)]
NotificationsDep = Annotated[NotificationStore, Depends(get_notifications)]
