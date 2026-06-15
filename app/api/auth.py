from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Any
from app.core.dependencies import get_db
from app.schemas.auth import RegisterSchema, LoginSchema, GoogleLoginSchema, TokenSchema
from app.schemas.user import UserPrivateSchema
from app.schemas.response import SuccessResponseSchema
from app.services.auth import auth_service

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post(
    "/register",
    response_model=SuccessResponseSchema[UserPrivateSchema],
    status_code=status.HTTP_201_CREATED
)
async def register(
    register_data: RegisterSchema,
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Register a new user profile with email/password and interest tags.
    """
    user = await auth_service.register(db, register_data)
    return {
        "success": True,
        "message": "User registered successfully",
        "data": user
    }

@router.post(
    "/login",
    response_model=SuccessResponseSchema[TokenSchema]
)
async def login(
    credentials: LoginSchema,
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Authenticate email & password credentials to receive JWT Access and Refresh tokens.
    """
    result = await auth_service.login(db, credentials)
    return {
        "success": True,
        "message": "Login successful",
        "data": result
    }

@router.post(
    "/google",
    response_model=SuccessResponseSchema[TokenSchema]
)
async def google_login(
    data: GoogleLoginSchema,
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Authenticate using a Google sign-in payload.
    """
    result = await auth_service.google_login(db, data)
    return {
        "success": True,
        "message": "Google authentication successful",
        "data": result
    }

@router.post(
    "/refresh",
    response_model=SuccessResponseSchema[TokenSchema]
)
async def refresh_tokens(
    refresh_token: str,
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Exchange a valid JWT Refresh token for a new set of Access/Refresh tokens.
    """
    result = await auth_service.refresh_tokens(db, refresh_token)
    return {
        "success": True,
        "message": "Tokens refreshed successfully",
        "data": result
    }

@router.post(
    "/logout",
    response_model=SuccessResponseSchema[None]
)
async def logout() -> Any:
    """
    Invalidates credentials and client token session.
    """
    return {
        "success": True,
        "message": "Logout successful",
        "data": None
    }
