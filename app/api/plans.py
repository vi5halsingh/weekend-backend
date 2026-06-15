from fastapi import APIRouter, Depends, status, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import Any, List, Optional
from uuid import UUID
from decimal import Decimal
from app.core.dependencies import get_db, get_current_user
from app.models.user import User
from app.models.plan import Plan, PlanParticipant
from app.schemas.plan import (
    PlanCreateSchema,
    PlanUpdateSchema,
    PlanResponseSchema,
    ParticipantResponseSchema,
)
from app.schemas.response import SuccessResponseSchema
from app.services.plan import plan_service
from app.repositories.plan import plan_repository

router = APIRouter(prefix="/plans", tags=["Plans"])

async def _enrich_plan_dict(db: AsyncSession, plan: Plan, current_user_id: UUID) -> dict:
    count = await plan_repository.get_participant_count(db, plan.id)
    part = await plan_repository.get_participant(db, plan.id, current_user_id)
    part_status = part.status if part else None
    
    # Convert SQLAlchemy model to dict, inserting computed values
    return {
        "id": plan.id,
        "creator_id": plan.creator_id,
        "creator": plan.creator,
        "title": plan.title,
        "description": plan.description,
        "activity_type": plan.activity_type,
        "date": plan.date,
        "start_time": plan.start_time,
        "end_time": plan.end_time,
        "budget": plan.budget,
        "skill_level": plan.skill_level,
        "max_participants": plan.max_participants,
        "approval_mode": plan.approval_mode,
        "status": plan.status,
        "latitude": plan.latitude,
        "longitude": plan.longitude,
        "city": plan.city,
        "joining_rate": plan.joining_rate,
        "created_at": plan.created_at,
        "updated_at": plan.updated_at,
        "participant_count": count,
        "participant_status": part_status
    }

@router.post(
    "",
    response_model=SuccessResponseSchema[PlanResponseSchema],
    status_code=status.HTTP_201_CREATED
)
async def create_plan(
    plan_data: PlanCreateSchema,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Create a new weekend plan.
    """
    plan = await plan_service.create_plan(db, current_user, plan_data)
    # Refresh to preload creator relationship
    plan_with_creator = await plan_service.get_plan(db, plan.id)
    enriched = await _enrich_plan_dict(db, plan_with_creator, current_user.id)
    return {
        "success": True,
        "message": "Plan created successfully",
        "data": enriched
    }

@router.get(
    "",
    response_model=SuccessResponseSchema[List[PlanResponseSchema]]
)
async def list_plans(
    activity_type: Optional[str] = Query(None),
    city: Optional[str] = Query(None),
    latitude: Optional[Decimal] = Query(None),
    longitude: Optional[Decimal] = Query(None),
    radius_km: float = Query(50.0),
    skip: int = Query(0),
    limit: int = Query(100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    List active plans with geolocation and activity type filtering.
    """
    plans = await plan_service.list_plans(
        db,
        activity_type=activity_type,
        city=city,
        latitude=latitude,
        longitude=longitude,
        radius_km=radius_km,
        skip=skip,
        limit=limit
    )
    enriched_plans = [await _enrich_plan_dict(db, p, current_user.id) for p in plans]
    return {
        "success": True,
        "message": "Plans retrieved successfully",
        "data": enriched_plans
    }

@router.get(
    "/{id}",
    response_model=SuccessResponseSchema[PlanResponseSchema]
)
async def get_plan_details(
    id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Retrieve details of a specific plan by ID.
    """
    plan = await plan_service.get_plan(db, id)
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Plan not found"
        )
    enriched = await _enrich_plan_dict(db, plan, current_user.id)
    return {
        "success": True,
        "message": "Plan details retrieved successfully",
        "data": enriched
    }

@router.put(
    "/{id}",
    response_model=SuccessResponseSchema[PlanResponseSchema]
)
async def update_plan(
    id: UUID,
    plan_data: PlanUpdateSchema,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Update details of a plan. Only the creator is authorized.
    """
    plan = await plan_service.get_plan(db, id)
    if not plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan not found")
        
    if plan.creator_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the plan creator can update plan details"
        )
        
    updated = await plan_repository.update(db, db_obj=plan, obj_in=plan_data)
    enriched = await _enrich_plan_dict(db, updated, current_user.id)
    return {
        "success": True,
        "message": "Plan updated successfully",
        "data": enriched
    }

@router.delete(
    "/{id}",
    response_model=SuccessResponseSchema[None]
)
async def delete_plan(
    id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Deletes a plan. Only the creator is authorized.
    """
    plan = await plan_service.get_plan(db, id)
    if not plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan not found")
        
    if plan.creator_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the plan creator can delete a plan"
        )
        
    await plan_repository.remove(db, id=id)
    return {
        "success": True,
        "message": "Plan deleted successfully",
        "data": None
    }

@router.post(
    "/{id}/join",
    response_model=SuccessResponseSchema[ParticipantResponseSchema]
)
async def join_plan(
    id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Request to join a plan.
    """
    participant = await plan_service.join_plan(db, id, current_user)
    # Refresh participant association to preload user public schema info
    result = await db.execute(
        select(PlanParticipant)
        .where(PlanParticipant.id == participant.id)
        .options(selectinload(PlanParticipant.user))
    )
    db_part = result.scalar_one()
    return {
        "success": True,
        "message": "Join request registered successfully",
        "data": db_part
    }

@router.post(
    "/{id}/leave",
    response_model=SuccessResponseSchema[None]
)
async def leave_plan(
    id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Leave a plan that you have joined.
    """
    await plan_service.leave_plan(db, id, current_user)
    return {
        "success": True,
        "message": "Successfully left the plan",
        "data": None
    }

@router.get(
    "/{id}/participants",
    response_model=SuccessResponseSchema[List[ParticipantResponseSchema]]
)
async def list_participants(
    id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    List all participants registered for a plan.
    """
    participants = await plan_repository.get_participants(db, id)
    return {
        "success": True,
        "message": "Participants retrieved successfully",
        "data": participants
    }

@router.put(
    "/{id}/participants/{user_id}",
    response_model=SuccessResponseSchema[ParticipantResponseSchema]
)
async def update_participant_status(
    id: UUID,
    user_id: UUID,
    status: str = Query(..., description="APPROVED or REJECTED"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Approve or reject a pending request to join a plan. Only plan creator is authorized.
    """
    updated_part = await plan_service.update_participant_status(
        db, plan_id=id, participant_user_id=user_id, status_to_set=status, manager=current_user
    )
    # Preload user
    result = await db.execute(
        select(PlanParticipant)
        .where(PlanParticipant.id == updated_part.id)
        .options(selectinload(PlanParticipant.user))
    )
    db_part = result.scalar_one()
    return {
        "success": True,
        "message": f"Participant request {status.lower()} successfully",
        "data": db_part
    }
