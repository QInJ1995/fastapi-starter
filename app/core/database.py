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


def include_migration_name(name: str | None, type_: str, parent_names: dict) -> bool:
    """对比迁移时只跳过 Alembic 自己的版本表，模型里删掉的表要生成 DROP。"""
    if type_ == "table":
        qualified = parent_names.get("schema_qualified_table_name") or name or ""
        return qualified.split(".")[-1] != "alembic_version"
    return True


def alembic_config() -> Config:
    root = Path(__file__).resolve().parents[2]
    cfg = Config(str(root / "alembic.ini"))
    cfg.set_main_option("script_location", str(root / "app" / "alembic"))
    cfg.set_main_option("sqlalchemy.url", settings.ASYNC_DB_URI.replace("%", "%%"))
    return cfg


async def sync_schema() -> None:
    """把库同步到最新迁移。已有业务表但没有版本表时拒绝执行，避免把缺列的库标成最新。"""
    if async_engine is None:
        return
    import_models()
    cfg = alembic_config()

    def refuse_unversioned(connection) -> None:
        insp = inspect(connection)
        if insp.has_table("alembic_version"):
            return
        existing = sorted(name for name in MappedBase.metadata.tables if insp.has_table(name))
        if existing:
            raise RuntimeError(
                "库里已有表但没有 alembic_version，已停止同步。"
                "核对表结构后手动执行 alembic stamp <revision>，再启动。"
                f" 已有表: {', '.join(existing)}"
            )

    async with async_engine.connect() as connection:
        await connection.run_sync(refuse_unversioned)
        await connection.rollback()

    def migrate(connection) -> None:
        # 探表会先打开事务。同一条连接上再 begin 会失败，所以换一次连接交给 Alembic。
        cfg.attributes["connection"] = connection
        command.upgrade(cfg, "head")

    async with async_engine.connect() as connection:
        await connection.run_sync(migrate)
        await connection.commit()
