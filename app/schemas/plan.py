from datetime import date as date_type, time as time_type, datetime
from typing import Optional
from pydantic import BaseModel, Field
from uuid import UUID
from decimal import Decimal
from app.schemas.user import UserPublicSchema

class PlanCreateSchema(BaseModel):
    title: str = Field(..., min_length=2, max_length=255)
    description: str = Field(..., min_length=10)
    activity_type: str = Field(..., max_length=100)
    date: date_type
    start_time: time_type
    end_time: time_type
    budget: Decimal = Field(..., ge=0)
    skill_level: str = Field(..., description="BEGINNER, INTERMEDIATE, or ADVANCED")
    max_participants: int = Field(..., ge=1)
    approval_mode: str = Field("AUTO", description="AUTO or MANUAL")
    latitude: Decimal
    longitude: Decimal
    city: str = Field(..., max_length=100)

class PlanUpdateSchema(BaseModel):
    title: Optional[str] = Field(None, min_length=2, max_length=255)
    description: Optional[str] = Field(None, min_length=10)
    activity_type: Optional[str] = Field(None, max_length=100)
    date: Optional[date_type] = None
    start_time: Optional[time_type] = None
    end_time: Optional[time_type] = None
    budget: Optional[Decimal] = Field(None, ge=0)
    skill_level: Optional[str] = None
    max_participants: Optional[int] = Field(None, ge=1)
    approval_mode: Optional[str] = None
    status: Optional[str] = None  # DRAFT, ACTIVE, COMPLETED, ARCHIVED
    latitude: Optional[Decimal] = None
    longitude: Optional[Decimal] = None
    city: Optional[str] = Field(None, max_length=100)

class PlanResponseSchema(BaseModel):
    id: UUID
    creator_id: UUID
    creator: UserPublicSchema
    title: str
    description: str
    activity_type: str
    date: date_type
    start_time: time_type
    end_time: time_type
    budget: Decimal
    skill_level: str
    max_participants: int
    approval_mode: str
    status: str
    latitude: Decimal
    longitude: Decimal
    city: str
    joining_rate: Optional[Decimal] = None
    created_at: datetime
    updated_at: datetime
    
    # Computed fields for frontend benefit
    participant_count: int = 0
    participant_status: Optional[str] = None  # PENDING, APPROVED, REJECTED, CANCELLED, or null

    class Config:
        from_attributes = True

class ParticipantResponseSchema(BaseModel):
    id: UUID
    plan_id: UUID
    user_id: UUID
    status: str
    user: UserPublicSchema

    class Config:
        from_attributes = True
