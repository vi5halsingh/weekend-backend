from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.user import User, Interest
from app.repositories.base import BaseRepository

class UserRepository(BaseRepository[User]):
    def __init__(self) -> None:
        super().__init__(User)

    async def get_by_email(self, db: AsyncSession, email: str) -> Optional[User]:
        """
        Fetch a user by email address.
        """
        result = await db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def get_by_google_id(self, db: AsyncSession, google_id: str) -> Optional[User]:
        """
        Fetch a user by their Google OAuth ID.
        """
        result = await db.execute(select(User).where(User.google_id == google_id))
        return result.scalar_one_or_none()

    async def get_or_create_interests(self, db: AsyncSession, interest_names: List[str]) -> List[Interest]:
        """
        Translates a list of interest names to Interest instances, creating missing ones in the DB.
        """
        interests: List[Interest] = []
        for name in interest_names:
            name_clean: str = name.strip().lower()
            if not name_clean:
                continue
            # Select or Insert
            result = await db.execute(select(Interest).where(Interest.name == name_clean))
            interest: Optional[Interest] = result.scalar_one_or_none()
            if not interest:
                interest = Interest(name=name_clean)
                db.add(interest)
                await db.commit()
                await db.refresh(interest)
            interests.append(interest)
        return interests

user_repository = UserRepository()
