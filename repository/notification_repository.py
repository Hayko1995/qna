import json
from typing import List, Optional
from core.database import Database
from model.notification_models import NotificationEvent


from core.utils import format_timestamp


class NotificationRepository:
    def __init__(self, db: Database):
        self.db = db

    async def add_event(self, payload: dict, created_at: float) -> NotificationEvent:
        if not self.db.conn:
            await self.db.connect()

        payload_json = json.dumps(payload)
        async with self.db.conn.execute(
            "INSERT INTO notifications (payload, created_at) VALUES (?, ?)",
            (payload_json, created_at),
        ) as cursor:
            await self.db.conn.commit()
            return NotificationEvent(
                id=cursor.lastrowid,
                payload=payload,
                created_at=format_timestamp(created_at),
            )

    async def get_events(
        self, after_id: Optional[int] = None
    ) -> List[NotificationEvent]:
        if not self.db.conn:
            await self.db.connect()

        if after_id is not None:
            query = "SELECT id, payload, created_at FROM notifications WHERE id > ? ORDER BY id ASC"
            params = (after_id,)
        else:
            query = "SELECT id, payload, created_at FROM notifications ORDER BY id ASC"
            params = ()

        async with self.db.conn.execute(query, params) as cursor:
            rows = await cursor.fetchall()
            return [
                NotificationEvent(
                    id=row["id"],
                    payload=json.loads(row["payload"]),
                    created_at=format_timestamp(row["created_at"]),
                )
                for row in rows
            ]
