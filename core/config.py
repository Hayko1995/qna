from contextlib import asynccontextmanager
from .database import Database
from repository.rag_repository import RagRepository
from services.rag_service import RagService
from .constants import OPENROUTER_API_KEY, MODEL, EMBEDDING_MODEL

db = Database()


@asynccontextmanager
async def lifespan(app):
    # Startup
    await db.connect()
    await db.init_db()
    rag_repo = RagRepository(db)
    rag_service = RagService(rag_repo)
    # This will check hash and build if necessary
    await rag_service.build_rag()

    yield

    # Shutdown
    await db.close()
