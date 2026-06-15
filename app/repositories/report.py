from app.models.report import Report
from app.repositories.base import BaseRepository

class ReportRepository(BaseRepository[Report]):
    def __init__(self) -> None:
        super().__init__(Report)

report_repository = ReportRepository()
