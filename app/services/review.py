from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from uuid import UUID
from sqlalchemy import select, func
from decimal import Decimal
from app.models.review import Review
from app.models.user import User
from app.repositories.review import review_repository
from app.repositories.plan import plan_repository
from app.repositories.user import user_repository
from app.schemas.review import ReviewCreateSchema

class ReviewService:
    async def create_review(self, db: AsyncSession, reviewer: User, review_data: ReviewCreateSchema) -> Review:
        """
        Creates a review for a user, validating that both users participated in the plan,
        and updates the reviewed user's average rating.
        """
        if reviewer.id == review_data.reviewed_user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You cannot review yourself"
            )

        # Validate reviewer participated
        reviewer_part = await plan_repository.get_participant(db, review_data.plan_id, reviewer.id)
        if not reviewer_part or reviewer_part.status != "APPROVED":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You did not participate in this plan"
            )

        # Validate reviewed user participated
        reviewed_part = await plan_repository.get_participant(db, review_data.plan_id, review_data.reviewed_user_id)
        if not reviewed_part or reviewed_part.status != "APPROVED":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The reviewed user did not participate in this plan"
            )

        # Create review
        review_dict = review_data.model_dump()
        review_dict["reviewer_id"] = reviewer.id

        review = Review(**review_dict)
        db.add(review)
        await db.commit()
        await db.refresh(review)

        # Recalculate average rating
        result = await db.execute(
            select(func.avg(Review.rating)).where(Review.reviewed_user_id == review_data.reviewed_user_id)
        )
        avg_rating = result.scalar()
        if avg_rating is not None:
            reviewed_user = await user_repository.get(db, review_data.reviewed_user_id)
            if reviewed_user:
                reviewed_user.rating = Decimal(str(round(float(avg_rating), 2)))
                db.add(reviewed_user)
                await db.commit()

        return review

    async def get_user_reviews(self, db: AsyncSession, user_id: UUID) -> List[Review]:
        """
        Fetch all reviews for a user.
        """
        return await review_repository.get_reviews_by_user_id(db, user_id)

review_service = ReviewService()
