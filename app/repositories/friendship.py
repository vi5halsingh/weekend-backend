from typing import Optional, List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from sqlalchemy.orm import selectinload
from app.models.friendship import FriendRequest, Friendship
from app.repositories.base import BaseRepository

class FriendshipRepository(BaseRepository[Friendship]):
    def __init__(self) -> None:
        super().__init__(Friendship)

    async def get_friend_request(
        self, db: AsyncSession, sender_id: UUID, receiver_id: UUID
    ) -> Optional[FriendRequest]:
        """
        Get a friend request between two users.
        """
        result = await db.execute(
            select(FriendRequest).where(
                and_(
                    FriendRequest.sender_id == sender_id,
                    FriendRequest.receiver_id == receiver_id
                )
            )
        )
        return result.scalar_one_or_none()

    async def get_friend_request_by_id(self, db: AsyncSession, request_id: UUID) -> Optional[FriendRequest]:
        """
        Get a friend request by its ID.
        """
        result = await db.execute(select(FriendRequest).where(FriendRequest.id == request_id))
        return result.scalar_one_or_none()

    async def create_friend_request(
        self, db: AsyncSession, sender_id: UUID, receiver_id: UUID
    ) -> FriendRequest:
        """
        Create a new PENDING friend request.
        """
        req = FriendRequest(sender_id=sender_id, receiver_id=receiver_id, status="PENDING")
        db.add(req)
        await db.commit()
        await db.refresh(req)
        return req

    async def get_pending_requests(self, db: AsyncSession, user_id: UUID) -> List[FriendRequest]:
        """
        Retrieve all pending requests received by a user.
        """
        result = await db.execute(
            select(FriendRequest)
            .where(
                and_(
                    FriendRequest.receiver_id == user_id,
                    FriendRequest.status == "PENDING"
                )
            )
            .options(selectinload(FriendRequest.sender), selectinload(FriendRequest.receiver))
        )
        return list(result.scalars().all())

    async def get_friendship(
        self, db: AsyncSession, user_one_id: UUID, user_two_id: UUID
    ) -> Optional[Friendship]:
        """
        Fetch friendship record if users are friends.
        """
        result = await db.execute(
            select(Friendship).where(
                or_(
                    and_(Friendship.user_one_id == user_one_id, Friendship.user_two_id == user_two_id),
                    and_(Friendship.user_one_id == user_two_id, Friendship.user_two_id == user_one_id)
                )
            )
        )
        return result.scalar_one_or_none()

    async def create_friendship(
        self, db: AsyncSession, user_one_id: UUID, user_two_id: UUID
    ) -> Friendship:
        """
        Establish friendship between two users.
        """
        fs = Friendship(user_one_id=user_one_id, user_two_id=user_two_id)
        db.add(fs)
        await db.commit()
        await db.refresh(fs)
        return fs

    async def get_friendships(self, db: AsyncSession, user_id: UUID) -> List[Friendship]:
        """
        Retrieve all friendships for a user, preloading both user details.
        """
        result = await db.execute(
            select(Friendship)
            .where(
                or_(
                    Friendship.user_one_id == user_id,
                    Friendship.user_two_id == user_id
                )
            )
            .options(selectinload(Friendship.user_one), selectinload(Friendship.user_two))
        )
        return list(result.scalars().all())

friendship_repository = FriendshipRepository()
