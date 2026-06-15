from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from uuid import UUID
from decimal import Decimal
from app.models.plan import Plan, PlanParticipant
from app.models.user import User
from app.repositories.plan import plan_repository
from app.schemas.plan import PlanCreateSchema, PlanUpdateSchema

class PlanService:
    async def create_plan(self, db: AsyncSession, creator: User, plan_data: PlanCreateSchema) -> Plan:
        """
        Creates a new plan and automatically joins the creator as an APPROVED participant.
        """
        plan_dict = plan_data.model_dump()
        plan_dict["creator_id"] = creator.id
        plan_dict["joining_rate"] = Decimal("0.00")

        plan = Plan(**plan_dict)
        db.add(plan)
        await db.commit()
        await db.refresh(plan)

        # Creator is automatically the first APPROVED participant
        await plan_repository.add_participant(db, plan_id=plan.id, user_id=creator.id, status="APPROVED")
        return plan

    async def get_plan(self, db: AsyncSession, plan_id: UUID) -> Optional[Plan]:
        """
        Retrieves a plan details by ID.
        """
        return await plan_repository.get_by_id_with_creator(db, plan_id)

    async def list_plans(
        self,
        db: AsyncSession,
        *,
        activity_type: Optional[str] = None,
        city: Optional[str] = None,
        latitude: Optional[Decimal] = None,
        longitude: Optional[Decimal] = None,
        radius_km: float = 50.0,
        skip: int = 0,
        limit: int = 100
    ) -> List[Plan]:
        """
        Retrieves matching plans within bounding box.
        """
        return await plan_repository.get_plans_list(
            db,
            activity_type=activity_type,
            city=city,
            latitude=latitude,
            longitude=longitude,
            radius_km=radius_km,
            skip=skip,
            limit=limit
        )

    async def join_plan(self, db: AsyncSession, plan_id: UUID, user: User) -> PlanParticipant:
        """
        Requests enrollment in a plan. Auto-approves if approval_mode is AUTO.
        """
        plan = await plan_repository.get(db, plan_id)
        if not plan:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan not found")
        if plan.status != "ACTIVE":
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Plan is not active")

        # Check existing enrollment
        existing = await plan_repository.get_participant(db, plan_id, user.id)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Already a participant or request pending"
            )

        # Decide starting status
        participant_status = "APPROVED" if plan.approval_mode == "AUTO" else "PENDING"

        # Check capacity
        approved_count = await plan_repository.get_participant_count(db, plan_id)
        if participant_status == "APPROVED" and approved_count >= plan.max_participants:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Plan capacity is full")

        participant = await plan_repository.add_participant(db, plan_id, user.id, participant_status)

        # Dispatch async notification (imported dynamically to avoid circular references)
        from app.services.notification import notification_service
        if participant_status == "PENDING":
            await notification_service.send_notification(
                db,
                user_id=plan.creator_id,
                title="Join Request",
                message=f"{user.full_name} wants to join '{plan.title}'."
            )
        else:
            await notification_service.send_notification(
                db,
                user_id=plan.creator_id,
                title="Participant Joined",
                message=f"{user.full_name} has joined '{plan.title}'."
            )

        return participant

    async def leave_plan(self, db: AsyncSession, plan_id: UUID, user: User) -> None:
        """
        Unsubscribes a user from a plan. Creators cannot leave.
        """
        plan = await plan_repository.get(db, plan_id)
        if not plan:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan not found")

        if plan.creator_id == user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Plan creators cannot leave their own plans"
            )

        participant = await plan_repository.get_participant(db, plan_id, user.id)
        if not participant:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You are not a participant in this plan"
            )

        await db.delete(participant)
        await db.commit()

        # Notify creator
        from app.services.notification import notification_service
        await notification_service.send_notification(
            db,
            user_id=plan.creator_id,
            title="Participant Left",
            message=f"{user.full_name} has left '{plan.title}'."
        )

    async def update_participant_status(
        self,
        db: AsyncSession,
        plan_id: UUID,
        participant_user_id: UUID,
        status_to_set: str,
        manager: User
    ) -> PlanParticipant:
        """
        Allows creators to approve/reject join requests manually.
        """
        plan = await plan_repository.get(db, plan_id)
        if not plan:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan not found")

        if plan.creator_id != manager.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only the plan creator can manage participants"
            )

        participant = await plan_repository.get_participant(db, plan_id, participant_user_id)
        if not participant:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Participant request not found")

        if status_to_set not in ["APPROVED", "REJECTED"]:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid status change")

        # Capacity check if approving
        if status_to_set == "APPROVED":
            approved_count = await plan_repository.get_participant_count(db, plan_id)
            if approved_count >= plan.max_participants:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Plan has reached maximum capacity")

        participant.status = status_to_set
        db.add(participant)
        await db.commit()
        await db.refresh(participant)

        # Notify recipient
        from app.services.notification import notification_service
        await notification_service.send_notification(
            db,
            user_id=participant_user_id,
            title=f"Request {status_to_set.title()}",
            message=f"Your request to join '{plan.title}' has been {status_to_set.lower()}."
        )

        return participant

plan_service = PlanService()
