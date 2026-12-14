from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.enums import RET
from app.core.base_model import ModelMixin
from app.core.exceptions import CustomException


class CRUDBase[ModelType: ModelMixin]:
    """事务在 db_getter，这里只 flush。"""

    def __init__(self, model: type[ModelType], db: AsyncSession) -> None:
        self.model = model
        self.db = db

    def _alive(self):
        return self.model.is_deleted.is_(False)

    async def get(self, id: int, *, lock: bool = False) -> ModelType | None:
        stmt = select(self.model).where(self.model.id == id, self._alive())
        # shortcut: sqlite 没有 FOR UPDATE。并发改删的行锁只在 mysql/postgres 上生效。
        bind = self.db.bind
        if lock and bind is not None and bind.dialect.name != "sqlite":
            stmt = stmt.with_for_update()
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_or_404(self, id: int, msg: str = "资源不存在", *, lock: bool = False) -> ModelType:
        obj = await self.get(id, lock=lock)
        if obj is None:
            raise CustomException(msg=msg, code=RET.NOT_FOUND.code)
        return obj

    async def page(self, page_no: int, page_size: int) -> tuple[list[ModelType], int]:
        total = await self.db.scalar(select(func.count()).select_from(self.model).where(self._alive())) or 0
        rows = await self.db.scalars(
            select(self.model)
            .where(self._alive())
            .order_by(self.model.id.desc())
            .offset((page_no - 1) * page_size)
            .limit(page_size)
        )
        return list(rows), int(total)

    async def create(self, data: dict) -> ModelType:
        obj = self.model(**data)
        self.db.add(obj)
        await self.db.flush()
        await self.db.refresh(obj)
        return obj

    async def update(self, id: int, data: dict) -> ModelType:
        obj = await self.get_or_404(id, lock=True)
        for key, value in data.items():
            setattr(obj, key, value)
        await self.db.flush()
        await self.db.refresh(obj)
        return obj

    async def delete(self, id: int) -> None:
        obj = await self.get_or_404(id, lock=True)
        obj.is_deleted = True
        await self.db.flush()
