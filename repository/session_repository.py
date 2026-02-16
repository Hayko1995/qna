import json
from typing import Optional, Dict
from core.database import Database


class SessionRepository:
    def __init__(self, db: Database):
        self.db = db

    async def create_session(self, session_id: str, user_id: Optional[str] = None):
        if not self.db.conn:
            await self.db.connect()

        async with self.db.conn.execute(
            "INSERT INTO sessions (id, user_id, history, interactions) VALUES (?, ?, ?, ?)",
            (session_id, user_id, json.dumps([]), json.dumps([])),
        ) as cursor:
            await self.db.conn.commit()
            return session_id

    async def get_session(self, session_id: str) -> Optional[Dict]:
        if not self.db.conn:
            await self.db.connect()

        async with self.db.conn.execute(
            "SELECT * FROM sessions WHERE id = ?", (session_id,)
        ) as cursor:
            row = await cursor.fetchone()
            if row:
                session_data = dict(row)
                session_data["session_id"] = session_data.pop("id")

                # Parse history
                if session_data.get("history"):
                    try:
                        session_data["history"] = json.loads(session_data["history"])
                    except json.JSONDecodeError:
                        session_data["history"] = []
                else:
                    session_data["history"] = []

                # Parse interactions
                if session_data.get("interactions"):
                    try:
                        session_data["interactions"] = json.loads(
                            session_data["interactions"]
                        )
                    except json.JSONDecodeError:
                        session_data["interactions"] = []
                else:
                    session_data["interactions"] = []

                return session_data
            return None

    async def delete_session(self, session_id: str):
        if not self.db.conn:
            await self.db.connect()

        async with self.db.conn.execute(
            "DELETE FROM sessions WHERE id = ?", (session_id,)
        ) as cursor:
            await self.db.conn.commit()

    async def update_history(self, session_id: str, history: list):
        if not self.db.conn:
            await self.db.connect()

        async with self.db.conn.execute(
            "UPDATE sessions SET history = ? WHERE id = ?",
            (json.dumps(history), session_id),
        ) as cursor:
            await self.db.conn.commit()

    async def update_interactions(self, session_id: str, interactions: list):
        if not self.db.conn:
            await self.db.connect()

        async with self.db.conn.execute(
            "UPDATE sessions SET interactions = ? WHERE id = ?",
            (json.dumps(interactions), session_id),
        ) as cursor:
            await self.db.conn.commit()
