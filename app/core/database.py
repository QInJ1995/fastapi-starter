import importlib
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import inspect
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


async_engine = _engine(settings.ASYNC_DB_URI) if settings.DATABASE_TYPE else None
async_db_session = (
    async_sessionmaker(async_engine, class_=AsyncSession, expire_on_commit=False) if async_engine is not None else None
)


def import_models() -> None:
    app_dir = Path(__file__).resolve().parents[1]
    for path in (app_dir / "modules").rglob("model.py"):
        module = ".".join(path.relative_to(app_dir.parent).with_suffix("").parts)
        importlib.import_module(module)


def alembic_config() -> Config:
    root = Path(__file__).resolve().parents[2]
    cfg = Config(str(root / "alembic.ini"))
    cfg.set_main_option("script_location", str(root / "app" / "alembic"))
    cfg.set_main_option("sqlalchemy.url", settings.ASYNC_DB_URI.replace("%", "%%"))
    return cfg


async def sync_schema() -> None:
    """把库同步到最新迁移。create_all 建过、还没有版本表的库只标记 head，避免重复建表。"""
    if async_engine is None:
        return
    import_models()
    cfg = alembic_config()

    def needs_stamp(connection) -> bool:
        insp = inspect(connection)
        has_version = insp.has_table("alembic_version")
        has_model_table = any(insp.has_table(name) for name in MappedBase.metadata.tables)
        return has_model_table and not has_version

    async with async_engine.connect() as connection:
        stamp_only = await connection.run_sync(needs_stamp)
        await connection.rollback()

    def migrate(connection) -> None:
        # 探表会先打开事务。同一条连接上再 begin 会失败，所以换一次连接交给 Alembic。
        cfg.attributes["connection"] = connection
        if stamp_only:
            command.stamp(cfg, "head")
            return
        command.upgrade(cfg, "head")

    async with async_engine.connect() as connection:
        await connection.run_sync(migrate)
        await connection.commit()
