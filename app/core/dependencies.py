from collections.abc import AsyncGenerator

from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.common.enums import RET
from app.core.database import async_db_session
from app.core.exceptions import CustomException


async def db_getter(request: Request) -> AsyncGenerator[AsyncSession, None]:
    """一个请求一个事务：成功在状态行发出前提交，异常回滚。CRUD 只 flush。"""
    if async_db_session is None:
        raise CustomException(msg="未启用数据库", code=RET.ERROR.code)
    async with async_db_session() as session, session.begin():
        request.state.db = session
        yield session


def _db_session(scope: Scope) -> AsyncSession | None:
    state = scope.get("state")
    if not isinstance(state, dict):
        return None
    session = state.get("db")
    return session if isinstance(session, AsyncSession) else None


class CommitOnResponse:
    """事务在响应状态行离开进程之前结束。依赖退出时再提交就晚了，客户端会先看到成功。"""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def send_with_commit(message: Message) -> None:
            if message["type"] == "http.response.start":
                session = _db_session(scope)
                if session is not None and session.in_transaction():
                    if message["status"] < 400:
                        await session.commit()
                    else:
                        await session.rollback()
            await send(message)

        await self.app(scope, receive, send_with_commit)
