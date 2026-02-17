import aiosqlite
import os


class Database:
    def __init__(self):
        self.db_dir = "db"
        self.db_path = os.path.join(self.db_dir, "sessions.db")
        self.conn = None

    async def connect(self):
        if self.conn is None:
            os.makedirs(self.db_dir, exist_ok=True)
            self.conn = await aiosqlite.connect(self.db_path)
            self.conn.row_factory = aiosqlite.Row

    async def close(self):
        if self.conn:
            await self.conn.close()
            self.conn = None

    async def init_db(self):
        await self.connect()
        await self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY,
                user_id TEXT,
                status TEXT DEFAULT 'active',
                history TEXT DEFAULT '[]',
                interactions TEXT DEFAULT '[]',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        )
        await self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                payload TEXT NOT NULL,
                created_at REAL NOT NULL
            )
        """
        )
        await self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS rag_documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_path TEXT NOT NULL,
                file_hash TEXT NOT NULL,
                content TEXT NOT NULL,
                embedding TEXT NOT NULL,
                metadata TEXT DEFAULT '{}',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        )
        await self.conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_rag_documents_file_path ON rag_documents(file_path)"
        )
        await self.conn.commit()
