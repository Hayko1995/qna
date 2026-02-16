import asyncio
import json
from typing import Dict, List, Any, Optional
from datetime import datetime
from repository.notification_repository import NotificationRepository
from model.notification_models import NotificationEvent


class NotificationService:
    def __init__(self, repository: NotificationRepository):
        self.repository = repository

    async def add_event(self, payload: Dict[str, Any]) -> NotificationEvent:
        event = await self.repository.add_event(
            payload, created_at=datetime.now().timestamp()
        )
        return event

    async def get_events(self, after_id: Optional[int] = None) -> List[Dict[str, Any]]:
        events = await self.repository.get_events(after_id)
        return [
            {"id": e.id, "payload": e.payload, "created_at": e.created_at}
            for e in events
        ]
