from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from app.models.user import User
from app.repositories.user import user_repository
from app.schemas.user import UserUpdateSchema

class UserService:
    async def get_user(self, db: AsyncSession, user_id: UUID) -> Optional[User]:
        """
        Retrieves a user profile by ID.
        """
        return await user_repository.get(db, user_id)

    async def update_user(self, db: AsyncSession, user: User, update_data: UserUpdateSchema) -> User:
        """
        Updates profile data and handles interest updates.
        """
        update_dict = update_data.model_dump(exclude_unset=True, exclude={"interests"})

        # Handle interest changes if specified
        if update_data.interests is not None:
            db_interests = await user_repository.get_or_create_interests(db, update_data.interests)
            user.interests = db_interests

        # Update core fields
        for field, value in update_dict.items():
            setattr(user, field, value)

        db.add(user)
        await db.commit()
        await db.refresh(user)
        return user

user_service = UserService()
