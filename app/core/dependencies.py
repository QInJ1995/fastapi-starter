from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import async_db_session


async def db_getter() -> AsyncGenerator[AsyncSession, None]:
    """一个请求一个事务：成功提交，异常回滚。CRUD 只 flush。"""
    async with async_db_session() as session, session.begin():
        yield session
