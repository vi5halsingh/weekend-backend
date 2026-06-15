from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Any, List
from uuid import UUID
from app.core.dependencies import get_db, get_current_user
from app.models.user import User
from app.schemas.notification import NotificationResponseSchema
from app.schemas.response import SuccessResponseSchema
from app.services.notification import notification_service

router = APIRouter(prefix="/notifications", tags=["Notifications"])

@router.get(
    "",
    response_model=SuccessResponseSchema[List[NotificationResponseSchema]]
)
async def list_notifications(
    skip: int = Query(0),
    limit: int = Query(50),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Retrieve all notifications (read/unread) sent to the logged-in user.
    """
    notifications = await notification_service.get_user_notifications(db, current_user.id, skip, limit)
    return {
        "success": True,
        "message": "Notifications retrieved successfully",
        "data": notifications
    }

@router.put(
    "/{id}/read",
    response_model=SuccessResponseSchema[NotificationResponseSchema]
)
async def mark_notification_read(
    id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Mark a notification as read.
    """
    updated_notification = await notification_service.mark_as_read(db, id, current_user.id)
    return {
        "success": True,
        "message": "Notification marked as read successfully",
        "data": updated_notification
    }
