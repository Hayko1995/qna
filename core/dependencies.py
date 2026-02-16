from fastapi import Depends
from core.config import db
from core.database import Database
from repository.session_repository import SessionRepository
from repository.notification_repository import NotificationRepository
from services.session_service import SessionService
from services.notification_service import NotificationService
from services.chat_service import ChatService

# Global instances (Singletons)
# notification_service_instance = NotificationService()
# We can't use a simple global anymore because it depends on the DB which might not be ready/connected


def get_db() -> Database:
    return db


def get_notification_repository(
    db: Database = Depends(get_db),
) -> NotificationRepository:
    return NotificationRepository(db)


def get_notification_service(
    repo: NotificationRepository = Depends(get_notification_repository),
) -> NotificationService:
    return NotificationService(repo)


def get_session_repository(db: Database = Depends(get_db)) -> SessionRepository:
    return SessionRepository(db)


def get_session_service(
    repo: SessionRepository = Depends(get_session_repository),
    notification_service: NotificationService = Depends(get_notification_service),
) -> SessionService:
    return SessionService(repo, notification_service)


def get_chat_service(
    repo: SessionRepository = Depends(get_session_repository),
) -> ChatService:
    return ChatService(repo)
