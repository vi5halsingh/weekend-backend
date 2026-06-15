from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from uuid import UUID
from app.models.friendship import FriendRequest, Friendship
from app.models.user import User
from app.repositories.friendship import friendship_repository

class FriendshipService:
    async def send_friend_request(
        self, db: AsyncSession, sender: User, receiver_id: UUID
    ) -> FriendRequest:
        """
        Sends a friend request to another user.
        """
        if sender.id == receiver_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You cannot send a friend request to yourself"
            )

        # Check existing friendship
        existing_friendship = await friendship_repository.get_friendship(db, sender.id, receiver_id)
        if existing_friendship:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You are already friends with this user"
            )

        # Check existing requests
        req_sent = await friendship_repository.get_friend_request(db, sender.id, receiver_id)
        if req_sent:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Friend request already sent"
            )

        req_received = await friendship_repository.get_friend_request(db, receiver_id, sender.id)
        if req_received:
            # If the other person already sent a request, auto-accept it!
            if req_received.status == "PENDING":
                await self.accept_friend_request(db, req_received.id, sender)
                return req_received

        req = await friendship_repository.create_friend_request(db, sender.id, receiver_id)

        # Notify receiver
        from app.services.notification import notification_service
        await notification_service.send_notification(
            db,
            user_id=receiver_id,
            title="Friend Request Received",
            message=f"{sender.full_name} sent you a friend request."
        )

        return req

    async def accept_friend_request(
        self, db: AsyncSession, request_id: UUID, current_user: User
    ) -> Friendship:
        """
        Accepts a received pending friend request and creates a friendship.
        """
        req: Optional[FriendRequest] = await friendship_repository.get_friend_request_by_id(db, request_id)
        if not req:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Request not found")

        if req.receiver_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only accept requests sent to you"
            )

        if req.status != "PENDING":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Request has already been processed"
            )

        req.status = "ACCEPTED"
        db.add(req)

        # Establish Friendship
        fs = await friendship_repository.create_friendship(db, req.sender_id, req.receiver_id)

        # Notify sender
        from app.services.notification import notification_service
        await notification_service.send_notification(
            db,
            user_id=req.sender_id,
            title="Friend Request Accepted",
            message=f"{current_user.full_name} accepted your friend request."
        )

        return fs

    async def reject_friend_request(
        self, db: AsyncSession, request_id: UUID, current_user: User
    ) -> FriendRequest:
        """
        Rejects a received pending friend request.
        """
        req: Optional[FriendRequest] = await friendship_repository.get_friend_request_by_id(db, request_id)
        if not req:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Request not found")

        if req.receiver_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only reject requests sent to you"
            )

        if req.status != "PENDING":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Request has already been processed"
            )

        req.status = "REJECTED"
        db.add(req)
        await db.commit()
        await db.refresh(req)
        return req

    async def list_friendships(self, db: AsyncSession, user_id: UUID) -> List[Dict[str, Any]]:
        """
        Lists all friends of a user, resolving the 'friend' profile detail.
        """
        friendships = await friendship_repository.get_friendships(db, user_id)
        friends_list = []
        for fs in friendships:
            friend_user = fs.user_two if fs.user_one_id == user_id else fs.user_one
            friends_list.append({
                "id": fs.id,
                "user_one_id": fs.user_one_id,
                "user_two_id": fs.user_two_id,
                "created_at": fs.created_at,
                "friend": friend_user
            })
        return friends_list

    async def get_pending_requests(self, db: AsyncSession, user_id: UUID) -> List[FriendRequest]:
        """
        Fetch pending requests for user.
        """
        return await friendship_repository.get_pending_requests(db, user_id)

friendship_service = FriendshipService()
