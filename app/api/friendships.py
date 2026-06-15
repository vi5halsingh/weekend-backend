from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Any, List
from uuid import UUID
from app.core.dependencies import get_db, get_current_user
from app.models.user import User
from app.schemas.friendship import (
    FriendRequestCreateSchema,
    FriendRequestResponseSchema,
    FriendshipResponseSchema,
)
from app.schemas.response import SuccessResponseSchema
from app.services.friendship import friendship_service

router = APIRouter(prefix="/friends", tags=["Friendships"])

@router.post(
    "/request",
    response_model=SuccessResponseSchema[FriendRequestResponseSchema],
    status_code=status.HTTP_201_CREATED
)
async def send_friend_request(
    request_data: FriendRequestCreateSchema,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Send a friend request to another user.
    """
    req = await friendship_service.send_friend_request(db, current_user, request_data.receiver_id)
    return {
        "success": True,
        "message": "Friend request sent successfully",
        "data": req
    }

@router.post(
    "/accept",
    response_model=SuccessResponseSchema[FriendshipResponseSchema]
)
async def accept_friend_request(
    request_id: UUID = Query(..., description="ID of the friend request to accept"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Accept a received friend request.
    """
    friendship = await friendship_service.accept_friend_request(db, request_id, current_user)
    
    # Enrich response to match FriendshipResponseSchema
    friend_user = friendship.user_two if friendship.user_one_id == current_user.id else friendship.user_one
    data = {
        "id": friendship.id,
        "user_one_id": friendship.user_one_id,
        "user_two_id": friendship.user_two_id,
        "created_at": friendship.created_at,
        "friend": friend_user
    }
    return {
        "success": True,
        "message": "Friend request accepted successfully",
        "data": data
    }

@router.post(
    "/reject",
    response_model=SuccessResponseSchema[FriendRequestResponseSchema]
)
async def reject_friend_request(
    request_id: UUID = Query(..., description="ID of the friend request to reject"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Reject a received friend request.
    """
    req = await friendship_service.reject_friend_request(db, request_id, current_user)
    return {
        "success": True,
        "message": "Friend request rejected successfully",
        "data": req
    }

@router.get(
    "",
    response_model=SuccessResponseSchema[List[FriendshipResponseSchema]]
)
async def list_friends(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Retrieve all established friendships for the authenticated user.
    """
    friends = await friendship_service.list_friendships(db, current_user.id)
    return {
        "success": True,
        "message": "Friends list retrieved successfully",
        "data": friends
    }

@router.get(
    "/pending",
    response_model=SuccessResponseSchema[List[FriendRequestResponseSchema]]
)
async def list_pending_requests(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Retrieve all pending friend requests received by the authenticated user.
    """
    requests = await friendship_service.get_pending_requests(db, current_user.id)
    return {
        "success": True,
        "message": "Pending friend requests retrieved successfully",
        "data": requests
    }
