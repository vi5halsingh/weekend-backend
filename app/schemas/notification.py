from datetime import datetime
from pydantic import BaseModel
from uuid import UUID

class NotificationResponseSchema(BaseModel):
    id: UUID
    user_id: UUID
    title: str
    message: str
    read: bool
    created_at: datetime

    class Config:
        from_attributes = True
