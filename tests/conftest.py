import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
import asyncio
from httpx import AsyncClient, ASGITransport
from main import app
from core.database import Database
import os
import aiosqlite

from core.config import db as app_db

# Use a test database
TEST_DB_PATH = "test_qna.db"


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def db():
    # Remove existing test db if any
    if os.path.exists(TEST_DB_PATH):
        os.remove(TEST_DB_PATH)

    db = Database()
    db.db_path = TEST_DB_PATH
    await db.connect()
    await db.init_db()
    yield db
    await db.close()
    if os.path.exists(TEST_DB_PATH):
        os.remove(TEST_DB_PATH)


@pytest.fixture(scope="function")
async def client(db):
    # Override the database dependency in the app if necessary
    # For now, we are patching the global db in core.config or relying on the fact that
    # the app uses the same Database class. A cleaner way would be dependency override.
    # However, since `db` is a global in `core.config`, we might need to patch it.



    original_db_path = app_db.db_path
    app_db.db_path = TEST_DB_PATH
    app_db.conn = db.conn  # Share connection

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        yield ac

    app_db.db_path = original_db_path
