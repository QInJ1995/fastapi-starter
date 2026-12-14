import asyncio

import pytest
from sqlalchemy import text

import app.modules.demo.item.model  # noqa: F401
from app.core.base_model import MappedBase
from app.core.database import async_engine, include_migration_name, sync_schema


def test_upgrade_creates_tables_and_version():
    async def scenario() -> None:
        async with async_engine.begin() as conn:
            await conn.run_sync(MappedBase.metadata.drop_all)
            await conn.execute(text("drop table if exists alembic_version"))
        await sync_schema()
        async with async_engine.connect() as conn:
            version = (await conn.execute(text("select version_num from alembic_version"))).scalar_one()
            total = (await conn.execute(text("select count(*) from demo_item"))).scalar_one()
        assert version
        assert total == 0
        await async_engine.dispose()

    asyncio.run(scenario())


def test_existing_tables_without_version_are_refused():
    async def scenario() -> None:
        async with async_engine.begin() as conn:
            await conn.run_sync(MappedBase.metadata.drop_all)
            await conn.execute(text("drop table if exists alembic_version"))
            await conn.run_sync(MappedBase.metadata.create_all)
        with pytest.raises(RuntimeError, match="alembic_version"):
            await sync_schema()
        await async_engine.dispose()

    asyncio.run(scenario())


def test_revision_keeps_removed_tables_and_skips_version_table():
    assert include_migration_name("demo_item", "table", {}) is True
    assert include_migration_name("alembic_version", "table", {}) is False
    assert include_migration_name("demo_item", "table", {"schema_qualified_table_name": "app.demo_item"}) is True
    assert include_migration_name("id", "column", {"schema_qualified_table_name": "alembic_version"}) is True
