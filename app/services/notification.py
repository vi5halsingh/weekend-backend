from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from uuid import UUID
import logging
from app.models.notification import Notification
from app.repositories.notification import notification_repository

logger = logging.getLogger("uvicorn")

class NotificationService:
    async def send_notification(self, db: AsyncSession, user_id: UUID, title: str, message: str) -> Notification:
        """
        Creates a notification database record and initiates a background push notification via Celery.
        """
        noti = Notification(
            user_id=user_id,
            title=title,
            message=message,
            read=False
        )
        db.add(noti)
        await db.commit()
        await db.refresh(noti)

        # Enqueue background Celery task (dynamic import to prevent import loops)
        try:
            from app.workers.celery import send_push_notification_task
            send_push_notification_task.delay(str(user_id), title, message)
        except Exception as e:
            logger.warning(f"Could not dispatch Celery task (Redis/Celery may not be running): {e}")

        return noti

    async def get_user_notifications(
        self, db: AsyncSession, user_id: UUID, skip: int = 0, limit: int = 50
    ) -> List[Notification]:
        """
        Retrieves paginated list of notifications for user.
        """
        return await notification_repository.get_notifications_for_user(db, user_id, skip, limit)

    async def mark_as_read(self, db: AsyncSession, notification_id: UUID, user_id: UUID) -> Notification:
        """
        Marks a specific notification as read.
        """
        noti = await notification_repository.get(db, notification_id)
        if not noti:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
        
        if noti.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to edit this notification"
            )

        noti.read = True
        db.add(noti)
        await db.commit()
        await db.refresh(noti)
        return noti

notification_service = NotificationService()
