from datetime import datetime
from pydantic import BaseModel, Field
from uuid import UUID

class ReportCreateSchema(BaseModel):
    reported_user_id: UUID
    reason: str = Field(..., min_length=2, max_length=255)
    description: str = Field(..., min_length=10, max_length=2000)

class ReportResponseSchema(BaseModel):
    id: UUID
    reporter_id: UUID
    reported_user_id: UUID
    reason: str
    description: str
    status: str  # OPEN, UNDER_REVIEW, RESOLVED
    created_at: datetime

    class Config:
        from_attributes = True
