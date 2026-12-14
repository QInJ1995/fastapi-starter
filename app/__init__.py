from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.routers import api_v1
from app.config.setting import settings
from app.core.database import async_engine, create_tables
from app.core.dependencies import CommitOnResponse, db_getter
from app.core.exceptions import handle_exception


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    # shortcut: 启动建表，不改已有列。表结构要演进时再加 Alembic。
    if async_engine is not None:
        await create_tables()
    yield
    if async_engine is not None:
        await async_engine.dispose()


def create_app() -> FastAPI:
    app = FastAPI(title=settings.APP_NAME, debug=settings.DEBUG, lifespan=lifespan)
    handle_exception(app)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=settings.CORS_ORIGINS.strip() != "*",
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(CommitOnResponse)
    if async_engine is not None:
        app.include_router(api_v1, prefix="/api/v1")

    if async_engine is None:

        @app.get("/health", tags=["健康检查"])
        async def health() -> dict[str, str]:
            return {"status": "ok"}

    else:

        @app.get("/health", tags=["健康检查"])
        async def health(db: Annotated[AsyncSession, Depends(db_getter)]):
            try:
                await db.execute(text("SELECT 1"))
            except Exception:
                return JSONResponse({"status": "error"}, status_code=503)
            return {"status": "ok"}

    return app
