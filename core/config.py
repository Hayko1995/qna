from .database import Database
from dotenv import load_dotenv
import os

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
db = Database()


def init_db_lifecycle(app):
    @app.on_event("startup")
    async def startup():
        await db.connect()
        await db.init_db()

    @app.on_event("shutdown")
    async def shutdown():
        await db.close()
