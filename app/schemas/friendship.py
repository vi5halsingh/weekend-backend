from datetime import datetime
from pydantic import BaseModel
from uuid import UUID
from app.schemas.user import UserPublicSchema

class FriendRequestCreateSchema(BaseModel):
    receiver_id: UUID

class FriendRequestResponseSchema(BaseModel):
    id: UUID
    sender_id: UUID
    receiver_id: UUID
    status: str  # PENDING, ACCEPTED, REJECTED
    created_at: datetime
    sender: UserPublicSchema
    receiver: UserPublicSchema

    class Config:
        from_attributes = True

class FriendshipResponseSchema(BaseModel):
    id: UUID
    user_one_id: UUID
    user_two_id: UUID
    created_at: datetime
    friend: UserPublicSchema  # Details of the OTHER user in the friendship

    class Config:
        from_attributes = True
