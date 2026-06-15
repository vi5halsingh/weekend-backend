from datetime import datetime
from pydantic import BaseModel, Field
from uuid import UUID
from decimal import Decimal
from typing import Optional
from app.schemas.user import UserPublicSchema

class ReviewCreateSchema(BaseModel):
    reviewed_user_id: UUID
    plan_id: UUID
    rating: Decimal = Field(..., ge=1.0, le=5.0)
    comment: Optional[str] = Field(None, max_length=1000)

class ReviewResponseSchema(BaseModel):
    id: UUID
    reviewer_id: UUID
    reviewed_user_id: UUID
    plan_id: UUID
    rating: Decimal
    comment: Optional[str]
    created_at: datetime
    reviewer: UserPublicSchema

    class Config:
        from_attributes = True
