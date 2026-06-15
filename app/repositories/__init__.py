from app.repositories.base import BaseRepository
from app.repositories.user import user_repository, UserRepository
from app.repositories.plan import plan_repository, PlanRepository
from app.repositories.friendship import friendship_repository, FriendshipRepository
from app.repositories.review import review_repository, ReviewRepository
from app.repositories.report import report_repository, ReportRepository
from app.repositories.notification import notification_repository, NotificationRepository

__all__ = [
    "BaseRepository",
    "user_repository",
    "UserRepository",
    "plan_repository",
    "PlanRepository",
    "friendship_repository",
    "FriendshipRepository",
    "review_repository",
    "ReviewRepository",
    "report_repository",
    "ReportRepository",
    "notification_repository",
    "NotificationRepository",
]
