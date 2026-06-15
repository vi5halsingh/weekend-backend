from typing import List, Optional
from pydantic import BaseModel, EmailStr, Field
from decimal import Decimal
from app.schemas.user import UserPrivateSchema

class RegisterSchema(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)
    gender: str = Field(..., description="MALE, FEMALE, or OTHER")
    age: int = Field(..., ge=18, le=120)
    profession: str = Field(..., min_length=2, max_length=100)
    company: Optional[str] = None
    college: Optional[str] = None
    bio: Optional[str] = None
    profile_photo: Optional[str] = None
    phone_number: str = Field(..., min_length=5, max_length=20)
    whatsapp_number: str = Field(..., min_length=5, max_length=20)
    city: str = Field(..., max_length=100)
    state: str = Field(..., max_length=100)
    country: str = Field(..., max_length=100)
    latitude: Decimal
    longitude: Decimal
    interests: List[str] = Field(default=[], description="List of interest names")

class LoginSchema(BaseModel):
    email: EmailStr
    password: str

class TokenSchema(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"
    user: UserPrivateSchema

class RefreshSchema(BaseModel):
    refresh_token: str

class GoogleLoginSchema(BaseModel):
    google_id: str
    email: EmailStr
    full_name: str
    profile_photo: Optional[str] = None
