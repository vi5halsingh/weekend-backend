from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Any
from app.core.dependencies import get_db, get_current_user
from app.models.user import User
from app.schemas.report import ReportCreateSchema, ReportResponseSchema
from app.schemas.response import SuccessResponseSchema
from app.services.report import report_service

router = APIRouter(prefix="/reports", tags=["Reports"])

@router.post(
    "",
    response_model=SuccessResponseSchema[ReportResponseSchema],
    status_code=status.HTTP_201_CREATED
)
async def submit_report(
    report_data: ReportCreateSchema,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    File a complaint/report against a user for rules violations.
    """
    report = await report_service.create_report(db, current_user, report_data)
    return {
        "success": True,
        "message": "Report submitted successfully",
        "data": report
    }
