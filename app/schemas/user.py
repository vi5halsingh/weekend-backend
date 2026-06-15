from typing import List, Optional
from pydantic import BaseModel, EmailStr, Field
from uuid import UUID
from decimal import Decimal
from datetime import datetime

class InterestBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)

class InterestSchema(InterestBase):
    id: UUID

    class Config:
        from_attributes = True

class UserBase(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    gender: str = Field(..., description="MALE, FEMALE, or OTHER")
    age: int = Field(..., ge=18, le=120)
    profession: str = Field(..., min_length=2, max_length=100)
    company: Optional[str] = Field(None, max_length=100)
    college: Optional[str] = Field(None, max_length=100)
    bio: Optional[str] = Field(None, max_length=1000)
    profile_photo: Optional[str] = None
    
    # Location coordinates
    city: str = Field(..., max_length=100)
    state: str = Field(..., max_length=100)
    country: str = Field(..., max_length=100)
    latitude: Decimal
    longitude: Decimal

class UserPublicSchema(BaseModel):
    id: UUID
    full_name: str
    profession: str
    company: Optional[str] = None
    college: Optional[str] = None
    bio: Optional[str] = None
    profile_photo: Optional[str] = None
    rating: Decimal
    interests: List[InterestSchema] = []

    class Config:
        from_attributes = True

class UserPrivateSchema(UserBase):
    id: UUID
    rating: Decimal
    phone_number: Optional[str] = None
    whatsapp_number: Optional[str] = None
    interests: List[InterestSchema] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class UserUpdateSchema(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=100)
    gender: Optional[str] = None
    age: Optional[int] = Field(None, ge=18, le=120)
    profession: Optional[str] = Field(None, min_length=2, max_length=100)
    company: Optional[str] = Field(None, max_length=100)
    college: Optional[str] = Field(None, max_length=100)
    bio: Optional[str] = Field(None, max_length=1000)
    profile_photo: Optional[str] = None
    phone_number: Optional[str] = Field(None, max_length=20)
    whatsapp_number: Optional[str] = Field(None, max_length=20)
    city: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=100)
    country: Optional[str] = Field(None, max_length=100)
    latitude: Optional[Decimal] = None
    longitude: Optional[Decimal] = None
    interests: Optional[List[str]] = None

    class Config:
        from_attributes = True
