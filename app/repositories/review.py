from typing import List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.models.review import Review
from app.repositories.base import BaseRepository

class ReviewRepository(BaseRepository[Review]):
    def __init__(self) -> None:
        super().__init__(Review)

    async def get_reviews_by_user_id(self, db: AsyncSession, user_id: UUID) -> List[Review]:
        """
        Fetch all reviews left for a specific user, preloading reviewer details.
        """
        result = await db.execute(
            select(Review)
            .where(Review.reviewed_user_id == user_id)
            .options(selectinload(Review.reviewer))
            .order_by(Review.created_at.desc())
        )
        return list(result.scalars().all())

review_repository = ReviewRepository()
