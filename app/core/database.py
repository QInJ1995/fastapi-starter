from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from app.config.setting import settings
from app.core.base_model import MappedBase


def _engine(url: str):
    if url.startswith("sqlite"):
        if "///" in url and ":memory:" not in url:
            Path(url.split("///", 1)[1]).parent.mkdir(parents=True, exist_ok=True)
        kwargs: dict = {"connect_args": {"check_same_thread": False}}
        if ":memory:" in url:
            kwargs["poolclass"] = StaticPool
        return create_async_engine(url, **kwargs)
    return create_async_engine(url, pool_pre_ping=True)


async_engine = _engine(settings.ASYNC_DB_URI)
async_db_session = async_sessionmaker(async_engine, class_=AsyncSession, expire_on_commit=False)


async def create_tables() -> None:
    async with async_engine.begin() as conn:
        await conn.run_sync(MappedBase.metadata.create_all)
