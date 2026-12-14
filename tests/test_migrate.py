import asyncio

from sqlalchemy import text

import app.modules.demo.item.model  # noqa: F401
from app.core.base_model import MappedBase
from app.core.database import async_engine, sync_schema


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


def test_existing_tables_are_stamped_not_recreated():
    async def scenario() -> None:
        async with async_engine.begin() as conn:
            await conn.run_sync(MappedBase.metadata.drop_all)
            await conn.execute(text("drop table if exists alembic_version"))
            await conn.run_sync(MappedBase.metadata.create_all)
        await sync_schema()
        async with async_engine.connect() as conn:
            version = (await conn.execute(text("select version_num from alembic_version"))).scalar_one()
            title = (
                await conn.execute(text("select name from pragma_table_info('demo_item') where name = 'title'"))
            ).scalar_one()
        assert version
        assert title == "title"
        await async_engine.dispose()

    asyncio.run(scenario())
