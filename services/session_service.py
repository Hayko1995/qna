import uuid
from typing import Optional, Dict, Any
from repository.session_repository import SessionRepository
from services.notification_service import NotificationService


class SessionService:
    def __init__(
        self,
        session_repository: SessionRepository,
        notification_service: NotificationService,
    ):
        self.session_repository = session_repository
        self.notification_service = notification_service

    async def create_new_session(self, user_id: Optional[str] = None) -> Dict:
        session_id = str(uuid.uuid4())
        await self.session_repository.create_session(session_id, user_id)
        session = await self.session_repository.get_session(session_id)
        return session

    async def get_session_details(self, session_id: str) -> Optional[Dict]:
        return await self.session_repository.get_session(session_id)

    async def delete_session(self, session_id: str) -> Optional[Dict]:
        session = await self.get_session_details(session_id)
        if session:
            await self.session_repository.delete_session(session_id)
        return session
