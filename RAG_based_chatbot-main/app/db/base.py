from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from typing import AsyncGenerator

import logging

from app.config.settings import settings

logger = logging.getLogger(__name__)

class Base(DeclarativeBase):
    pass

# Determine database URL and engine options
if not settings.POSTGRES_URL:
    logger.info("POSTGRES_URL is not set. Falling back to local SQLite database.")
    db_url = "sqlite+aiosqlite:///./rag_based_chatbot.db"
    engine_kwargs = {}
else:
    db_url = settings.POSTGRES_URL
    engine_kwargs = {
        "pool_pre_ping": True,
        "pool_size": 10,
        "max_overflow": 20,
        "pool_recycle": 3600,
    }

engine = create_async_engine(
    db_url,
    echo = settings.DEBUG if hasattr(settings,'DEBUG') else False,
    **engine_kwargs
)

AsyncSessionLocal = async_sessionmaker(
    bind = engine,
    class_ = AsyncSession,
    expire_on_commit = False,
    autoflush = False,
)

async def get_db() -> AsyncGenerator[AsyncSession, None]:

    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

async def create_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)