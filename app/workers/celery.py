import logging
from celery import Celery
from app.core.config import settings

logger = logging.getLogger("celery")

# Initialize Celery app
celery_app = Celery(
    "weekend_workers",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

# Optional configuration overrides
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)

@celery_app.task(name="send_push_notification")
def send_push_notification_task(user_id: str, title: str, message: str) -> bool:
    """
    Background Celery task representing push notification dispatch via Firebase Cloud Messaging (FCM).
    """
    logger.info(
        f"[Celery Worker] Dispatching FCM notification:\n"
        f"  Recipient User: {user_id}\n"
        f"  Title: {title}\n"
        f"  Message: {message}"
    )
    # Under production, this would leverage firebase_admin SDK to send notifications:
    #
    # message = messaging.Message(
    #     notification=messaging.Notification(title=title, body=message),
    #     token=user_device_fcm_token
    # )
    # messaging.send(message)
    return True

@celery_app.task(name="cleanup_expired_plans")
def cleanup_expired_plans_task() -> int:
    """
    Periodic task to archive plans that have already passed their scheduled date.
    """
    logger.info("[Celery Worker] Starting check for expired plans...")
    # This could run daily to scan the database and transition Plan.status -> "ARCHIVED"
    return 0
