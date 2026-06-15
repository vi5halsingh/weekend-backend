from typing import Optional, List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload
from decimal import Decimal
import math
from app.models.plan import Plan, PlanParticipant
from app.repositories.base import BaseRepository

class PlanRepository(BaseRepository[Plan]):
    def __init__(self) -> None:
        super().__init__(Plan)

    async def get_by_id_with_creator(self, db: AsyncSession, plan_id: UUID) -> Optional[Plan]:
        """
        Fetch a plan by ID, preloading its creator.
        """
        result = await db.execute(
            select(Plan)
            .where(Plan.id == plan_id)
            .options(selectinload(Plan.creator))
        )
        return result.scalar_one_or_none()

    async def get_plans_list(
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
        Retrieve plans filtering by activity_type, city, or coordinates bounding box.
        """
        query = select(Plan).options(selectinload(Plan.creator)).where(Plan.status == "ACTIVE")

        if activity_type:
            query = query.where(Plan.activity_type == activity_type)
        if city:
            query = query.where(Plan.city.ilike(f"%{city}%"))

        # Bounding box geolocation filter (no PostGIS needed)
        if latitude is not None and longitude is not None:
            # 1 degree latitude is approx 111 km
            lat_delta = Decimal(radius_km / 111.0)
            # 1 degree longitude is approx 111 * cos(latitude) km
            rad_lat = math.radians(float(latitude))
            cos_lat = math.cos(rad_lat)
            lon_delta = Decimal(radius_km / (111.0 * cos_lat)) if cos_lat > 0 else Decimal(radius_km / 111.0)

            query = query.where(
                and_(
                    Plan.latitude >= latitude - lat_delta,
                    Plan.latitude <= latitude + lat_delta,
                    Plan.longitude >= longitude - lon_delta,
                    Plan.longitude <= longitude + lon_delta
                )
            )

        query = query.order_by(Plan.date.asc(), Plan.start_time.asc()).offset(skip).limit(limit)
        result = await db.execute(query)
        return list(result.scalars().all())

    async def get_participant(
        self, db: AsyncSession, plan_id: UUID, user_id: UUID
    ) -> Optional[PlanParticipant]:
        """
        Find a specific plan participant record.
        """
        result = await db.execute(
            select(PlanParticipant)
            .where(
                and_(
                    PlanParticipant.plan_id == plan_id,
                    PlanParticipant.user_id == user_id
                )
            )
        )
        return result.scalar_one_or_none()

    async def add_participant(
        self, db: AsyncSession, plan_id: UUID, user_id: UUID, status: str = "PENDING"
    ) -> PlanParticipant:
        """
        Enroll a user as a participant in a plan.
        """
        participant = PlanParticipant(
            plan_id=plan_id,
            user_id=user_id,
            status=status
        )
        db.add(participant)
        await db.commit()
        await db.refresh(participant)
        return participant

    async def get_participants(
        self, db: AsyncSession, plan_id: UUID
    ) -> List[PlanParticipant]:
        """
        List all participants (approved or pending) associated with a plan.
        """
        result = await db.execute(
            select(PlanParticipant)
            .where(PlanParticipant.plan_id == plan_id)
            .options(selectinload(PlanParticipant.user))
        )
        return list(result.scalars().all())

    async def get_participant_count(self, db: AsyncSession, plan_id: UUID) -> int:
        """
        Count approved participants in a plan.
        """
        from sqlalchemy import func
        result = await db.execute(
            select(func.count(PlanParticipant.id))
            .where(
                and_(
                    PlanParticipant.plan_id == plan_id,
                    PlanParticipant.status == "APPROVED"
                )
            )
        )
        return result.scalar() or 0

plan_repository = PlanRepository()
