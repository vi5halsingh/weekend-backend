from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Any, List
from uuid import UUID
from app.core.dependencies import get_db, get_current_user
from app.models.user import User
from app.schemas.review import ReviewCreateSchema, ReviewResponseSchema
from app.schemas.response import SuccessResponseSchema
from app.services.review import review_service

router = APIRouter(prefix="/reviews", tags=["Reviews"])

@router.post(
    "",
    response_model=SuccessResponseSchema[ReviewResponseSchema],
    status_code=status.HTTP_201_CREATED
)
async def create_review(
    review_data: ReviewCreateSchema,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Submit a review and rating for another user whom you shared a plan with.
    """
    review = await review_service.create_review(db, current_user, review_data)
    return {
        "success": True,
        "message": "Review submitted successfully",
        "data": review
    }

@router.get(
    "/user/{id}",
    response_model=SuccessResponseSchema[List[ReviewResponseSchema]]
)
async def list_user_reviews(
    id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Retrieve all reviews written for a specific user.
    """
    reviews = await review_service.get_user_reviews(db, id)
    return {
        "success": True,
        "message": "Reviews retrieved successfully",
        "data": reviews
    }
