from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from app.models.report import Report
from app.models.user import User
from app.repositories.report import report_repository
from app.repositories.user import user_repository
from app.schemas.report import ReportCreateSchema

class ReportService:
    async def create_report(self, db: AsyncSession, reporter: User, report_data: ReportCreateSchema) -> Report:
        """
        Submits a report against a user.
        """
        if reporter.id == report_data.reported_user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You cannot report yourself"
            )

        reported_user = await user_repository.get(db, report_data.reported_user_id)
        if not reported_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Reported user not found"
            )

        report_dict = report_data.model_dump()
        report_dict["reporter_id"] = reporter.id
        report_dict["status"] = "OPEN"

        report = Report(**report_dict)
        db.add(report)
        await db.commit()
        await db.refresh(report)
        return report

report_service = ReportService()
