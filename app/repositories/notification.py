from typing import List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from app.models.notification import Notification
from app.repositories.base import BaseRepository

class NotificationRepository(BaseRepository[Notification]):
    def __init__(self) -> None:
        super().__init__(Notification)

    async def get_notifications_for_user(
        self, db: AsyncSession, user_id: UUID, skip: int = 0, limit: int = 50
    ) -> List[Notification]:
        """
        Fetch all notifications for a user (unread and read), sorted by creation date.
        """
        result = await db.execute(
            select(Notification)
            .where(Notification.user_id == user_id)
            .order_by(Notification.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_unread_notifications_for_user(
        self, db: AsyncSession, user_id: UUID
    ) -> List[Notification]:
        """
        Fetch only unread notifications for a user.
        """
        result = await db.execute(
            select(Notification)
            .where(
                and_(
                    Notification.user_id == user_id,
                    Notification.read == False
                )
            )
            .order_by(Notification.created_at.desc())
        )
        return list(result.scalars().all())

notification_repository = NotificationRepository()
