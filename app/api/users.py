from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Any, List
from uuid import UUID
from app.core.dependencies import get_db, get_current_user
from app.models.user import User
from app.schemas.user import UserPrivateSchema, UserPublicSchema, UserUpdateSchema
from app.schemas.response import SuccessResponseSchema
from app.services.user import user_service

router = APIRouter(prefix="/users", tags=["Users"])

@router.get(
    "",
    response_model=SuccessResponseSchema[List[UserPublicSchema]]
)
async def list_users(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Retrieve all users except the current logged-in user (for discovery).
    """
    from sqlalchemy import select
    result = await db.execute(select(User).where(User.id != current_user.id))
    users = result.scalars().all()
    return {
        "success": True,
        "message": "Users list retrieved successfully",
        "data": users
    }

@router.get(
    "/me",
    response_model=SuccessResponseSchema[UserPrivateSchema]
)
async def get_my_profile(
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Retrieve details of the currently authenticated user.
    """
    return {
        "success": True,
        "message": "Profile retrieved successfully",
        "data": current_user
    }

@router.put(
    "/me",
    response_model=SuccessResponseSchema[UserPrivateSchema]
)
async def update_my_profile(
    update_data: UserUpdateSchema,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Update details of the currently authenticated user.
    """
    updated_user = await user_service.update_user(db, current_user, update_data)
    return {
        "success": True,
        "message": "Profile updated successfully",
        "data": updated_user
    }

@router.get(
    "/{id}",
    response_model=SuccessResponseSchema[UserPublicSchema]
)
async def get_user_profile(
    id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Retrieve public profile details of another user by ID.
    """
    user = await user_service.get_user(db, id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return {
        "success": True,
        "message": "User profile retrieved successfully",
        "data": user
    }
