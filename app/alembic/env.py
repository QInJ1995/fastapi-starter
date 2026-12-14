import asyncio
from pathlib import Path

from alembic import context
from sqlalchemy import pool, text
from sqlalchemy.ext.asyncio import create_async_engine

from app.config.setting import settings
from app.core.base_model import MappedBase, UTCDateTime
from app.core.database import import_models


def _render_item(type_, obj, autogen_context):
    if type_ == "type" and isinstance(obj, UTCDateTime):
        autogen_context.imports.add("from app.core.base_model import UTCDateTime")
        return "UTCDateTime()"
    return False


if not settings.DATABASE_TYPE:
    raise RuntimeError("DATABASE_TYPE 为空，无法迁移")

import_models()
target_metadata = MappedBase.metadata
alembic_config = context.config
alembic_config.set_main_option("sqlalchemy.url", settings.ASYNC_DB_URI.replace("%", "%%"))


def _include_name(name, type_, parent_names) -> bool:
    if type_ == "table":
        qualified = parent_names.get("schema_qualified_table_name") or name
        return qualified.split(".")[-1] in target_metadata.tables
    return True


def _skip_empty(_context, _revision, directives) -> None:
    if not directives or not getattr(directives[0], "upgrade_ops_list", None):
        return
    if all(ops.is_empty() for ops in directives[0].upgrade_ops_list):
        directives[:] = []


def _configure(connection) -> None:
    # 同一份迁移按当前库的方言编译。sqlite 的 ALTER 不完整，一律走 batch。
    if connection.dialect.name == "mysql":
        connection.execute(text("SET FOREIGN_KEY_CHECKS=0"))
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        render_as_batch=True,
        render_item=_render_item,
        transaction_per_migration=True,
        include_name=_include_name,
        process_revision_directives=_skip_empty,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_offline() -> None:
    url = alembic_config.get_main_option("sqlalchemy.url")
    if not url:
        raise RuntimeError("数据库 URL 未配置")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        render_as_batch=True,
        render_item=_render_item,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connection = alembic_config.attributes.get("connection")
    if connection is not None:
        _configure(connection)
        return

    url = alembic_config.get_main_option("sqlalchemy.url")
    if not url:
        raise RuntimeError("数据库 URL 未配置")
    if url.startswith("sqlite") and "///" in url and ":memory:" not in url:
        Path(url.split("///", 1)[1]).parent.mkdir(parents=True, exist_ok=True)
    connectable = create_async_engine(url, poolclass=pool.NullPool)

    async def run() -> None:
        async with connectable.connect() as conn:
            await conn.run_sync(_configure)
        await connectable.dispose()

    asyncio.run(run())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
