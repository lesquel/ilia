from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from uuid import UUID, uuid4


class NotificationKind(StrEnum):
    ACHIEVEMENT_UNLOCKED = "achievement_unlocked"
    SYSTEM = "system"
    BILLING = "billing"


@dataclass(frozen=True)
class AchievementUnlock:
    user_id: UUID
    achievement_id: str
    unlocked_at: datetime | None = None


@dataclass
class Notification:
    id: UUID
    user_id: UUID
    kind: NotificationKind
    title: str
    body: str
    payload: dict[str, object] = field(default_factory=dict)
    read_at: datetime | None = None
    created_at: datetime | None = None

    @classmethod
    def create(
        cls,
        *,
        user_id: UUID,
        kind: NotificationKind,
        title: str,
        body: str = "",
        payload: dict[str, object] | None = None,
        at: datetime | None = None,
    ) -> "Notification":
        return cls(
            id=uuid4(),
            user_id=user_id,
            kind=kind,
            title=title,
            body=body,
            payload=payload or {},
            created_at=at,
        )
